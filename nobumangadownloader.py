#!/usr/bin/env python3
"""
 ███╗   ██╗ ██████╗ ██████╗ ██╗   ██╗███╗   ███╗ █████╗ ███╗   ██╗ ██████╗  █████╗ 
 ████╗  ██║██╔═══██╗██╔══██╗██║   ██║████╗ ████║██╔══██╗████╗  ██║██╔════╝ ██╔══██╗
 ██╔██╗ ██║██║   ██║██████╔╝██║   ██║██╔████╔██║███████║██╔██╗ ██║██║  ███╗███████║
 ██║╚██╗██║██║   ██║██╔══██╗██║   ██║██║╚██╔╝██║██╔══██║██║╚██╗██║██║   ██║██╔══██║
 ██║ ╚████║╚██████╔╝██████╔╝╚██████╔╝██║ ╚═╝ ██║██║  ██║██║ ╚████║╚██████╔╝██║  ██║
 ╚═╝  ╚═══╝ ╚═════╝ ╚═════╝  ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═╝
                         D O W N L O A D E R  —  MangaWorld
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import requests
from bs4 import BeautifulSoup
import os, re, threading, time, queue, zipfile, io, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────────────────
BASE_URL            = "https://www.mangaworld.me"
SITE_RE             = re.compile(r"^https?://(www\.)?mangaworld\.[a-z]{2,}/", re.I)  # il dominio cambia spesso
CONCURRENT_DL       = 4
REQUEST_TIMEOUT     = 20

# ─────────────────────────────────────────────────────────────────────────────
#  COLORI
# ─────────────────────────────────────────────────────────────────────────────
BG      = "#121220"
BG2     = "#1a1a2e"
BG3     = "#16213e"
BG4     = "#0f2044"
ACCENT  = "#e94560"
TEXT    = "#e8e8f0"
TEXT2   = "#8888aa"
GREEN   = "#4ecca3"
YELLOW  = "#f5c842"
ORANGE  = "#f5a623"
PURPLE  = "#c084fc"

# ─────────────────────────────────────────────────────────────────────────────
#  HTTP SESSION
# ─────────────────────────────────────────────────────────────────────────────
session = requests.Session()
session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "it-IT,it;q=0.9,en;q=0.3",
    "Referer": BASE_URL,
})

# ─────────────────────────────────────────────────────────────────────────────
#  UTILITÀ
# ─────────────────────────────────────────────────────────────────────────────
def sanitize(name: str) -> str:
    """Rimuove caratteri non validi per nomi file/cartella."""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name)
    return name.strip('. ') or "Senza_Nome"


def ensure_list_style(url: str) -> str:
    """Forza la modalità lettura lista (una pagina con tutte le immagini)."""
    base = re.sub(r'\?.*$', '', url)
    return base + "?style=list"


# ─────────────────────────────────────────────────────────────────────────────
#  SCRAPER
# ─────────────────────────────────────────────────────────────────────────────
def parse_manga_page(url: str) -> dict:
    """
    Analizza la pagina del manga e restituisce:
      { title, chapters: [{label, url, volume, chapter}], has_volumes }
    """
    r = session.get(url, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    # Titolo
    h1 = soup.find("h1")
    title = h1.get_text(strip=True) if h1 else "Manga"

    chapters = []
    seen = set()

    for a in soup.select('a[href*="/read/"]'):
        href = a.get("href", "")
        if not href or href in seen:
            continue
        seen.add(href)

        full_url = (href if href.startswith("http") else BASE_URL + href)
        full_url = ensure_list_style(full_url)

        # Testo del link — prendi tutti i testi figli
        parts = [t.strip() for t in a.stripped_strings]
        raw_label = " ".join(p for p in parts if p)
        # Rimuovi date (formato *GG Mese AAAA*)
        label = re.sub(r'\s*\*[^*]+\*\s*', '', raw_label).strip()
        # ...o senza asterischi, come fa ora il sito: "Capitolo 02 10 Novembre 2020"
        label = re.sub(r'(?i)\s+\d{1,2}\s+(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|'
                       r'settembre|ottobre|novembre|dicembre)\s+\d{4}$', '', label).strip()
        if not label:
            continue

        # Estrai numero volume e capitolo
        vol_m  = re.search(r'[Vv]olume\s*(\d+)', label)
        cap_m  = re.search(r'[Cc]apitolo\s*([\d.]+)', label)
        vol    = int(vol_m.group(1))    if vol_m  else None
        chap   = float(cap_m.group(1)) if cap_m  else None

        chapters.append({
            "label":   label,
            "url":     full_url,
            "volume":  vol,
            "chapter": chap,
        })

    # Il sito mostra i capitoli dal più recente: inverto per ordine crescente
    chapters.reverse()
    has_volumes = any(c["volume"] is not None for c in chapters)

    return {"title": title, "chapters": chapters, "has_volumes": has_volumes}


def get_chapter_images(chapter_url: str) -> list:
    """
    Carica la pagina del capitolo (style=list) ed estrae tutti gli URL immagine.
    Prova vari selettori CSS e fallback greedy.
    """
    r = session.get(chapter_url, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    found = []
    seen_urls = set()

    SELECTORS = [
        ".page img",
        ".reader-page img",
        "#chapter-images img",
        ".chapter-page img",
        ".pages-container img",
        'img[data-src*="cdn.mangaworld"]',
        'img[src*="cdn.mangaworld"]',
    ]

    def add_img(img_tag):
        src = img_tag.get("data-src") or img_tag.get("src") or ""
        src = src.strip()
        if src and src not in seen_urls and "cdn.mangaworld" in src:
            # Escludi copertine (/mangas/ senza /chapters/ o /pages/)
            if "mangas/" not in src or any(k in src for k in ("/chapters/", "/pages/")):
                seen_urls.add(src)
                found.append(src)

    for sel in SELECTORS:
        for img in soup.select(sel):
            add_img(img)

    # Fallback greedy: qualsiasi <img> con CDN che non sia copertina
    if not found:
        for img in soup.find_all("img"):
            add_img(img)

    return found


def download_image(url: str, dest: Path, referer: str, retries: int = 3) -> bool:
    """Scarica una singola immagine con retry esponenziale."""
    for attempt in range(retries):
        try:
            r = session.get(
                url,
                headers={"Referer": referer},
                timeout=30,
                stream=True,
            )
            r.raise_for_status()
            dest.parent.mkdir(parents=True, exist_ok=True)
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=16384):
                    if chunk:
                        f.write(chunk)
            return True
        except Exception:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise
    return False


def fetch_image_bytes(url: str, referer: str, retries: int = 3) -> bytes:
    """Scarica un'immagine e restituisce i bytes grezzi (per PDF/CBZ)."""
    for attempt in range(retries):
        try:
            r = session.get(url, headers={"Referer": referer}, timeout=30)
            r.raise_for_status()
            return r.content
        except Exception:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise
    return b""


