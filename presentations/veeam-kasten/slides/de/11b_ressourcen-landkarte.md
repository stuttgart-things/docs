---
layout: default
num: '01 · Ressourcen-Landkarte'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Ressourcen-Landkarte</div>

# Drei Objekte <span class="accent">schreiben</span>, den Rest erzeugt Kasten<span class="dot">.</span>

```mermaid
flowchart LR
  subgraph own["Selbst angelegt · kasten-io · Git"]
    SEC["Secret<br/>S3-Credentials"] --> PRO["Profile<br/>config.kio · Endpoint, Bucket"]
    PRO --> POL["Policy<br/>config.kio · Selektor, Frequenz,<br/>backup + export, Retention"]
  end
  subgraph gen["Von Kasten erzeugt"]
    RUN["RunAction"] --> BA["BackupAction<br/>App-Namespace"]
    BA --> EA["ExportAction<br/>App-Namespace"]
    BA --> RP["RestorePoint<br/>App-Namespace · aggregiert"]
    RP -.-> RPC["RestorePointContent<br/>clusterweit"]
  end
  POL -->|Zeitplan / manuell| RUN
  EA -->|Kopia-Repo| S3[("S3-Bucket")]
```

<v-clicks>
<ul class="tips">
  <li>Alles unter <code>actions.kio.kasten.io</code> und <code>apps.kio.kasten.io</code> sind Aggregated APIs: per <code>kubectl get</code> sichtbar, aber nicht per <code>apply</code> anlegbar – Ausnahme: Actions per <code>create</code></li>
  <li>RestorePoint = ein Backup-Stand der App, nichts wird eingespielt, solange keine RestoreAction läuft</li>
</ul>
</v-clicks>

<!--
Beispiel für die Folie (Namespace mit ConfigMaps, Deployment, Service, stündlich + Export):
Selektor nur auf den Namespace, keine weiteren Filter → alle Ressourcen des Namespace werden gesichert.
Das vollständige YAML (Secret → Profile → Policy → RunAction → RestoreAction) steht in Szenario S1 (Thema 11).

- Selbst angelegt: Secret (Namespace kasten-io, Keys aws_access_key_id / aws_secret_access_key),
  Profile (config.kio.kasten.io, Thema 2), Policy (config.kio.kasten.io, Thema 4).
- Von Kasten erzeugt: RunAction (pro Lauf, Policy-Namespace), BackupAction und ExportAction im App-Namespace,
  RestorePoint im App-Namespace (apps.kio.kasten.io, aggregiert aus dem Katalog – kein etcd-Objekt),
  RestorePointContent clusterweit (bleibt, auch wenn der App-Namespace gelöscht wird).
- Aggregated APIs (Thema 1, CRDs vs. Aggregated APIs): Actions lassen sich per kubectl create anlegen
  (generateName), RestorePoints nur aus einer RestorePointContent (spec.restorePointContentRef), nicht frei per YAML.
- Glossar im Anhang: alle 44 Kinds mit Beispiel.
-->
