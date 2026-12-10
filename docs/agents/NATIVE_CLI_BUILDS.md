# Native Coding-CLIs: Build und Verwaltung

Nur nach ausdruecklichem Aufruf, ohne Root-Rechte und auf nativem Linux x86_64/glibc. Builds unter
Windows, macOS, ARM und musl werden beim Build abgelehnt. Unter WSL2 muss
zusätzlich zum Linux-Dateisystem der freie Platz auf dem Windows-Laufwerk
der VHDX ausreichen. Das Setup ermittelt das Laufwerk über den registrierten
Distributionspfad. Fehlt eine eindeutige oder messbare Zuordnung, stoppt der
Versuch. Die Prüfung startet weder einen Agenten noch einen Dienst.
Ein vollständiger WSL-Build muss separat abgenommen werden. Planen funktioniert
plattformübergreifend und folgt unter Windows keinen Datenpfad-Junctions.
Bestehende Installationen unter `/opt` werden von diesem Helper nicht verwaltet.
Der Qwen-Builder hat einen eigenen Installationspfad.

## Aufruf und Status

```sh
python3 scripts/agents/install_cli.py opencode
python3 scripts/agents/install_cli.py codex_cli install --plan
bash scripts/tools/opencode_install.sh --plan
bash scripts/tools/aider_install.sh --plan --hashed-lock /absolute/reviewed.txt --lock-sha256 REVIEWED_SHA256
```

Standard ist `plan`. Schnittstelle:
`install_cli.py TOOL [plan|install|update|uninstall|doctor|status|check] [OPTIONS]`. TOOL:
`opencode`, `aider`, `codex_cli`, `openhands`. Optionen: `--plan`, `--dry-run`,
`--data-dir ABSOLUTE`, `--toolchain-bin ABSOLUTE`, `--hashed-lock ABSOLUTE`, `--lock-sha256 SHA256`.
Unbekannte Argumente werden abgelehnt.

Die Wrapper `scripts/tools/TOOL_ACTION.sh` waehlen ihre benannte Aktion und reichen Argumente
unveraendert weiter. Sie starten den Helper mit `python3 -I -B`. Install-Wrapper bauen
beziehungsweise bereiten Quellen vor; `--plan` und `--dry-run` verhindern jede Aktion. Wrapper bei
Bedarf mit `bash` aufrufen.

`install` verwendet bereits gueltige Nachweise desselben Pins unter dem Lock wieder. `update` baut
denselben geprueften Pin bewusst neu, niemals die aktuelle Branch-Spitze. Neue Pins erfordern eine
erneute Quellen-, Lizenz- und Build-Pruefung. `status`, `doctor` und `check` pruefen nur
Integritaetsnachweise, ohne Agent, Login, Versionsaufruf, Provider-Test oder Netzwerkzugriff; sie
reparieren nichts.

Rueckgabecodes: **0** fuer Plan, gueltigen Zustand oder Deaktivierung; **1** bei fehlender
Installation fuer `check`/`doctor`; **2** bei Ablehnung oder Fehler. `status` liefert bei fehlender
Installation 0 mit `state: absent`. Native CLIs melden `built` und `runtime_ready: true`: Artefakt
gebaut und Integritaet geprueft, aber kein Nachweis fuer Login, Modelle oder Laufzeitgesundheit.
SDK-Quellen melden `state: source-prepared, runtime_ready: false`; auch ein erfolgreicher `check`
bedeutet hier keine betriebsbereite Anwendung.

## Gepruefte Quellen und Builds

GitHub-Metadaten, Lizenzen und Build-Dateien wurden am 2026-10-29 an diesen vollstaendigen Commits
geprueft. `config/agents/native_clis.json` enthaelt deren SHA256-Nachweise; Abhaengigkeitshashes
werden nicht erfunden.

