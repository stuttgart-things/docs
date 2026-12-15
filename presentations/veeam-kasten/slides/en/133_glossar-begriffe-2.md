---
layout: default
num: 'Glossary · Terms II'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · Terms II</div>

# Under the <span class="accent">hood</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Location / Infra Profile</td><td><code>type: Location</code> = target for exports (S3, NFS/SMB, Veeam) · <code>type: Infra</code> = access to vSphere, AWS …</td><td class="g-ex"><code v-pre>spec: { type: Location, locationSpec: … }</code></td><td class="ref" style="text-align: right">02</td></tr>
    <tr><td class="g-term">Kopia</td><td>Repository engine: deduplicates, compresses, encrypts; K10 runs the maintenance</td><td class="g-ex"><code v-pre>backendType: kopia</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">Datamover</td><td>Short-lived pods that write volume data into the repository via Kopia and read it back</td><td class="g-ex"><code v-pre>kubectl get pods -n kasten-io -w</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">Block-Mode-Export</td><td>Block-level export; with change tracking only changed blocks</td><td class="g-ex"><code v-pre>blockModeProfile: { name: veeam-repo, … }</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">kando</td><td>CLI in the Kanister container: push/pull data to the profile, report outputs</td><td class="g-ex"><code v-pre>kando location push --profile '…' --path backup.sql -</code></td><td class="ref" style="text-align: right">05</td></tr>
    <tr><td class="g-term">receiveString</td><td>Key from the export policy that the import side needs</td><td class="g-ex"><code v-pre>importParameters: { receiveString: … }</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">migrationToken</td><td>Reference set by K10 to the Secret <code>&lt;policy&gt;-&lt;hash&gt;-migration-token</code> – keep out of git</td><td class="g-ex"><code v-pre>migrationToken: { name: …-migration-token }</code></td><td class="ref" style="text-align: right">04 · 09</td></tr>
    <tr><td class="g-term">Primer</td><td>Pre-flight check before installing: cluster, StorageClass, CSI snapshot</td><td class="g-ex"><code v-pre>curl -s …/9.0.12/tools/k10_primer.sh | bash</code></td><td class="ref" style="text-align: right">01</td></tr>
  </tbody>
</table>

<!--
Block mode: exportParameters.blockModeProfile points to a profile of type Veeam Repository (topic 03).
Datamover: an architecture term; the API group datamover.kio.kasten.io holds FileRecoverySession and RepositoryServer.
migrationToken: observed in the lab in every export policy as exportParameters.migrationToken {name: <policy>-<hash>-migration-token,
namespace: kasten-io}; not described in the API docs. Like receiveString it is added by K10 –
leave it out of GitOps repos or mind ignoreDifferences/drift (topic 04).
kando: part of kanister-tools; `kando output <key> <value>` reports outputs to the Blueprint.
Primer in full: curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash (topic 01).
-->
