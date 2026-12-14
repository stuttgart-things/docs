---
layout: default
num: 'Glossar · config.kio'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · config.kio</div>

# Konfiguration – gehört ins <span class="accent">Git</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Policy<small>ns kasten-io</small></td><td>Was, wann, wie lange: Selector, Frequenz, Retention, Actions (backup, export, import, report)</td><td class="g-ex"><code v-pre>frequency: '@daily'<br/>actions: [{ action: backup }]</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">PolicyPreset<small>ns kasten-io</small></td><td>Vom Admin vorgegebene Frequenz, Retention, Export-Ziel – Teams referenzieren nur</td><td class="g-ex"><code v-pre>presetRef: { name: gold, namespace: kasten-io }</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">Profile<small>ns kasten-io</small></td><td>Location Profile (Exportziel) oder Infrastructure Profile (Provider-Zugang)</td><td class="g-ex"><code v-pre>kubectl get profiles.config.kio.kasten.io -n kasten-io</code></td><td class="ref" style="text-align: right">02</td></tr>
    <tr><td class="g-term">BlueprintBinding<small>ns kasten-io</small></td><td>Weist einen Blueprint automatisch allen passenden Workloads zu – statt Annotation</td><td class="g-ex"><code v-pre>blueprintRef: { name: mongo-hooks, namespace: kasten-io }</code></td><td class="ref" style="text-align: right">06</td></tr>
    <tr><td class="g-term">TransformSet<small>ns kasten-io</small></td><td>Benannte, wiederverwendbare Liste von Transforms für Restores</td><td class="g-ex"><code v-pre>transforms:<br/>- transformSetRef: { name: migrate-to-dr, … }</code></td><td class="ref" style="text-align: right">08</td></tr>
  </tbody>
</table>

<!--
Alle in kasten-io (Namespace der Installation). PolicyPreset: mit presetRef sind frequency, retention, backupWindow
und Export-profile in der Policy verboten (Thema 04). Profile: kubectl-Kurzform `profiles` ist mehrdeutig
(cr.kanister.io hat ebenfalls `profiles`) – volle Namen verwenden.
Doku: docs.kasten.io/latest/api/policies, /api/policypresets, /api/profiles, /api/blueprintbindings, /api/transformsets.
-->
