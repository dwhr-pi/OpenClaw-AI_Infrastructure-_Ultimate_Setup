# P0-B: Quellen vor Ausführung prüfen

Stand: 02.11.2026, einschließlich OpenClaw-Fortsetzung. Schutz-Teilsatz,
**kein neuer fertiger Installer**. Die regulaeren Ollama-/K3s-Tool-Einstiege
führen keine veränderlichen Internet-Skripte mehr aus; OpenClaw führt keinen
ungepinnten Clone-/Pull-/Paketpfad mehr aus. Vorhandene Programme, Modelle, Cluster, Dienste,
Konfigurationen und Installationsstatus bleiben unverändert.

## Befund und Breaking Change

Die bisherigen Dateien `scripts/tools/ollama_install.sh` und
`scripts/tools/k3s_install.sh` führten folgende veränderliche Quellen direkt aus:

```text
Historisch, NICHT ausfuehren:
curl -fsSL https://ollama.com/install.sh | sh
curl -sfL https://get.k3s.io | sh -
```

Dabei fehlten unveränderlicher Quell-Pin, vorgelagerte Integritätsprüfung und
eine technische Trennung vom möglichen Dienst-/Clusterstart. Ein lokal
vorhandenes `ollama` wurde zudem ohne verwalteten Herkunftsnachweis als Erfolg
akzeptiert. Diese automatischen Pfade sind jetzt bewusst gesperrt.

**Auswirkung:** Die alten automatischen Einstiege bleiben gesperrt. K3s zeigt
im Tool-Menü weiterhin den Quellenplan. Ollama und OpenClaw können im Menü
nach ausdrücklicher Bestätigung den lokalen nativen Build starten.

## Nativer Build aus dem Tool-Menü

Der Menüpfad nutzt das lokale Core-Playbook auf Ubuntu 24.04 mit systemd.
Ubuntu 24.04 unter WSL2 ist eine vorgesehene Abnahmeplattform.
Ubuntu 22.04 kann Ollama nach ausdrücklicher Freigabe experimentell bauen,
wenn systemd aktiv ist und die Buildverträge erfüllt sind. Für OpenClaw gilt
weiterhin Ubuntu 24.04. Ein erfolgreicher Plan belegt keinen Laufzeittest.
Unter WSL2 muss systemd vor dem Build aktiv sein. Die Einrichtung und der
Neustart erfolgen separat.

