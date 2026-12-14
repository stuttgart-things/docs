---
layout: default
num: 'Glossar · Begriffe I'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · Begriffe I</div>

# Sichern &amp; <span class="accent">aufbewahren</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Application</td><td>Eine App = ein Namespace; K10 erkennt Namespaces automatisch</td><td class="g-ex"><code v-pre>key: k10.kasten.io/appNamespace</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">Backup / Snapshot</td><td>Lokaler Restore Point: Manifeste + CSI-Snapshots, bleibt im Cluster-Storage</td><td class="g-ex"><code v-pre>- action: backup</code></td><td class="ref" style="text-align: right">01 · 04</td></tr>
    <tr><td class="g-term">Export</td><td>Kopie eines Restore Points in ein Location Profile – erst das schützt vor Storage-/Cluster-Verlust</td><td class="g-ex"><code v-pre>- action: export</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">Import</td><td>Exportierte Restore Points in einem anderen Cluster bekannt machen</td><td class="g-ex"><code v-pre>- action: import</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">Retention</td><td>Wie viele Restore Points je Stufe bleiben (GFS); Exporte optional eigene Retention</td><td class="g-ex"><code v-pre>retention: { daily: 7, weekly: 4, monthly: 12 }</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">Immutability</td><td>S3 Object Lock + <code>protectionPeriod</code> im Profile; retain-until = Periode + bis zu 20 Tage Puffer</td><td class="g-ex"><code v-pre>protectionPeriod: 240h</code></td><td class="ref" style="text-align: right">02</td></tr>
    <tr><td class="g-term">Transform</td><td>JSON-Patch-Operation auf Objekte beim Restore: add · remove · replace · copy · move · test</td><td class="g-ex"><code v-pre>{ op: replace, path: /spec/storageClassName, value: fast }</code></td><td class="ref" style="text-align: right">08</td></tr>
  </tbody>
</table>

<!--
Begriffe, keine eigenen Kinds (Application gibt es zusätzlich als read-only Kind, siehe apps.kio).
Backup vs. Export: Ein Restore Point ohne Export liegt auf demselben Storage wie die App – Storage-Ausfall = beides weg.
Immutability: protectionPeriod 1–90 Tage; K10 setzt retain-until = protectionPeriod + Puffer (bis 20 Tage) – im Lab ~21 Tage bei 24h.
Transform-Ops nach RFC 6902; wiederverwendbar als TransformSet.
Doku: docs.kasten.io/latest/api/policies, /api/profiles, /api/transformsets.
-->
