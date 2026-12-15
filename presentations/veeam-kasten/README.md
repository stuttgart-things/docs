# Veeam Kasten – Technical Deep Dive

Slidev-Präsentation zu Veeam Kasten (K10) für einen technischen Deep Dive mit Kollegen beim Kunden.
Basis ist **generisches Kubernetes**; OpenShift-Besonderheiten (Operator, Route, OAuth, SCC, ODF,
Routes/ImageStreams beim Restore) sind mit einem roten `OpenShift`-Badge markiert.
Das Deck ist zugleich Nachschlagewerk: die Snippets sind zum Kopieren gedacht, Hintergründe,
Doku-Links und offene Prüfpunkte (`⚠️ prüfen`) stehen in den Speaker Notes.

Gerendert über das [`stuttgart-things/dagger/slidev`](https://github.com/stuttgart-things/dagger/tree/main/slidev)
Modul — wie das `python-netzwerk`- und das `platform-engineering-harvester`-Deck. Nur die geschriebenen
Inhalte liegen im Git; `package.json`, `node_modules/`, `pnpm-lock.yaml` und `dist/` werden im Container erzeugt.

## Aufbau

```
.
├── slides.md        # Entry-Deck DEUTSCH — Headmatter + Cover + `src:`-Includes auf slides/de/
├── slides.en.md     # Entry-Deck ENGLISCH — gleiche Struktur, Includes auf slides/en/
├── slides/
│   ├── de/          # Kapitel-Partials Deutsch (00_agenda.md, 11_architektur.md, …)
│   └── en/          # dieselben Dateinamen auf Englisch
├── layouts/         # Vue-Layouts (cover, default, section) – aus python-netzwerk übernommen
├── components/      # Ocp.vue – OpenShift-Badge: <Ocp /> bzw. <Ocp label="ODF" />
├── glossar.py       # erzeugt die Glossar-Folien 130–140 (DE+EN) aus einer Quelle
├── setup/           # main.ts (lädt style.css), shiki.ts (dunkles Code-Theme), mermaid.ts (Diagramm-Farben)
├── style.css        # Hausstil (Kasten-Grün als Akzent, OpenShift-Rot nur für Markierungen)
├── theme.json       # lokale Theme-Metadaten (Fonts, Aspect Ratio)
└── vite.config.ts   # Dev-Server-Host-Freigaben
```

### Zwei Sprachen

Deutsch und Englisch sind zwei Entry-Decks über dieselben Layouts, Komponenten und Styles.
Jede Folie existiert unter **gleichem Dateinamen** in `slides/de/` und `slides/en/` – Änderungen immer in
beiden Sprachen nachziehen (Snippets/Code identisch, nur Text, Code-Kommentare und Notes übersetzt).
Für die englische Version in allen `dagger`-Befehlen unten `--slides ./slides.en.md` statt `./slides.md`
übergeben (das Modul schreibt die Datei im Container als `slides.md`, die relativen `src:`-Pfade bleiben gültig).

### Glossar

Die Folien `slides/de|en/130–140_*glossar*` werden von `glossar.py` erzeugt – Begriffe, Beispiele und Notes dort pflegen und
`python3 glossar.py` laufen lassen, nicht die erzeugten Dateien bearbeiten.

### Konventionen

| Element | Verwendung |
|---------|------------|
| `<Ocp />` | Badge an OpenShift-spezifischen Inhalten (Titel, Bullets, Agenda) |
| `class: 'is-ocp'` | ganze Folie OpenShift-spezifisch → roter Rand links, `oc` statt `kubectl` |
| `<ul class="tips">` | 2–4 Stolperfallen / Best Practices unter dem Snippet |
| `⚠️ prüfen` / `⚠️ verify` | in den Speaker Notes: nicht gegen die offizielle Doku verifiziert – gesammelt in [`OFFENE-PUNKTE.md`](./OFFENE-PUNKTE.md) |

## Per Task (Repo-Root)

```bash
task serve-slidev                                         # Deck + Sprache per gum wählen, Port 3030
task serve-slidev DECK=veeam-kasten SLIDES=slides.en.md PORT=3031
task export-slidev DECK=veeam-kasten SLIDES=slides.md     # → ./veeam-kasten-de.pdf
```

## Live-Dev-Server

Serviert das Deck auf <http://localhost:3030> mit Hot-Reload:

```bash
dagger call -m github.com/stuttgart-things/dagger/slidev serve \
  --slides ./slides.md \
  --style  ./style.css \
  --extras . \
  --addons @slidev/types \
  --port 3030 \
  up --progress plain
```

## Statischer Build

```bash
dagger call -m github.com/stuttgart-things/dagger/slidev build \
  --slides ./slides.md \
  --style  ./style.css \
  --extras . \
  --addons @slidev/types \
  export --path /tmp/veeam-kasten/dist
```

## Handout-PDF (ohne Notes)

```bash
dagger call -m github.com/stuttgart-things/dagger/slidev export \
  --slides ./slides.md \
  --style  ./style.css \
  --extras . \
  --addons @slidev/types \
  export --path /tmp/veeam-kasten/out
# → /tmp/veeam-kasten/out/slides-export.pdf
# Englisch: --slides ./slides.en.md und z. B. --path /tmp/veeam-kasten/out-en
```

## Stand

| Thema | Status |
|-------|--------|
| 00 Cover, Agenda, Kubernetes vs. OpenShift | ✅ |
| 01 Architektur & Installation (Snapshot ≠ Backup, Ressourcen-Landkarte, Helm, Operator, Primer, Lizenz, Storage-Grundlagen, NFS ohne Snapshots) | ✅ |
| 02 Location Profiles & Immutability (inkl. Ransomware-Szenario, S3 on-prem, Veeam Repository) | ✅ |
| 03 Export & Datamover (inkl. PVC-Daten: crash- vs. app-konsistent, Platz) | ✅ |
| 04 Policies & Policy-as-Code (Retention/GFS, Ad-hoc per On-Demand-Policy, Plattform vs. App-Team, GitOps: Argo CD + Flux) | ✅ |
| 05 Kanister & Blueprints | ✅ |
| 06 BlueprintBindings | ✅ |
| 07 Restore (inkl. Fallen beim Restore in neuen Namespace) | ✅ |
| 08 Transforms | ✅ |
| 09 DR & Multi-Cluster (inkl. GitOps-DR mit Flux und Argo CD) | ✅ |
| 10 Betrieb (Monitoring, Export-Alerts, UWM-Alerts, Reports, Troubleshooting, Restore-Tests, Werkzeuge) | ✅ |
| 11 Praxis-Szenarien (Ressourcen ohne PVC, Granular Restore, PostgreSQL-Blueprint, Vault-Raft-Blueprint) | ✅ |
| Fazit: 15 Top-Tipps · Abschluss: Q&A + Links | ✅ |
| Anhang: Glossar – alle 44 Kinds aus 11 API-Gruppen + Begriffe, mit Mini-Beispielen (aus `glossar.py`) | ✅ |

Versionsstand: Veeam Kasten 9.0.12 – Snippets gegen docs.kasten.io 9.0.12, das Helm-Chart 9.0.12 und das zertifizierte OpenShift-Operator-Bundle (Channel `stable`) geprüft. Beide Sprachen auf gleichem Stand (88 Folien je Sprache, komplett gerendert und auf Überläufe geprüft).
Die Szenarien in Thema 11 sind im Lab getestet; die Manifeste liegen in [`stuttgart-things/platform-engineering-showcase/kasten`](https://github.com/stuttgart-things/platform-engineering-showcase/tree/main/kasten).
Offene Prüfpunkte für den Kundentermin: [`OFFENE-PUNKTE.md`](./OFFENE-PUNKTE.md).
