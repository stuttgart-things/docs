---
layout: default
num: 'Wrap-up · Top tips 2/2'
meta: 'Takeaways'
---

<div class="page-label">Wrap-up · Top tips 2/2</div>

# And <span class="accent">operations</span><span class="dot">.</span>

<table class="mapping glossary tips-table" style="margin-top: 8px;">
  <colgroup><col style="width: 7%"><col style="width: 81%"><col style="width: 12%"></colgroup>
  <tbody>
    <tr><td class="col-topic">09</td><td>Ad-hoc backups via on-demand policy + RunAction, not via a UI click</td><td class="ref">T4</td></tr>
    <tr><td class="col-topic">10</td><td>GitOps: manifests from Git, data from Kasten – never restore both at once</td><td class="ref">T9</td></tr>
    <tr><td class="col-topic">11</td><td>Prepare <code>receiveString</code>, passkey and import path, and document them outside the cluster</td><td class="ref">T9</td></tr>
    <tr><td class="col-topic">12</td><td>Automated restore tests with data verification</td><td class="ref">T10</td></tr>
    <tr><td class="col-topic">13</td><td>Alert on failed backups <b>and</b> exports, plus “no export since X”</td><td class="ref">T10</td></tr>
    <tr><td class="col-topic">14</td><td>Regular DR drills with a written record – for audits</td><td class="ref">T10</td></tr>
    <tr><td class="col-topic">15</td><td>Check the Veeam Repository if vSphere and Veeam B&amp;R are already in place</td><td class="ref">T2</td></tr>
  </tbody>
</table>

<!--
Afterwards: go through the open points (OFFENE-PUNKTE.md, section A) together – especially the environment questions:
Is anything exported? Which storage/CSI, which snapshot classes? NFS? Which S3, with Object Lock? vSphere/VBR?
Flux or Argo? Monitoring and at least one tested restore?
-->
