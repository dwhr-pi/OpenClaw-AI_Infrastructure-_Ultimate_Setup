# Port Matrix

Diese Matrix listet die wichtigsten Standardports im Repo. Standardregel ab jetzt: Dienste werden
nach Möglichkeit nur auf `127.0.0.1` gebunden und erst bewusst über Tunnel oder Reverse Proxy
freigegeben.

## Kernports

|  Port | Dienst      | Kategorie  | Hinweis                                   |
| ----: | ----------- | ---------- | ----------------------------------------- |
|  3000 | Open WebUI  | UI         | häufiger UI-Port, lokal binden           |
|  3001 | Grafana     | Monitoring | Auth und starke Passwoerter setzen        |
|  3002 | Huginn      | Automation | Setup-Empfehlung; upstream nutzt oft 3000 |
|  3003 | Langfuse    | LLMOps     | Prompt-/Trace-Daten schützen             |
|  3004 | Uptime Kuma | Monitoring | Monitoring nicht offen exponieren         |
|  4000 | LiteLLM     | Gateway    | Upstream-Keys nur in `.env`               |
|  5432 | PostgreSQL  | Data       | nie ohne Auth / Firewall öffnen          |
|  6333 | Qdrant      | RAG        | nur intern oder mit Proxy                 |
|  7700 | Meilisearch | Search     | Indexdaten können sensibel sein          |
|  9090 | Prometheus  | Monitoring | intern halten                             |
| 11434 | Ollama      | Runtime    | lokal oder im privaten Netz halten        |

## Automation, Apps und Office

|  Port | Dienst        | Kategorie  | Hinweis                            |
| ----: | ------------- | ---------- | ---------------------------------- |
|  1880 | Node-RED      | Automation | Flows und Credentials schützen    |
|  3006 | Metabase      | BI         | nur mit Rollenmodell betreiben     |
|  5678 | n8n           | Automation | Workflow-Credentials extern halten |
|  8004 | Healthchecks  | Monitoring | Cron-Metadaten intern halten       |
|  8010 | Paperless-ngx | Office     | Dokumentdaten sensibel behandeln   |
|  8055 | Directus      | Apps       | API-/CMS-Rechte trennen            |
|  8081 | Stirling PDF  | Office     | nur intern freigeben               |
|  8082 | Nextcloud     | Office     | TLS, Backup und MFA einplanen      |
|  8083 | NocoDB        | Apps       | DB-Zugriff begrenzen               |
|  8090 | Appsmith      | Apps       | nur intern oder via Auth           |
| 10000 | Budibase      | Apps       | Low-Code-Instanzen absichern       |

## Smart Home, Media und Edge

|  Port | Dienst                       | Kategorie  | Hinweis                                      |
| ----: | ---------------------------- | ---------- | -------------------------------------------- |
|  1883 | Mosquitto                    | IoT        | MQTT nicht offen ins Internet hängen        |
|  8099 | Zigbee2MQTT                  | IoT        | lokale Funkgeraete besonders schützen       |
|  8123 | Home Assistant               | IoT        | extern nur über Tunnel/Proxy                |
|  8188 | ComfyUI                      | Media      | GPU-Frontend intern halten                   |
|  7860 | Stable Diffusion WebUI Forge | Media      | kann mit anderen KI-UIs kollidieren          |
| 12101 | Rhasspy                      | Voice      | Audiodaten und Mikrofonzugriffe schützen    |
| 19999 | Netdata                      | Monitoring | Host-Telemetrie nicht offen veröffentlichen |

## Storage und Infrastruktur

| Port | Dienst        | Kategorie | Hinweis                             |
| ---: | ------------- | --------- | ----------------------------------- |
| 8003 | Airbyte       | Data      | Konnektoren und Secrets beachten    |
| 9000 | MinIO API     | Storage   | Access Keys niemals im Repo         |
| 9001 | MinIO Console | Storage   | Console nur intern oder via Auth    |
| 9998 | Apache Tika   | Dokumente | Parser nicht ungeschützt freigeben |

## Aktuelle Port-Risiken

- mehrere UIs konkurrieren konzeptionell um klassische Webports wie `3000`
- Huginn upstream nutzt oft `3000`; im Setup ist deshalb bewusst `3002` reserviert, damit OpenClaw
  `3000` und Grafana `3001` frei bleiben
- `Flowise`, `LangFlow`, `LibreChat`, `AnythingLLM` und weitere UI-Stacks sind noch nicht repo-weit
  auf feste Default-Ports normiert
- lokale Compose-Stacks und spätere K3s-Ingress-Pfade brauchen noch eine gemeinsame
  Port-/Hostname-Taxonomie

## Empfehlung

Vor größeren Installationen zuerst Port- und Ressourcenprüfung laufen lassen:

```bash
bash scripts/operations/check_port_conflicts.sh
```

## Zusatz: Sicherheitskritische Ports

| Port               | Dienst           | Freigabe                       |
| ------------------ | ---------------- | ------------------------------ |
| 11434              | Ollama           | niemals öffentlich            |
| 18789              | OpenClaw Gateway | niemals öffentlich            |
| 6443               | Kubernetes API   | nur VPN/Admin                  |
| 8123               | Home Assistant   | nur VPN/Reverse Proxy mit Auth |
| 8188               | ComfyUI          | nur lokal/VPN                  |
| 25/465/587/993/995 | Mailserver       | nur nach Hardening             |

## Lokale Portbelegung prüfen

Die **Port-Analyse** im Setup gleicht lokale TCP- und UDP-Bindungen mit
`config/ports.yml` ab. Sie zeigt reservierte Ports, Ports ohne
Setup-Zuordnung und die Bindung an Loopback, alle Schnittstellen oder
eine Netzwerkschnittstelle. Ein Eintrag bei der Setup-Zuordnung bezeichnet
den vorgesehenen Dienst. Ob er tatsächlich lauscht, muss bei Bedarf
vor Ort geprüft werden.

```bash
bash scripts/port_check.sh
```

Die Prüfung läuft lokal unter Linux oder WSL und benötigt `ss`. Sie sendet
keine Pakete und beurteilt keine Internet-Erreichbarkeit, Routerfreigaben
oder Windows-Portweiterleitungen.

Für einen Dienst am Internetanschluss ist zunächst zu entscheiden, ob er
überhaupt von außen erreichbar sein muss. Öffne keinen Port allein wegen
seiner Nummer oder weil der Router ihn anbietet. Ein öffentliches
Webangebot benötigt einen gezielt eingerichteten HTTPS-Einstieg. Datenbanken,
Modell-APIs und Verwaltungsoberflächen sollten standardmäßig lokal oder über
einen privaten Zugang erreichbar sein. Prüfe Router-Weiterleitungen und die
Host-Firewall getrennt von dieser lokalen Bestandsaufnahme.
