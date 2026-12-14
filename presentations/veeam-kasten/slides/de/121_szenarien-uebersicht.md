---
layout: default
num: '11 · Übersicht'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">11 · Übersicht</div>

# Ein Muster, <span class="accent">vier</span> Szenarien<span class="dot">.</span>

<p class="lede" style="font-size: 26px; margin-bottom: 22px;">
Vorbereiten → <b>Sichern</b> (RunAction) → Kaputt machen → <b>Zurückholen</b> (RestoreAction) → Prüfen
</p>

<table class="mapping">
  <thead><tr><th style="width: 7%">#</th><th style="width: 25%">Szenario</th><th style="width: 34%">Vorfall</th><th style="width: 34%">Technik</th></tr></thead>
  <tbody>
    <tr><td class="col-topic">S1</td><td class="col-aspect">Nur Ressourcen</td><td>Namespace weg, nur YAML</td><td>Policy + Export · Restore nebenan</td></tr>
    <tr><td class="col-topic">S2</td><td class="col-aspect">Granular Restore</td><td>ConfigMap kaputt · Daten weg · <code>delete ns</code></td><td><code>includeResources</code> · RestorePoint aus Content</td></tr>
    <tr><td class="col-topic">S3</td><td class="col-aspect">PostgreSQL</td><td><code>DROP TABLE</code> · <code>delete ns</code></td><td>Blueprint: <code>pg_dumpall</code> → S3</td></tr>
    <tr><td class="col-topic">S4</td><td class="col-aspect">Vault (Raft)</td><td>Secret + Policy gelöscht · <code>delete ns</code></td><td>Blueprint: Raft-Snapshot, Restore in leeres Vault</td></tr>
  </tbody>
</table>

<v-clicks>
<ul class="tips">
  <li>Jeder Vorfall wird <b>vor</b> dem Restore nachweisbar gemacht: Marker, <code>sha256sum</code>, Testdaten</li>
  <li>Jede Action wird bis <code>Complete</code> beobachtet – <code>kubectl get … -w</code>, nicht „sieht gut aus“</li>
</ul>
</v-clicks>

<!--
Reihenfolge = steigende Komplexität:
S1 ohne Daten (appConfigOnly), S2 mit PVC-Daten und Filtern, S3/S4 anwendungskonsistent per Kanister-Blueprint.

Gemeinsame Bausteine, die in allen vier vorkommen:
- RunAction (actions.kio.kasten.io) mit generateName → immer `kubectl create -f`, nie `apply`.
- RestoreAction liegt im ZIEL-Namespace.
- Nach `kubectl delete ns` sind die RestorePoints weg, die cluster-scoped RestorePointContent des Exports nicht →
  RestorePoint daraus neu anlegen (S2, S3, S4).

Manifeste: github.com/stuttgart-things/platform-engineering-showcase/tree/main/kasten
(kubernetes-resources-only, granular-restore, postgres-blueprint, vault-raft-blueprint).
-->
