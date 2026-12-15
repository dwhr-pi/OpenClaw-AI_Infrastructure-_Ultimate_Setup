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
