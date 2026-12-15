# ACE-Step 1.5 UI, ChatMusician und Qwen2-Audio

Die drei Einträge stehen am Ende des Werkzeugmenüs. Ihre Installer holen
einen festgelegten Git-Commit in den privaten Setup-Datenordner. Der
installierte Umfang ist jeweils der Quellstand. Für WebUI, Audioanalyse oder
Musikgenerierung fehlen noch geprüfte native Laufzeitrezepte mit gesperrten
Abhängigkeiten und separat geprüften Modellartefakten.

| Menüeintrag | GitHub-Quelle | Umfang |
| --- | --- | --- |
| ACE_Step_15_UI | [ACE-Step 1.5, v0.1.8](https://github.com/ACE-Music/ACE-Step-1.5/tree/dce621408bee8c31b4fcf4811682eb9359e1bc94) | Gradio-Quellen am gleichen Pin wie der bestehende Basispaket-Installer, in einem eigenen Verzeichnis. |
| ChatMusician | [ChatMusician](https://github.com/hf-lin/ChatMusician/tree/440e65ee637156bbde28c63189dcbafbb974f2b6) | Upstream-Quellen für Musik in ABC-Notation und die Demo. |
| Qwen2_Audio | [Qwen2-Audio](https://github.com/QwenLM/Qwen2-Audio/tree/595360e82b5839c1507492ec83cae5bda6d5c7d4) | Upstream-Beispiele und Webdemo für Audioanalyse. |

## Aufruf über SSH

Im Setup-Checkout als normaler Benutzer ausführen. Für jeden Checkout
prüft der Installer mindestens 2 GiB freien Zielspeicher. Er lädt keine
Modellgewichte und startet keine Dienste.

```bash
bash scripts/tools/ace_step_15_ui_install.sh
bash scripts/tools/chatmusician_install.sh
bash scripts/tools/qwen2_audio_install.sh
```

Die Quellverzeichnisse liegen unter
`~/.openclaw_ultimate_user_data/tools/`, sofern
`OPENCLAW_USER_DATA_DIR` keinen anderen Datenordner vorgibt. Pro Tool stehen
die entsprechenden Skripte mit Suffix `_status.sh`, `_doctor.sh`,
`_update.sh` und `_uninstall.sh` bereit. Der Doctor prüft die gespeicherten
Nachweise. Die Deinstallation entfernt nur den unveränderten, vom Setup
verwalteten Bestand. Änderungen am Quellstand vorher separat sichern.

<!-- BEGIN GENERATED VPS SSH -->

## VPS ueber SSH bedienen

Voraussetzung: ein bereits gepruefter Setup-Checkout und ein selbst eingerichteter
SSH-Alias `vps` (Benutzer, Host und Schluessel in deiner SSH-Konfiguration).
Alternativ `vps` durch `BENUTZER@VPS_HOST` ersetzen. Den Host-Fingerprint vorher
unabhaengig pruefen; keine Host-Key-Pruefung abschalten. Keine Zugangsdaten in Git.

Auf deinem Client (PowerShell, Linux oder macOS):

```bash
ssh -t vps
```

Danach **im Linux-Terminal des VPS**. Den Pfad bei einem Branch-Checkout anpassen;
ein Windows-/Desktop-Tool wird durch SSH nicht zu einer VPS-Anwendung:

```bash
cd "$HOME/openclaw_ultimate_setup" || exit 1
test -f scripts/tool_commands.py || exit 1
```

Zuerst nur den Offline-Plan lesen (keine Installation und kein Dienststart):

```bash
python3 -I -B scripts/tool_commands.py show ace_step_15_ui
python3 -I -B scripts/tool_commands.py show chatmusician
python3 -I -B scripts/tool_commands.py show qwen2_audio
```

### SSH-Aktionen: `ace_step_15_ui`

Kein freigegebener unbeaufsichtigter Docker-freier Adapter. Der Plan nennt
vorhandene Skriptpfade; diese nicht ungeprueft ausfuehren. Die
tool-spezifischen Plattform-, Lizenz- und Laufzeitgrenzen oben gelten weiterhin.

Fuer die interaktive Installation nach Pruefung `bash setup_ultimate.sh` im
VPS-Terminal oeffnen, dort im Tool-Management das gewuenschte Tool
`ACE_Step_15_UI` (ID `ace_step_15_ui`) waehlen und die Einzelfreigaben lesen.
Fehlt der Eintrag oder ist der native Weg gesperrt, hier stoppen: keine
Legacy-/Docker-Ausweichinstallation und kein automatischer Plattformwechsel.

### SSH-Aktionen: `chatmusician`

Kein freigegebener unbeaufsichtigter Docker-freier Adapter. Der Plan nennt
vorhandene Skriptpfade; diese nicht ungeprueft ausfuehren. Die
tool-spezifischen Plattform-, Lizenz- und Laufzeitgrenzen oben gelten weiterhin.

Fuer die interaktive Installation nach Pruefung `bash setup_ultimate.sh` im
VPS-Terminal oeffnen, dort im Tool-Management das gewuenschte Tool
`ChatMusician` (ID `chatmusician`) waehlen und die Einzelfreigaben lesen.
Fehlt der Eintrag oder ist der native Weg gesperrt, hier stoppen: keine
Legacy-/Docker-Ausweichinstallation und kein automatischer Plattformwechsel.

### SSH-Aktionen: `qwen2_audio`

Kein freigegebener unbeaufsichtigter Docker-freier Adapter. Der Plan nennt
vorhandene Skriptpfade; diese nicht ungeprueft ausfuehren. Die
tool-spezifischen Plattform-, Lizenz- und Laufzeitgrenzen oben gelten weiterhin.

Fuer die interaktive Installation nach Pruefung `bash setup_ultimate.sh` im
VPS-Terminal oeffnen, dort im Tool-Management das gewuenschte Tool
`Qwen2_Audio` (ID `qwen2_audio`) waehlen und die Einzelfreigaben lesen.
Fehlt der Eintrag oder ist der native Weg gesperrt, hier stoppen: keine
Legacy-/Docker-Ausweichinstallation und kein automatischer Plattformwechsel.

Das interaktive Setup bleibt nach bewusster Freigabe im SSH-Terminal erreichbar:

```bash
bash setup_ultimate.sh
```

Keine automatische Installation, kein Browser-/Modell-/Produktivdienststart durch diese Dokumentation.
Nach jedem bewusst ausgefuehrten Befehl den Exitcode unmittelbar mit `echo $?` pruefen;
zum Verlassen des VPS-Terminals `exit` verwenden.

[SSH-Voraussetzungen und Sicherheitsgrenzen](../HEADLESS_SETUP.md) | [Befehle aller registrierten Tools](../generated/HEADLESS_TOOL_COMMANDS.md)

Dieser Abschnitt wird aus der Registry erzeugt. Pflege: `python3 -I -B scripts/quality/tool_ssh_docs.py --write`.

<!-- END GENERATED VPS SSH -->
