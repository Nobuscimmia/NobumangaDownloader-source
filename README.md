<div align="center">

<img src="icon.png" width="96" alt="Nobumangadownloader icon">

# Nobumangadownloader 2

**Download manga chapters from MangaWorld as CBZ, PDF or images.**
One small window, tidy folders.

**English** · [Italiano](README.it.md)

[**⬇ Download for Windows**](../../releases/latest) · [How to use it](#how-to-use-it) · [Common problems](#common-problems)

![Version](https://img.shields.io/badge/version-2.0-e94560)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-444)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![UI](https://img.shields.io/badge/UI-Tkinter-444)

<img src="docs/screenshots/download.png" width="820" alt="Downloading a series divided into volumes">

<sub>Made-up titles. The interface is in Italian: the buttons are translated below.</sub>

</div>

---

## What it is

Paste the address of a manga page on MangaWorld: the app lists the chapters, you
tick the ones you want and it saves them in tidy folders, ready for your comic
reader. No account and no settings.

This is the **lightweight version**: a single Python file. The bigger app, with
library and built-in reader, has its own page:
**[nobumanga-downloader](https://github.com/Nobuscimmia/nobumanga-downloader)**.
They are two different programs.

## Features

| | |
|---|---|
| 📚 **Volumes and chapters** | Reads the chapter list and groups it by volume when the site does. |
| ☑️ **Pick what you want** | Single chapters, all or none, with a counter. |
| 📦 **Three formats** | **CBZ** for comic readers, **PDF**, or **single images** in a folder. |
| ⚡ **Fast** | Four pages at a time, with up to three attempts for each. |
| ⏯️ **Skips what you have** | Start the same download again: finished chapters are not downloaded twice. With images, single pages too. |
| 🗂️ **Tidy folders** | `Title / Volume 01 / Chapter.cbz`, or `Title / Chapter.cbz` without volumes. |
| 📜 **Coloured log** | What is being downloaded, what was skipped and what went wrong. |

<div align="center">
<img src="docs/screenshots/volumes.png" width="400" alt="Chapters grouped by volume">
<img src="docs/screenshots/select.png" width="400" alt="Picking four chapters, in PDF">
</div>

## Download & install

**Windows**

1. Download **`NobumangaDownloader.exe`** from the **[Releases](../../releases/latest)**
   page. No installation and no Python needed.
2. Open it. The exe is not code-signed, so Windows may show *"Windows protected
   your PC"*: click **More info → Run anyway**.

**Linux / macOS:** see [Running from source](#running-from-source).

## How to use it

1. Open MangaWorld in your browser, find the manga and copy the address of **its
   page**, the one with the chapter list. It looks like
   `https://www.mangaworld.me/manga/123/manga-title/`.
2. Paste it in **URL Manga** and press **Analizza** (*Analyse*).
3. Choose the format. **CBZ** is the best one for readers such as Komga or YACReader.
4. Choose the folder with **Sfoglia** (*Browse*). By default it is `Manga`, in your user folder.
5. All chapters start ticked. Use **Nessuno** (*None*) to clear them and tick only those you want.
6. Press **⬇ Scarica selezionati** (*Download selected*).

You get, for example:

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

## Common problems

| | |
|---|---|
| *URL errato* (*wrong address*) | Copy the address of the manga page, starting with `https://www.mangaworld…/manga/`. |
| *Errore analisi* | No connection, the page does not exist, or the site is blocked on your network. |
| *Nessuna immagine trovata* | Often a premium chapter, which cannot be downloaded. The site may also have changed. |
| The site has moved | It changes domain now and then. The app accepts any `mangaworld` address: copy the current one from your browser. |
| The download stopped | Press **Scarica selezionati** again: it picks up from the missing chapters. |

## Running from source

**Windows:** double-click `install_e_avvia.bat`. It installs the dependencies with pip and opens the app.

**Linux / macOS:** `./avvia.sh`. On Linux you may need `sudo apt install python3-tk`.

**By hand:**

```bash
pip install -r requirements.txt
python nobumangadownloader.py
```

To build the exe:

```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --name NobumangaDownloader --icon icon.ico --add-data "icon.png;." nobumangadownloader.py
```

| File | What it does |
|---|---|
| `nobumangadownloader.py` | the whole app: site reading, downloads, CBZ and PDF, window |
| `install_e_avvia.bat`, `avvia.sh` | install the dependencies and start it |

## Rights

Download only content you **have the right to** access and keep, for personal use,
and support authors, publishers and translators by buying their work. You are
responsible for how you use the app. It is not affiliated with MangaWorld.

---

<div align="center">
<sub>© 2026 Nobuscimmia. All rights reserved.</sub>
</div>