| ID        | Offizielle Quelle mit festem Commit                                                                                           | Lizenz                    |
| --------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------------------- |
| opencode  | [anomalyco/opencode](https://github.com/anomalyco/opencode/tree/f023f7c36c090260a49c6e4da0ff69cbbd10c168)                     | MIT, `LICENSE`            |
| aider     | [Aider-AI/aider](https://github.com/Aider-AI/aider/tree/5dc9490bb35f9729ef2c95d00a19ccd30c26339c)                             | Apache-2.0, `LICENSE.txt` |
| codex_cli | [openai/codex](https://github.com/openai/codex/tree/8fdf6472955749a731fd9e4b8ffc218e8e80c51d)                                 | Apache-2.0, `LICENSE`     |
| openhands | [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk/tree/47bbc5e8392c4c75b7f77a1da38bed4a9f53d6a5) | MIT, `LICENSE`            |

### OpenCode

Der feste
[packageManager](https://github.com/anomalyco/opencode/blob/f023f7c36c090260a49c6e4da0ff69cbbd10c168/package.json)
verlangt vorhandenes Bun 1.4.4. Im Quellwurzelverzeichnis:
`bun install --frozen-lockfile --ignore-scripts`, danach
`bun run --cwd packages/cli build --single --skip-install`. `--skip-install` ist nur nach Pruefung
der vorbereiteten Pakete `@opentui/core` 0.7.0 und `@opencode-ai/pty` 0.3.1 erlaubt. So entfaellt
das zusaetzliche, nicht eingefrorene `bun install` des Build-Skripts. Fehlende Abhaengigkeiten oder
Build-Dateien fuehren zum Abbruch, nicht zu Ersatzlaunchern.

Artefakt: `source/packages/cli/dist/cli-linux-x64/bin/opencode`, keine Desktop-App. Das
Upstream-Skript bereinigt sein dist-Verzeichnis im neuen Checkout selbst; Build-Helfer koennen
weitere Build-Dateien herunterladen.

### Aider

Die festen
[requirements](https://github.com/Aider-AI/aider/blob/5dc9490bb35f9729ef2c95d00a19ccd30c26339c/requirements.txt)
enthalten keine Hashes und teilweise Versionsbereiche. Für einen neuen Build ist ein
Hash-Lock erforderlich. Bei einer extern geprüften Datei sind `--hashed-lock` und
`--lock-sha256` gemeinsam anzugeben. Der Lock muss alle
plattform-/Python-spezifischen Abhängigkeiten einschließlich `build`, `setuptools`,
`setuptools-scm` und deren Abhängigkeiten abdecken. Format:
`package[extras]==version --hash=sha256:...`; Kommentare und Fortsetzungszeilen sind erlaubt,
Includes, URLs, Indizes, Versionsbereiche und Umgebungsmarker nicht. Installation nur gehashter
Wheels mit `--require-hashes --only-binary=:all: --no-deps`.

Das Setup fragt Pfad und unabhängig geprüften SHA256-Wert im Fenster
„Build-Voraussetzungen“ vor dem Stapellauf ab. Es prüft Dateiformat und Hash
offline. Bei abgebrochener oder fehlgeschlagener Freigabe überspringt es
Aider. Eine fertige Lockdatei wird mit dem Setup derzeit nicht ausgeliefert.

**Wenn du noch keine Lockdatei hast:** Wähle „Lockdatei automatisch erzeugen
und installieren“ und bestätige den GitHub- und PyPI-Abruf. Das Setup prüft
den gepinnten Quellstand und lädt Wheels für die aktive Python-Version.
Es erzeugt daraus eine lokale SHA256-Lockdatei und installiert mit
`--require-hashes` aus demselben lokalen Wheel-Verzeichnis. Das schützt die
Build-Eingaben vor Änderungen zwischen Download und Installation. Eine
unabhängige Prüfung der darüber bereitgestellten Paketversionen bleibt ein
separater Nachweis. Fehlt ein kompatibles Wheel, stoppt der Build.

Für einen unabhängig vorbereiteten Lock bleibt die manuelle Auswahl möglich.

1. Erfasse in einer separaten Build-Umgebung alle zum Quellstand gehörenden
   Laufzeit- und Build-Abhängigkeiten einschließlich ihrer transitiven Pakete.
2. Wähle für jedes Paket eine exakte, kompatible Version und prüfe die
   Herkunft und SHA256-Werte der vorgesehenen Wheels. Schreibe jeweils eine
   Zeile im oben beschriebenen Format. Die Upstream-`requirements.txt`
   reicht dafür alleine nicht aus.
3. Prüfe den vollständigen Lock und halte seinen SHA256-Wert getrennt fest.
   `sha256sum /absoluter/pfad/aider-lock.txt` berechnet den Dateihash zum
   Abgleich. Der Hash allein sagt nichts über die Herkunft der Pakete aus.
4. Wähle Aider erneut und gib den absoluten Dateipfad und den erwarteten
   Hash ein. Die Vorabprüfung bestätigt Format und Integrität. Ob der Lock
   vollständig ist, zeigt erst der anschließende Build mit `pip check`.

Eine private venv nutzt vorhandenes `python3` (>=3.10,<3.15). Build:
`python -I -m build --wheel --no-isolation`; lokales Wheel mit `--no-index --no-deps` installieren,
danach `pip check`. Keine globale Python-Änderung, kein Editiermodus und keine ungeprüften
Backend-Downloads. Fehlende Pakete bedeuten Abbruch.

Artefakt: `venv/bin/aider`, Einstiegspunkt `aider.main:main`. Lock-Hash und venv-Verzeichnisinhalt
werden zusätzlich nachgewiesen.

### Codex

Die feste
[toolchain](https://github.com/openai/codex/blob/8fdf6472955749a731fd9e4b8ffc218e8e80c51d/codex-rs/rust-toolchain.toml)
verlangt vorhandene echte `cargo`- und `rustc`-Programme der Version 1.95.0. Rustup-Shims sind
gesperrt. `--toolchain-bin` kann auf deren vorhandenes `bin`-Verzeichnis zeigen;
Systemvoraussetzungen muessen separat bereitstehen.

In `source/codex-rs`: `cargo build --locked --release --bin codex`. Artefakt:
`source/codex-rs/target/release/codex`.

### OpenHands: SDK-Quellen, keine Anwendung oder Laufzeit

`openhands install` laedt und prueft ausschliesslich die festen SDK-Quellen. Kein SDK-Build, keine
Python-Abhaengigkeiten, kein Server, Docker oder Image. Pruefartefakt: `source/LICENSE`, zusaetzlich
Hash des SDK-Quellverzeichnisses. Marker und Status bleiben `runtime_ready: false`,
`state: source-prepared`. Fuer die Ausfuehrung werden ein separat bereitgestellter netzwerkloser
Worker mit SDK im selben Prozess und ein manuell vorbereitetes/geprueftes Worker-Image benoetigt.
Die Lizenzdatei ist kein ausfuehrbares Agentenartefakt.

## Ablage und Sicherheit

Basis: `${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/ID/native-coding`.
`--data-dir` hat Vorrang. Datenpfade muessen absolut, benutzereigen und ohne Schreibrechte fuer
Gruppe/Andere sein; Traversierung und Symlink-Vorfahren sind gesperrt. Builds nutzen `.lock`,
`versions/FULL_COMMIT-RANDOM_ID/`, `source/`, privates `build-home/` sowie bei Bedarf `venv/`,
`wheels/` und `requirements.hashed.txt`.

`current/OWNED.json` dokumentiert Eigentuemer, UID, Quelle, Commit, Lizenz, Build-Datei-Hashes,
Artefaktpfad/SHA256 und Bereitschaft. Nur vollstaendig gepruefte Versionen werden per atomarem
Austausch des `current`-Symlinks aktiviert. Die Artefaktpfade oben gelten relativ zu `current/`;
globale PATH-Links gibt es nicht. `uninstall` prueft diese Nachweise und entfernt nur `current`.
Quellen, Builds, Marker, Zugangsdaten, Fehlversuche und `/opt` bleiben erhalten. Keine rekursive
Loeschung; manipulierte Nachweise erfordern manuelle Pruefung. Fehler vor der Aktivierung lassen die
bisherige Version unveraendert.

Die Build-Umgebung ist eingeschraenkt: privates HOME und eigene Konfigurations-, Cache- und
Temporaerverzeichnisse; keine uebernommenen Zugangsdaten, Traces, Shell-Hooks, Python-Pfade,
Cargo-Wrapper oder Provider-/Proxy-Einstellungen. Git nutzt nur HTTPS, ohne Hooks,
Credential-Helfer, Eingabeaufforderungen oder Submodule. Quelle, HEAD und Build-Nachweise werden vor
und nach dem Build geprueft. Mindestens 20 GiB freier Platz fuer OpenCode/Codex, 10 GiB fuer
Aider/SDK. Jeder Subprozess hat 3600 Sekunden Zeitlimit; Build-Ausgaben werden verworfen, Metadaten
groessenbegrenzt gelesen. Fehler und Zeitueberschreitungen brechen ohne Prozessausgaben oder Traces
ab. Builds sind weder netzwerklos noch eine Betriebssystem-Sandbox und sollten nicht in sensiblen
Benutzerkonten laufen.

## Tests

```sh
python3 -m unittest discover -s tests -p test_native_coding_clis.py -v
```

Die Tests ersetzen Build-/Prozessaufrufe durch Mocks und pruefen unter anderem Pins, Lizenzen,
Wrapper, Pfad-/Ressourcenschutz, Nachweise, Wiederverwendung, Zeitlimits und SDK-Quellenstatus.
Keine Installation, Downloads, Builds, Anmeldung oder Agentenausfuehrung. Echte Upstream-Builds sind
weiterhin ungeprueft.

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
python3 -I -B scripts/tool_commands.py show aider
python3 -I -B scripts/tool_commands.py show opencode
```

### SSH-Aktionen: `aider`

Kein freigegebener unbeaufsichtigter Docker-freier Adapter. Der Plan nennt
vorhandene Skriptpfade; diese nicht ungeprueft ausfuehren. Die
tool-spezifischen Plattform-, Lizenz- und Laufzeitgrenzen oben gelten weiterhin.

Fuer die interaktive Installation nach Pruefung `bash setup_ultimate.sh` im
VPS-Terminal oeffnen, dort im Tool-Management das gewuenschte Tool
`Aider` (ID `aider`) waehlen und die Einzelfreigaben lesen.
Fehlt der Eintrag oder ist der native Weg gesperrt, hier stoppen: keine
Legacy-/Docker-Ausweichinstallation und kein automatischer Plattformwechsel.

### SSH-Aktionen: `opencode`

Kein freigegebener unbeaufsichtigter Docker-freier Adapter. Der Plan nennt
vorhandene Skriptpfade; diese nicht ungeprueft ausfuehren. Die
tool-spezifischen Plattform-, Lizenz- und Laufzeitgrenzen oben gelten weiterhin.

Fuer die interaktive Installation nach Pruefung `bash setup_ultimate.sh` im
VPS-Terminal oeffnen, dort im Tool-Management das gewuenschte Tool
`OpenCode` (ID `opencode`) waehlen und die Einzelfreigaben lesen.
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
