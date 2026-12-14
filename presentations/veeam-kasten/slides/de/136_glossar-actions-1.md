---
layout: default
num: 'Glossar · actions.kio I'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · actions.kio I</div>

# Actions: <span class="accent">einmal</span> ausführen<span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">RunAction<small>ns der Policy</small></td><td>Führt eine Policy sofort aus („Run Once“); manuelle Läufe fallen nicht unter die Retention</td><td class="g-ex"><code v-pre>subject: { kind: Policy, name: k10-test-backup, … }</code></td><td class="ref" style="text-align: right">S1</td></tr>
    <tr><td class="g-term">BackupAction<small>ns der App</small></td><td>Einzelnes Backup einer App ohne Policy</td><td class="g-ex"><code v-pre>kubectl get backupactions.actions.kio.kasten.io -n shop</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">ExportAction<small>ns kasten-io</small></td><td>Exportiert einen vorhandenen Restore Point in ein Location Profile</td><td class="g-ex"><code v-pre>subject: { kind: RestorePoint, … }<br/>profile: { name: s3, … }</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">ImportAction<small>ns kasten-io</small></td><td>Liest Exporte per <code>receiveString</code> ein – in der Praxis über eine Import-Policy</td><td class="g-ex"><code v-pre>- action: import</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">RestoreAction<small>ns des Ziels</small></td><td>Stellt einen Restore Point wieder her – ganz, gefiltert, data-only, als Clone</td><td class="g-ex"><code v-pre>targetNamespace: shop<br/>overwriteExisting: true</code></td><td class="ref" style="text-align: right">07 · S2</td></tr>
    <tr><td class="g-term">BatchRestoreAction<small>ns kasten-io</small></td><td>Stellt mehrere Namespaces auf einmal wieder her (je eine RestoreAction)</td><td class="g-ex"><code v-pre>subjects: [{ namespace: shop }, { namespace: crm }]</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">CancelAction<small>ns der Action</small></td><td>Bricht eine laufende Action ab; wird nicht gespeichert – Status am Ziel prüfen</td><td class="g-ex"><code v-pre>subject: { kind: ExportAction, name: … }</code></td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
Alle actions.kio.kasten.io/v1alpha1, mit generateName → `kubectl create -f`. Scope laut api-resources: namespaced.
RunAction: im Namespace der Policy (kasten-io). RestoreAction: im Ziel-Namespace (Thema 07, S1–S4).
BatchRestoreAction: muss im Kasten-Namespace liegen; erzeugt RestoreActions mit Label k10.kasten.io/batchRestoreActionName.
ImportAction: im Lab nur über Import-Policies genutzt (Thema 09). Kommentar im Beispiel ist Erklärung, kein Feld.
ImportAction/ExportAction/CancelAction-Details aus docs.kasten.io/latest/api/actions (lange Seite, teilweise zusammengefasst gelesen).
⚠️ prüfen: ImportAction direkt (ohne Policy) anlegbar?
-->
