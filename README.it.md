<div align="center">

<img src="icon.png" width="96" alt="Icona di Nobumangadownloader">

# Nobumangadownloader 2

**Scarica i capitoli dei manga da MangaWorld in CBZ, PDF o immagini.**
Una piccola finestra, cartelle in ordine.

[English](README.md) · **Italiano**

[**⬇ Scarica per Windows**](../../releases/latest) · [Come si usa](#come-si-usa) · [Problemi comuni](#problemi-comuni)

![Versione](https://img.shields.io/badge/versione-2.0-e94560)
![Piattaforma](https://img.shields.io/badge/piattaforma-Windows%20%7C%20Linux%20%7C%20macOS-444)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![UI](https://img.shields.io/badge/UI-Tkinter-444)

<img src="docs/screenshots/download.png" width="820" alt="Download di una serie divisa in volumi">

<sub>Titoli inventati.</sub>

</div>

---

## Che cos'è

Incolli l'indirizzo della pagina di un manga su MangaWorld: l'app elenca i
capitoli, tu spunti quelli che vuoi e lei li salva in cartelle ordinate, pronti
per il tuo lettore di fumetti. Senza account e senza impostazioni.

Questa è la **versione leggera**: un solo file Python. L'app più grande, con
libreria e lettore integrato, ha la sua pagina:
**[nobumanga-downloader](https://github.com/Nobuscimmia/nobumanga-downloader)**.
Sono due programmi diversi.

## Funzioni

| | |
|---|---|
| 📚 **Volumi e capitoli** | Legge l'elenco dei capitoli e lo raggruppa per volume quando lo fa il sito. |
| ☑️ **Scegli tu** | Singoli capitoli, tutti o nessuno, con il contatore. |
| 📦 **Tre formati** | **CBZ** per i lettori di fumetti, **PDF**, o **immagini singole** in una cartella. |
| ⚡ **Veloce** | Quattro pagine alla volta, fino a tre tentativi ciascuna. |
| ⏯️ **Salta quello che hai già** | Rifai partire lo stesso download: i capitoli finiti non vengono riscaricati. Con le immagini, nemmeno le singole pagine. |
| 🗂️ **Cartelle ordinate** | `Titolo / Volume 01 / Capitolo.cbz`, o `Titolo / Capitolo.cbz` senza volumi. |
| 📜 **Log a colori** | Che cosa sta scaricando, che cosa ha saltato e che cosa è andato storto. |

<div align="center">
<img src="docs/screenshots/volumes.png" width="400" alt="I capitoli raggruppati per volume">
<img src="docs/screenshots/select.png" width="400" alt="Quattro capitoli scelti, in PDF">
</div>

## Scarica e installa

**Windows**

1. Scarica **`NobumangaDownloader.exe`** dalla pagina **[Releases](../../releases/latest)**.
   Non si installa e non serve Python.
2. Aprilo. L'exe non è firmato, quindi Windows può mostrare *«PC protetto da
   Windows»*: clicca **Ulteriori informazioni → Esegui comunque**.

**Linux / macOS:** vedi [Avviarlo dal sorgente](#avviarlo-dal-sorgente).

## Come si usa

1. Apri MangaWorld nel browser, trova il manga e copia l'indirizzo della **sua
   pagina**, quella con l'elenco dei capitoli. È fatto così:
   `https://www.mangaworld.me/manga/123/titolo-del-manga/`.
2. Incollalo in **URL Manga** e premi **Analizza**.
3. Scegli il formato. Il **CBZ** è il migliore per lettori come Komga o YACReader.
4. Scegli la cartella con **Sfoglia**. Di base è `Manga`, nella tua cartella utente.
5. All'inizio i capitoli sono tutti spuntati. Con **Nessuno** li togli e spunti solo quelli che vuoi.
6. Premi **⬇ Scarica selezionati**.

Ottieni, per esempio:

```text
Manga/
├── La Cartografa delle Nuvole/
│   ├── Volume 01/
│   │   ├── Volume 01 Capitolo 01.cbz
│   │   └── Volume 01 Capitolo 02.cbz
│   └── Volume 02/ …
└── Il Faro Rosso/
    ├── Capitolo 04.pdf
    └── Capitolo 05.pdf
```

## Problemi comuni

| | |
|---|---|
| *URL errato* | Copia l'indirizzo della pagina del manga, che inizia con `https://www.mangaworld…/manga/`. |
| *Errore analisi* | Manca la connessione, la pagina non esiste o il sito è bloccato sulla tua rete. |
| *Nessuna immagine trovata* | Spesso è un capitolo premium, che non si può scaricare. Può anche darsi che il sito sia cambiato. |
| Il sito si è spostato | Ogni tanto cambia dominio. L'app accetta qualsiasi indirizzo `mangaworld`: copia quello attuale dal browser. |
| Il download si è fermato | Premi di nuovo **Scarica selezionati**: riprende dai capitoli che mancano. |

## Avviarlo dal sorgente

**Windows:** doppio clic su `install_e_avvia.bat`. Installa le dipendenze con pip e apre l'app.

**Linux / macOS:** `./avvia.sh`. Su Linux può servire `sudo apt install python3-tk`.

**A mano:**

```bash
pip install -r requirements.txt
python nobumangadownloader.py
```

Per creare l'exe:

```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --name NobumangaDownloader --icon icon.ico --add-data "icon.png;." nobumangadownloader.py
```

| File | Che cosa fa |
|---|---|
| `nobumangadownloader.py` | tutta l'app: lettura del sito, download, CBZ e PDF, finestra |
| `install_e_avvia.bat`, `avvia.sh` | installano le dipendenze e la avviano |

## Diritti

Scarica solo contenuti a cui **hai diritto** di accedere, per uso personale, e
sostieni autori, editori e traduttori comprando le loro opere. Sei responsabile
di come usi l'app. Non è affiliata a MangaWorld.

---

<div align="center">
<sub>© 2026 Nobuscimmia. Tutti i diritti riservati.</sub>
</div>
