# ZEN Music AI Studio

Der erste Baustein erstellt einen lokalen Herkunftsdatensatz für einen Track.
Er enthält den Dateinamen, die Größe, SHA256 und die von dir angegebene
Herkunft, Lizenz und gegebenenfalls das verwendete Modell.

```bash
python3 tools/zen-music-ai-studio/inventory.py mix.wav \
  --origin 'Eigene Aufnahme' --license CC-BY-4.0 > mix.provenance.json
```

Der Befehl liest die Datei und schreibt JSON auf die Standardausgabe.
Die Lizenzangabe ist eine Selbstauskunft. Der Datensatz enthält keine
Lizenzprüfung, Signatur oder Prüfung, ob der Inhalt decodierbares Audio ist.
Musikgenerierung, Archivverwaltung und ein Setup-Installer folgen separat.
