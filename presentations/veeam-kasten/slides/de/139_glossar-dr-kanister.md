---
layout: default
num: 'Glossar · DR, Reports, Kanister'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · DR, Reports, Kanister</div>

# K10 retten, berichten, <span class="accent">erweitern</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">KastenDRReview<small>dr.kio · ns kasten-io</small></td><td>Listet die KDR-Restore-Points eines Quell-Clusters aus einem Profile; nur eine Instanz</td><td class="g-ex"><code v-pre>sourceClusterInfo: { profileName: …, sourceClusterID: … }</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">KastenDRRestore<small>dr.kio · ns kasten-io</small></td><td>Stellt K10 selbst wieder her (Katalog, Policies, Profiles); ohne <code>pointInTime</code> den neuesten Stand</td><td class="g-ex"><code v-pre>skipResources: "secrets"</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">Report<small>reporting.kio · ns kasten-io</small></td><td>Momentaufnahme von Zustand und Metriken über ein Zeitfenster</td><td class="g-ex"><code v-pre>kubectl get reports.reporting.kio.kasten.io -n kasten-io</code></td><td class="ref" style="text-align: right">10</td></tr>
    <tr><td class="g-term">Blueprint<small>cr.kanister.io · ns kasten-io</small></td><td>Kanister-Rezept: Aktionen <code>backup</code> · <code>restore</code> · <code>delete</code> oder Hooks</td><td class="g-ex"><code v-pre>kanister.kasten.io/blueprint: postgres-logical-bp</code></td><td class="ref" style="text-align: right">05 · S3</td></tr>
    <tr><td class="g-term">ActionSet<small>cr.kanister.io · ns</small></td><td>Auftrag an Kanister standalone; K10 steuert Blueprints selbst – nicht anlegen</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">Profile (Kanister)<small>cr.kanister.io · ns</small></td><td>Kanister-eigenes Speicherziel; in K10 gilt das config.kio-Profile</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
KastenDRReview/-Restore: docs.kasten.io/latest/api/dr; je nur eine Instanz; nach Abschluss löschen (Thema 09).
sourceClusterInfo-Felder wie auf Folie Thema 09 (KDR-Restore). pointInTime nur bei immutable Profiles.
Report: developer preview (docs api/reports).
Blueprint: muss im Kasten-Namespace liegen; Zuweisung per Annotation (Beispiel) oder BlueprintBinding.
ActionSet und Kanister-Profile: Kanister-CRDs, die mit K10 installiert werden; im Lab 0 Instanzen. In der K10-Doku nur am Rande erwähnt
(ActionSets entstehen ggf. kurzlebig intern).
-->