def images_to_pdf(image_bytes_list: list, dest: Path):
    """Converte una lista di bytes-immagine in un singolo PDF."""
    from PIL import Image
    dest.parent.mkdir(parents=True, exist_ok=True)
    pil_images = []
    for data in image_bytes_list:
        try:
            img = Image.open(io.BytesIO(data)).convert("RGB")
            pil_images.append(img)
        except Exception:
            pass
    if not pil_images:
        raise ValueError("Nessuna immagine valida per il PDF")
    first = pil_images[0]
    rest  = pil_images[1:]
    first.save(dest, "PDF", save_all=True, append_images=rest,
               resolution=150.0)


def images_to_cbz(image_bytes_list: list, filenames: list, dest: Path):
    """Impacchetta una lista di bytes-immagine in un archivio CBZ (ZIP)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, data in zip(filenames, image_bytes_list):
            zf.writestr(fname, data)


# ─────────────────────────────────────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────────────────────────────────────
class NobumangaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nobumangadownloader")
        self.geometry("960x720")
        self.minsize(700, 500)
        self.configure(bg=BG)

        # Icona app
        try:
            icon_path = Path(__file__).parent / "icon.png"
            if icon_path.exists():
                icon_img = tk.PhotoImage(file=str(icon_path))
                self.iconphoto(True, icon_img)
        except Exception:
            pass  # Nessun problema se l'icona manca

        # Stato interno
        self.manga_info      = None
        self.chapter_vars    = {}   # url -> BooleanVar
        self.is_downloading  = False
        self.output_dir      = tk.StringVar(value=str(Path.home() / "Manga"))
        self.log_queue       = queue.Queue()
        self.format_var      = tk.StringVar(value="cbz")  # "img" | "cbz" | "pdf"

        self._configure_styles()
        self._build_ui()
        self._poll_log()

    # ── stile ttk ──────────────────────────────────────────────────────────
    def _configure_styles(self):
        s = ttk.Style(self)
        s.theme_use("default")
        s.configure("TScrollbar",
                    troughcolor=BG2, background=BG3, bordercolor=BG2,
                    arrowcolor=TEXT2, relief="flat")
        s.configure("TProgressbar",
                    troughcolor=BG2, background=ACCENT,
                    bordercolor=BG2, lightcolor=ACCENT, darkcolor=ACCENT)

    # ── costruzione UI ─────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()
        self._build_controls()
        self._build_main()

    def _build_header(self):
        hdr = tk.Frame(self, bg=BG4, pady=14)
        hdr.pack(fill="x")

        logo = tk.Label(hdr,
                        text="⬛ Nobumangadownloader",
                        font=("Segoe UI", 17, "bold"),
                        bg=BG4, fg=ACCENT)
        logo.pack(side="left", padx=22)

        site_lbl = tk.Label(hdr,
                             text="▸ MangaWorld",
                             font=("Segoe UI", 10),
                             bg=BG4, fg=TEXT2)
        site_lbl.pack(side="right", padx=22)

    def _build_controls(self):
        frame = tk.Frame(self, bg=BG, pady=10)
        frame.pack(fill="x", padx=18, pady=(10, 0))

        # ── URL ──
        url_row = tk.Frame(frame, bg=BG)
        url_row.pack(fill="x", pady=3)

        tk.Label(url_row, text="URL Manga:", width=14, anchor="e",
                 bg=BG, fg=TEXT2, font=("Segoe UI", 10)).pack(side="left")

        self.url_var = tk.StringVar()
        url_entry = tk.Entry(url_row, textvariable=self.url_var,
                             bg=BG2, fg=TEXT, insertbackground=TEXT,
                             font=("Segoe UI", 10), relief="flat", bd=6)
        url_entry.pack(side="left", fill="x", expand=True, padx=8)
        url_entry.bind("<Return>", lambda e: self.analyze())

        self.analyze_btn = self._btn(url_row, "🔍  Analizza", ACCENT, "white",
                                     self.analyze)
        self.analyze_btn.pack(side="left")

        # ── Cartella output ──
        out_row = tk.Frame(frame, bg=BG)
        out_row.pack(fill="x", pady=3)

        tk.Label(out_row, text="Output:", width=14, anchor="e",
                 bg=BG, fg=TEXT2, font=("Segoe UI", 10)).pack(side="left")

        tk.Entry(out_row, textvariable=self.output_dir,
                 bg=BG2, fg=TEXT, insertbackground=TEXT,
                 font=("Segoe UI", 10), relief="flat", bd=6
                 ).pack(side="left", fill="x", expand=True, padx=8)

        self._btn(out_row, "📁  Sfoglia", BG3, TEXT2,
                  self._choose_dir).pack(side="left")

        # ── Formato output ──
        fmt_row = tk.Frame(frame, bg=BG)
        fmt_row.pack(fill="x", pady=3)

        tk.Label(fmt_row, text="Formato:", width=14, anchor="e",
                 bg=BG, fg=TEXT2, font=("Segoe UI", 10)).pack(side="left")

        fmt_inner = tk.Frame(fmt_row, bg=BG)
        fmt_inner.pack(side="left", padx=8)

        formats = [
            ("cbz",  "📦  CBZ",          GREEN,  "Archivio fumetto (aperto con Komga, YACReader…)"),
            ("pdf",  "📄  PDF",           YELLOW, "Documento PDF — una pagina = una tavola"),
            ("img",  "🖼  Immagini",      TEXT2,  "Singole immagini in cartella"),
        ]
        for val, label, color, tip in formats:
            rb = tk.Radiobutton(
                fmt_inner,
                text=label,
                variable=self.format_var,
                value=val,
                bg=BG, fg=color,
                selectcolor=BG4,
                activebackground=BG, activeforeground=color,
                font=("Segoe UI", 10, "bold"),
                relief="flat", padx=10, cursor="hand2",
            )
            rb.pack(side="left", padx=6)
            # Tooltip semplice
            rb.bind("<Enter>", lambda e, t=tip: self._show_tip(t))
            rb.bind("<Leave>", lambda e: self._show_tip(""))

        self.tip_lbl = tk.Label(fmt_row, text="", bg=BG, fg=TEXT2,
                                 font=("Segoe UI", 8, "italic"))
        self.tip_lbl.pack(side="left", padx=6)

    def _build_main(self):
        # Pannello superiore: lista capitoli
        self._build_chapter_panel()
        # Pannello inferiore: log
        self._build_log_panel()

    def _build_chapter_panel(self):
        panel = tk.Frame(self, bg=BG2, bd=0)
        panel.pack(fill="both", expand=True, padx=18, pady=(12, 0))

        # ── barra titolo + selezione ──
        topbar = tk.Frame(panel, bg=BG2)
        topbar.pack(fill="x", padx=10, pady=(10, 4))

        self.manga_title_lbl = tk.Label(
            topbar, text="Nessun manga analizzato",
            font=("Segoe UI", 12, "bold"), bg=BG2, fg=TEXT2)
        self.manga_title_lbl.pack(side="left")

        btn_r = tk.Frame(topbar, bg=BG2)
        btn_r.pack(side="right")
        self._btn(btn_r, "✓ Tutti",   BG3, TEXT2, lambda: self._select_all(True)).pack(side="left", padx=2)
        self._btn(btn_r, "✗ Nessuno", BG3, TEXT2, lambda: self._select_all(False)).pack(side="left", padx=2)

        # ── scroll lista capitoli ──
        list_outer = tk.Frame(panel, bg=BG2)
        list_outer.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(list_outer, bg=BG2, highlightthickness=0)
        sb = ttk.Scrollbar(list_outer, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=BG2)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self._canvas_window = self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        self.canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.canvas.bind_all("<MouseWheel>",   self._on_mousewheel)
        self.canvas.bind_all("<Button-4>",     lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>",     lambda e: self.canvas.yview_scroll( 1, "units"))

        # ── footer: contatore + progress + download ──
        footer = tk.Frame(panel, bg=BG3, pady=8)
        footer.pack(fill="x", side="bottom")

        left_f = tk.Frame(footer, bg=BG3)
        left_f.pack(side="left", padx=12, fill="x", expand=True)

        self.sel_count_lbl = tk.Label(left_f, text="0 capitoli selezionati",
                                       bg=BG3, fg=TEXT2, font=("Segoe UI", 9))
        self.sel_count_lbl.pack(anchor="w")

        self.progress_lbl = tk.Label(left_f, text="",
                                      bg=BG3, fg=TEXT2, font=("Segoe UI", 8))
        self.progress_lbl.pack(anchor="w")

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(left_f, variable=self.progress_var,
                                             maximum=100, length=300,
                                             style="TProgressbar")
        self.progress_bar.pack(anchor="w", pady=2, fill="x")

        self.download_btn = self._btn(footer, "⬇  Scarica selezionati",
                                       GREEN, BG, self.start_download,
                                       font=("Segoe UI", 11, "bold"),
                                       padx=22, pady=8)
        self.download_btn.config(state="disabled")
        self.download_btn.pack(side="right", padx=12)

    def _build_log_panel(self):
        log_frame = tk.Frame(self, bg=BG, pady=4)
        log_frame.pack(fill="x", padx=18, pady=(8, 12))

        header = tk.Frame(log_frame, bg=BG)
        header.pack(fill="x")
        tk.Label(header, text="▸ Log", bg=BG, fg=TEXT2,
                 font=("Segoe UI", 9, "bold")).pack(side="left")

        self._btn(header, "Pulisci", BG2, TEXT2, self._clear_log,
                  font=("Segoe UI", 8), padx=6, pady=2).pack(side="right")

        self.log_text = tk.Text(log_frame, bg="#0b0b16", fg=TEXT2,
                                font=("Consolas", 9), relief="flat",
                                height=8, state="disabled", wrap="word")
        log_sb = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_sb.set)
        log_sb.pack(side="right", fill="y")
        self.log_text.pack(fill="x")

        # Tag colori log
        for color in (TEXT, TEXT2, GREEN, YELLOW, ACCENT, ORANGE, PURPLE):
            self.log_text.tag_configure(color, foreground=color)

    # ── helper widget ───────────────────────────────────────────────────────
    @staticmethod
    def _btn(parent, text, bg, fg, command, font=("Segoe UI", 10), padx=12, pady=5):
        return tk.Button(parent, text=text, bg=bg, fg=fg,
                         font=font, relief="flat", padx=padx, pady=pady,
                         activebackground=bg, activeforeground=fg,
                         cursor="hand2", command=command)

    # ── scroll ──────────────────────────────────────────────────────────────
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self._canvas_window, width=event.width)

    # ── log ─────────────────────────────────────────────────────────────────
    def log(self, msg: str, color: str = TEXT2):
        self.log_queue.put((msg, color))

    def _poll_log(self):
        try:
            while True:
                msg, color = self.log_queue.get_nowait()
                self.log_text.configure(state="normal")
                self.log_text.insert("end", msg + "\n", color)
                self.log_text.see("end")
                self.log_text.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(80, self._poll_log)

    def _clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    # ── selezione ───────────────────────────────────────────────────────────
    def _select_all(self, val: bool):
        for v in self.chapter_vars.values():
            v.set(val)
        self._update_sel_count()

    def _update_sel_count(self):
        n = sum(1 for v in self.chapter_vars.values() if v.get())
        self.sel_count_lbl.configure(text=f"{n} capitoli selezionati")
        self.download_btn.configure(state="normal" if n > 0 and not self.is_downloading else "disabled")

    # ── cartella ────────────────────────────────────────────────────────────
    def _choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.output_dir.get())
        if d:
            self.output_dir.set(d)

    def _show_tip(self, text: str):
        self.tip_lbl.configure(text=text)

    # ── analizza ────────────────────────────────────────────────────────────
    def analyze(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("URL mancante", "Inserisci l'URL della pagina manga.")
            return
        if not url.startswith("http"):
            url = "https://" + url
        if not SITE_RE.match(url):
            messagebox.showwarning("URL errato",
                                    f"L'URL deve essere di {BASE_URL}\nEs: {BASE_URL}/manga/123/nome-manga/")
            return

        self.manga_title_lbl.configure(text="Analisi in corso…", fg=YELLOW)
        self.analyze_btn.configure(state="disabled")
        self.log(f"→ Analisi: {url}", YELLOW)

        def run():
            try:
                info = parse_manga_page(url)
                self.manga_info = info
                self.after(0, self._populate_chapters, info)
            except Exception as exc:
                self.after(0, self.manga_title_lbl.configure,
                           {"text": f"Errore: {exc}", "fg": ACCENT})
                self.log(f"✗ Errore analisi: {exc}", ACCENT)
            finally:
                self.after(0, self.analyze_btn.configure, {"state": "normal"})

        threading.Thread(target=run, daemon=True).start()

    # ── popola lista capitoli ───────────────────────────────────────────────
    def _populate_chapters(self, info: dict):
        self.chapter_vars.clear()

        for w in self.scroll_frame.winfo_children():
            w.destroy()

        title     = info["title"]
        chapters  = info["chapters"]
        has_vols  = info["has_volumes"]

        n = len(chapters)
        self.manga_title_lbl.configure(
            text=f"📚  {title}   ({n} capitoli)",
            fg=TEXT)
        kind = "con volumi 📖" if has_vols else "solo capitoli"
        self.log(f"✓ Trovati {n} capitoli — {kind}", GREEN)

        if has_vols:
            # Raggruppa per volume
            by_vol: dict = {}
            for c in chapters:
                key = c["volume"] or 0
                by_vol.setdefault(key, []).append(c)

            for vol_num in sorted(by_vol.keys()):
                label = f"Volume {vol_num:02d}" if vol_num else "Extra / Senza Volume"
                # Intestazione volume
                vhdr = tk.Frame(self.scroll_frame, bg=BG3)
                vhdr.pack(fill="x", padx=6, pady=(8, 2))
                tk.Label(vhdr, text=f"📖  {label}",
                         font=("Segoe UI", 10, "bold"),
                         bg=BG3, fg=YELLOW).pack(anchor="w", padx=10, pady=4)
                # Capitoli del volume
                for c in by_vol[vol_num]:
                    self._add_chapter_row(self.scroll_frame, c, indent=28)
        else:
            for c in chapters:
                self._add_chapter_row(self.scroll_frame, c, indent=10)

        self._update_sel_count()

    def _add_chapter_row(self, parent, chapter: dict, indent: int = 10):
        url = chapter["url"]
        var = tk.BooleanVar(value=True)
        self.chapter_vars[url] = var

        row = tk.Frame(parent, bg=BG2, cursor="hand2")
        row.pack(fill="x", padx=6, pady=1)

        cb = tk.Checkbutton(row, variable=var,
                             bg=BG2, fg=TEXT,
                             activebackground=BG2,
                             selectcolor=BG4,
                             bd=0, relief="flat",
                             command=self._update_sel_count)
        cb.pack(side="left", padx=(indent, 0))

        lbl = tk.Label(row, text=chapter["label"],
                       font=("Segoe UI", 9),
                       bg=BG2, fg=TEXT, anchor="w")
        lbl.pack(side="left", padx=4, pady=3, fill="x", expand=True)

        def toggle(e, v=var):
            v.set(not v.get())
            self._update_sel_count()

        row.bind("<Button-1>", toggle)
        lbl.bind("<Button-1>", toggle)

    # ── download ────────────────────────────────────────────────────────────
    def start_download(self):
        if self.is_downloading or not self.manga_info:
            return

        # Capitoli selezionati
        url_set  = {url for url, var in self.chapter_vars.items() if var.get()}
        selected = [c for c in self.manga_info["chapters"] if c["url"] in url_set]
        if not selected:
            return

        out_base = Path(self.output_dir.get())
        title    = sanitize(self.manga_info["title"])
        has_vols = self.manga_info["has_volumes"]
        fmt      = self.format_var.get()   # "img" | "cbz" | "pdf"

        fmt_label = {"img": "Immagini 🖼", "cbz": "CBZ 📦", "pdf": "PDF 📄"}[fmt]

        self.is_downloading = True
        self.download_btn.configure(state="disabled", text="⏳  Scaricamento…")
        self.progress_var.set(0)
        self.progress_lbl.configure(text="")

        EXT_MAP = {".jpg": ".jpg", ".jpeg": ".jpg",
                   ".png": ".png", ".webp": ".webp", ".gif": ".gif"}

        def chapter_output_base(chapter):
            """Restituisce la cartella (img) o il percorso senza estensione (cbz/pdf)."""
            chap_name = sanitize(chapter["label"])
            if has_vols and chapter["volume"]:
                base = out_base / title / f"Volume {chapter['volume']:02d}"
            else:
                base = out_base / title
            return base / chap_name

        def run():
            total = len(selected)
            self.log(f"\n{'═'*50}", PURPLE)
            self.log(f"  ▸ {title}", PURPLE)
            self.log(f"  ▸ {total} capitoli — formato: {fmt_label}", PURPLE)
            self.log(f"  ▸ Output: {out_base / title}", PURPLE)
            self.log(f"{'═'*50}", PURPLE)

            for i, chapter in enumerate(selected, 1):
                chap_url = chapter["url"]
                try:
                    self.log(f"\n[{i}/{total}] {chapter['label']}…", YELLOW)

                    images = get_chapter_images(chap_url)
                    if not images:
                        self.log("  ⚠ Nessuna immagine trovata — capitolo premium?", ORANGE)
                        continue

                    self.log(f"  → {len(images)} pagine trovate — download…", TEXT2)
                    base_path = chapter_output_base(chapter)

                    # ── Formato IMMAGINI ──────────────────────────────────
                    if fmt == "img":
                        folder = base_path
                        folder.mkdir(parents=True, exist_ok=True)

                        def dl_img(args):
                            idx, img_url = args
                            raw_ext = os.path.splitext(img_url.split("?")[0])[1].lower()
                            ext  = EXT_MAP.get(raw_ext, ".jpg")
                            dest = folder / f"{idx:03d}{ext}"
                            if dest.exists() and dest.stat().st_size > 0:
                                return True
                            return download_image(img_url, dest, chap_url)

                        with ThreadPoolExecutor(max_workers=CONCURRENT_DL) as ex:
                            results = list(ex.map(dl_img, enumerate(images, 1)))

                        ok = sum(1 for r in results if r)
                        self.log(f"  ✓ {ok}/{len(images)} immagini salvate in {folder.name}/", GREEN)

                    # ── Formato CBZ / PDF ─────────────────────────────────
                    else:
                        ext      = ".cbz" if fmt == "cbz" else ".pdf"
                        # non with_suffix: "Capitolo 10.5" diventerebbe "Capitolo 10"
                        out_file = base_path.with_name(base_path.name + ext)

                        # Salta se già esiste
                        if out_file.exists() and out_file.stat().st_size > 1024:
                            self.log(f"  ⏭ Già presente: {out_file.name}", TEXT2)
                            continue

                        # Scarica tutte le immagini in parallelo come bytes
                        def dl_bytes(args):
                            idx, img_url = args
                            raw_ext = os.path.splitext(img_url.split("?")[0])[1].lower()
                            ext_i   = EXT_MAP.get(raw_ext, ".jpg")
                            fname   = f"{idx:03d}{ext_i}"
                            data    = fetch_image_bytes(img_url, chap_url)
                            return fname, data

                        with ThreadPoolExecutor(max_workers=CONCURRENT_DL) as ex:
                            raw_results = list(ex.map(dl_bytes, enumerate(images, 1)))

                        filenames  = [r[0] for r in raw_results if r[1]]
                        img_bytes  = [r[1] for r in raw_results if r[1]]
                        ok = len(img_bytes)

                        if ok == 0:
                            self.log("  ✗ Nessun byte scaricato!", ACCENT)
                            continue

                        self.log(f"  → {ok} pagine scaricate — creazione {ext.upper()[1:]}…", TEXT2)

                        if fmt == "cbz":
                            images_to_cbz(img_bytes, filenames, out_file)
                            size_kb = out_file.stat().st_size // 1024
                            self.log(f"  ✓ {out_file.name}  ({size_kb} KB)", GREEN)
                        else:  # pdf
                            images_to_pdf(img_bytes, out_file)
                            size_kb = out_file.stat().st_size // 1024
                            self.log(f"  ✓ {out_file.name}  ({size_kb} KB)", GREEN)

                except Exception as exc:
                    self.log(f"  ✗ Errore: {exc}", ACCENT)

                pct = (i / total) * 100
                self.after(0, self.progress_var.set, pct)
                self.after(0, self.progress_lbl.configure,
                           {"text": f"Capitolo {i} di {total}  ({pct:.0f}%)"})

            self.log(f"\n{'═'*50}", GREEN)
            self.log(f"  ✓ Download completato!", GREEN)
            self.log(f"{'═'*50}", GREEN)
            self.after(0, self._download_done)

        threading.Thread(target=run, daemon=True).start()

    def _download_done(self):
        self.is_downloading = False
        self.download_btn.configure(state="normal", text="⬇  Scarica selezionati")
        self._update_sel_count()
        messagebox.showinfo(
            "✓ Completato!",
            f"Download completato!\n\nCartella:\n{self.output_dir.get()}"
        )


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = NobumangaApp()
    app.mainloop()
