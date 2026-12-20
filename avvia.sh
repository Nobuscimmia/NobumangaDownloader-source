#!/bin/bash
echo ""
echo "  ╔══════════════════════════════════════════╗"
echo "  ║       Nobumangadownloader Setup           ║"
echo "  ╚══════════════════════════════════════════╝"
echo ""

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "  [ERRORE] Python 3 non trovato. Installa Python 3.8+"
    exit 1
fi

echo "  [OK] Python trovato: $(python3 --version)"
echo ""
echo "  Installazione dipendenze..."
pip3 install -r requirements.txt --quiet

echo "  [OK] Dipendenze installate"
echo ""
echo "  Avvio Nobumangadownloader..."
echo ""
python3 nobumangadownloader.py
