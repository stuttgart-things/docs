---
layout: default
num: 'Glossar · Begriffe II'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · Begriffe II</div>

# Unter der <span class="accent">Haube</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 42%">Bedeutung</th><th style="width: 28%">Beispiel</th><th style="width: 6%; text-align: right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Location / Infra Profile</td><td><code>type: Location</code> = Ziel für Exporte (S3, NFS/SMB, Veeam) · <code>type: Infra</code> = Zugang zu vSphere, AWS …</td><td class="g-ex"><code v-pre>spec: { type: Location, locationSpec: … }</code></td><td class="ref" style="text-align: right">02</td></tr>
    <tr><td class="g-term">Kopia</td><td>Engine des Repositorys: dedupliziert, komprimiert, verschlüsselt; K10 macht die Wartung</td><td class="g-ex"><code v-pre>backendType: kopia</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">Datamover</td><td>Kurzlebige Pods, die Volume-Daten per Kopia ins Repository schreiben und zurückholen</td><td class="g-ex"><code v-pre>kubectl get pods -n kasten-io -w</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">Block-Mode-Export</td><td>Export auf Blockebene, mit Change Tracking nur geänderte Blöcke</td><td class="g-ex"><code v-pre>blockModeProfile: { name: veeam-repo, … }</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">kando</td><td>CLI im Kanister-Container: Daten ins Profile schieben/holen, Outputs melden</td><td class="g-ex"><code v-pre>kando location push --profile '…' --path backup.sql -</code></td><td class="ref" style="text-align: right">05</td></tr>
    <tr><td class="g-term">receiveString</td><td>Schlüssel aus der Export-Policy, den die Import-Seite braucht</td><td class="g-ex"><code v-pre>importParameters: { receiveString: … }</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">migrationToken</td><td>Von K10 gesetzter Verweis auf das Secret <code>&lt;policy&gt;-&lt;hash&gt;-migration-token</code> – nicht ins Git</td><td class="g-ex"><code v-pre>migrationToken: { name: …-migration-token }</code></td><td class="ref" style="text-align: right">04 · 09</td></tr>
    <tr><td class="g-term">Primer</td><td>Pre-Flight-Check vor der Installation: Cluster, StorageClass, CSI-Snapshot</td><td class="g-ex"><code v-pre>curl -s …/9.0.12/tools/k10_primer.sh | bash</code></td><td class="ref" style="text-align: right">01</td></tr>
  </tbody>
</table>

<!--
Block-Mode: exportParameters.blockModeProfile zeigt auf ein Profile vom Typ Veeam Repository (Thema 03).
Datamover: Begriff aus der Architektur; die API-Gruppe datamover.kio.kasten.io enthält FileRecoverySession und RepositoryServer.
migrationToken: im Lab in jeder Export-Policy als exportParameters.migrationToken {name: <policy>-<hash>-migration-token,
namespace: kasten-io} beobachtet; in der API-Doku nicht beschrieben. Wie receiveString von K10 eingetragen –
in GitOps-Repos weglassen bzw. ignoreDifferences/Drift beachten (Thema 04).
kando: Teil der kanister-tools; `kando output <key> <value>` meldet Outputs an den Blueprint.
Primer vollständig: curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash (Thema 01).
-->