[Microsoft-Anleitung zu systemd in WSL](https://learn.microsoft.com/en-us/windows/wsl/systemd)

Er benötigt `ansible-playbook`, die bereits bereitgestellten Build-Werkzeuge
und `~/.config/openclaw-core/build.json` als private Datei mit Modus `0600`.
Diese Datei enthält ausschließlich überprüfte Quell-Pins und Toolchain-Angaben.
Für Ollama sind `core_ollama_commit`, `core_go_version` und `core_go_bin`
erforderlich. Für OpenClaw sind es `core_openclaw_commit`, `core_node_version`,
`core_node_bin`, `core_pnpm_version` und `core_pnpm_bin`. Die Versionswerte
müssen zur Ausgabe der jeweiligen Tools passen. Beide Komponenten können in
derselben Datei beschrieben werden.

Das Menü übergibt nur die ausgewählte Komponente. Das Playbook legt nach dem
Build seinen eigenen Nachweis unter `/opt/openclaw-core/` ab und registriert
die separate systemd-Unit. Das Menü übernimmt diesen Build nicht in den
Legacy-Installationsstatus. Einrichtung, Start und Migration bleiben getrennt.

## Rein lesender Plan

Die weiteren Legacy-Einstiege `scripts/base_install.sh` und
`scripts/vps_standalone.sh` delegieren jetzt ebenfalls sofort an den jeweiligen
Quellen-Guard, bevor Paketinstallation, OpenClaw-Build, Workspace-Initialisierung
oder Cluster-Abfragen beginnen. Ihr restlicher Legacy-Code samt Funktionsdefinitionen
bleibt vorerst als **nicht erreichbare Migrationsreferenz** für bestehende
isolierte Funktionstests erhalten, nicht als freigegebener Installationspfad.
Die zusätzlichen Ollama-/K3s-Vendor-Pipes wurden auch aus diesen Altteilen entfernt.
Breaking Change: Basis-/VPS-Legacy-Assistenten führen keine automatische Einrichtung
mehr durch. Diese Abschaltung ist notwendig, damit die zwei Tool-Sperren nicht
durch einen zweiten Einstieg umgangen werden.

```bash
bash scripts/tools/ollama_install.sh --plan
bash scripts/tools/k3s_install.sh --plan
bash scripts/tools/openclaw_install.sh --plan
```

Auch ein Aufruf ohne Optionen plant nur. Code 3 bedeutet **nicht installiert**.
Der interaktive K3s-Dispatcher fängt den Planpfad vor generischer
Logbereinigung, Speicherprüfung, Installationssperre, Messung und
Status-/Autostart-Verarbeitung ab. Sein UI-Rückgabewert ist kein
Installationsnachweis. Direkte Legacy-Aufrufe aus Profilskripten erhalten Code 3;
Profile können deshalb abbrechen statt einen Scheinerfolg zu vermerken.

Die Wrapper benutzen ihren eigenen Repositorypfad, nicht ein geerbtes
`INSTALL_DIR`, und laden keine Status-/Workspace-Helfer. Fehlt der Prüfhelfer,
wird geschlossen abgebrochen.

## Bereits vorhandene Quellenbytes prüfen

Eine bewusst bereitgestellte kleine JSON-Datei muss genau diese Felder haben:

| Feld | Vertrag |
| --- | --- |
| `schema` | Ganzzahl 1 |
| `tool` | `ollama`, `k3s` oder `openclaw`, passend zum aufgerufenen Wrapper |
| `source_commit` | Voller, nicht nullgesetzter 40-stelliger Hex-Commit |
| `url` | Exakte GitHub-Archivadresse für offiziellen Owner/Repo und diesen Commit |
| `sha256` | Separat geprüfte 64-stellige Hex-Prüfsumme, nicht nur Nullen |
| `size` | Exakte Bytezahl, mindestens 1, maximal 1 GiB |

Erlaubte Formen sind `https://github.com/ollama/ollama/archive/COMMIT.tar.gz`
und `https://github.com/k3s-io/k3s/archive/COMMIT.tar.gz`; für OpenClaw
`https://github.com/openclaw/openclaw/archive/COMMIT.tar.gz`. `COMMIT` muss im echten
Vertrag durch den tatsächlich geprüften vollen Commit ersetzt sein. Es wird
hier kein Release, Hash oder baubarer Quellstand erfunden oder freigegeben.

```bash
bash scripts/tools/ollama_install.sh --verify-source \
  --manifest /srv/reviewed/ollama-source.json \
  --artifact /srv/reviewed/ollama-source.tar.gz
```

Beide Dateien müssen bereits existieren und absolute, unverlinkte Pfade sein.
Keine Links/Junctions in Elternpfaden, keine Hardlinks oder Geraetedateien.
Die JSON-Datei ist auf 64 KiB begrenzt; doppelte/zusatzliche Felder, Branches,
fremde Quellen, falsche Größen und Hashes werden abgewiesen. Die Quelle wird
blockweise gelesen und auf Austausch/Aenderung waehrend des Lesens geprüft.
Fehlende Dateien führen zu Code 1, nicht zu einem Netzwerk-Fallback.

Auch bei richtiger Prüfsumme lautet der Wrapper-Code 3. Der Bericht trennt
`verified: true` von `installed: false`, `authenticity_verified: false` und
`archive_contents_verified: false`. **Das Archiv wird nicht entpackt oder
ausgeführt.** Eine erfolgreiche Byteprüfung beweist weder offiziellen Ursprung
noch sicheren/baubaren Archivinhalt, Runtime-Bereitschaft oder eine Signatur.

Ein vom selben kompromittierbaren Kanal bezogener Hash ist kein unabhängiger
Vertrauensanker. Der Manifestvertrag muss separat reviewt/authentisiert werden;
die [Minisign-Releaseprüfung](SIGNED_RELEASES.md) des Setups ersetzt keine
Upstream-Artefaktprüfung. Vor einem späteren Build müssen die tatsächlich
verwendeten Bytes erneut geprüft und in einen kontrollierten Build-Snapshot
übernommen werden. Es wird kein dauerhafter Vertrauensmarker erzeugt.

## Bestehende Alternativpfade und ihre Grenzen

- [Native Core-Playbooks](SECURE_CORE_REFACTOR.md) verlangen volle Quell-Pins und
  explizite Toolchains. Sie sind ein separat zu prüfender Migrationspfad,
  kein aus diesem Menü automatisch gestarteter Installer. Quell-Pins allein
  sind keine vollständige Supply-Chain-Abnahme aller Buildabhängigkeiten.
- [GitOps-Bootstrap](GITOPS_SMALL_VPS.md) besitzt einen getrennten Artefaktvertrag
  und eigenständige Apply-Freigaben. Dieser Schutzpatch startet ihn nicht.
- [P0-A-Uninstall-Schutz](P0_A_CORE_UNINSTALL.md) für Ollama/OpenClaw bleibt
  bestehen. K3s-Uninstall und weitere Legacy-Skripte werden nicht pauschal mitgehaertet.

## Abnahme und Rollback

### Fortsetzung: OpenClaw

`scripts/tools/openclaw_install.sh` ist jetzt derselbe feste, isoliert aufgerufene
Quellen-Guard statt eines schreibenden Installers. Kein `git clone`/`git pull`,
kein `sudo chown`, kein `/opt/openclaw`-Zugriff, keine Paket-Hooks und kein
Status-Tracking. Ein vorhandener Checkout wird weder aktualisiert noch adoptiert.
**Breaking Change:** Auch die bisherige automatische OpenClaw-Neuinstallation
und das in diesem Installer versteckte Update sind gesperrt. Bestehende
Programme können weiterhin separat nach ihren bestehenden Betriebswegen genutzt
werden; diese Betriebswege sind dadurch nicht pauschal sicherheitsabgenommen.

Der [alte Installertext](legacy/OPENCLAW_INSTALL_PRE_P0B_2026_11_01.md) bleibt
als nicht ausführbare historische Referenz erhalten. Die bisherigen isolierten
Paket-Fehlerhandler-Tests werden gegen diesen Text mit vollständigen Stubs
weitergeführt; sie sind kein Runtime-Nachweis für den neuen Guard.
Die neue Guard-Suite prüft den echten OpenClaw-Wrapper und den Menüpfad,
offizielle/abweichende Manifestquelle und die Nicht-Installation bei gültigem Hash.
[Lokale Abnahme vom 02.11.2026 mit Prüfgrenzen](quality/2026-11-02-openclaw-menu-acceptance.md).

### Nachweise des ersten Ollama-/K3s-Teilsatzes

`tests/test_core_source_gate.py` prüft synthetische Quellenbytes, Manipulationen,
fehlende Dateien im Offline-Fall, Schema-/Pin-/URL-Fehler, Hardlinks, sensible
Fehlerausgaben sowie die echten Shell-Wrapper gegen einen Python-Spy. Die echte
Basis-/VPS-Delegation wird ebenfalls gegen denselben Spy geprüft. Die echte
Menüfunktion wird mit Stubs gegen vorzeitige Installations-Nebenwirkungen geprüft.
Die Ubuntu-24.04-P0-CI führt die neue Suite und Shell-Syntaxprüfungen aus.
Hier wurden keine echten Quellen heruntergeladen, gebaut oder ausgeführt.

Lokale Nachweise vom 01.11.2026 (ueberlappende Auswahlen, nicht addieren):

- Neue Quellen-/Wrapper-/Menue-Suite: 16 Tests; der echte Symlink-Test ist unter
  Windows mangels Berechtigung übersprungen, die uebrigen Tests bestehen.
- Breite Auswahl einschließlich P0-Safety, Legacy-Uninstall, Shell-Tools,
  Registry, Navigation, Medienstatus und ComfyUI: 108 Tests, 105 bestanden,
  drei Symlink-Skips unter Windows.
- Zusätzliche Quellen-/Shell-Manager-/Shell-Fehler-Auswahl nach Schließen der
  Basis-/VPS-Zugaenge: 32 Tests, 31 bestanden, ein Symlink-Skip unter Windows.
- Vollständiger statischer Repositorycheck: 0 Fehler, 802 bestehende
  Metadatenhinweise. Shell-Syntax, ShellCheck und shfmt für die fünf
  geänderten Shell-Dateien ohne Befund. Geänderte Markdown-Dokumente lintfrei.
- Kein vollständiger neuer Windows-Discovery-Lauf, keine Online-CI-/Linux-Host-
  oder Build-/Runtime-Abnahme. Die CI-Erweiterung ist kein lokal mit Actionlint
  oder einer YAML-Laufzeit validierter Workflow.

Rollback nur als reviewter Code-Revert; keine Nutzdaten oder Marker löschen.
Ein Revert auf die alten Direktinstaller reaktiviert das dokumentierte
Supply-Chain-Risiko und ist deshalb kein empfohlener Betriebs-Workaround.

## Naechster Teilsatz

1. Reviewte Quell-/Toolchain-Vertraege mit authentisierter Herkunft,
   sicherer Extraktion und frischem isolierten Build verbinden; erst nach echter
   Build-/Smoke-Abnahme einen getrennten Runtime-Nachweis erzeugen.
2. Dienstregistrierung/-start und Statusmigration separat freigeben; danach
   Fresh-Host-Abnahme auf Ubuntu 24.04 amd64 und ARM. P0-B insgesamt bleibt offen.
