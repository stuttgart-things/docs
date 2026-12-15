---
layout: default
num: 'Wrap-up · Top tips 1/2'
meta: 'Takeaways'
---

<div class="page-label">Wrap-up · Top tips 1/2</div>

# Fifteen things to <span class="accent">take away</span><span class="dot">.</span>

<table class="mapping glossary tips-table" style="margin-top: 8px;">
  <colgroup><col style="width: 7%"><col style="width: 81%"><col style="width: 12%"></colgroup>
  <tbody>
    <tr><td class="col-topic">01</td><td>Every policy with an <b>export</b> – a snapshot alone is not a backup</td><td class="ref">T1 · T4</td></tr>
    <tr><td class="col-topic">02</td><td>Export <b>immutable</b>: Object Lock when creating the bucket, compliance mode</td><td class="ref">T2</td></tr>
    <tr><td class="col-topic">03</td><td>Run S3 separately from cluster and infrastructure, with its own administration</td><td class="ref">T2</td></tr>
    <tr><td class="col-topic">04</td><td>Check the VolumeSnapshotClass with the Kasten annotation – <code>k10tools primer</code></td><td class="ref">T1 · T10</td></tr>
    <tr><td class="col-topic">05</td><td>Databases app-consistent via Blueprint, for files the snapshot is enough</td><td class="ref">T3 · T5</td></tr>
    <tr><td class="col-topic">06</td><td>NFS without snapshots: decide deliberately – filter or live read, never silently</td><td class="ref">T1</td></tr>
    <tr><td class="col-topic">07</td><td>Tiered retention (GFS), export kept longer than local</td><td class="ref">T4</td></tr>
    <tr><td class="col-topic">08</td><td>Platform provides standard policies via label, teams only set the label</td><td class="ref">T4</td></tr>
  </tbody>
</table>

<!--
Summary at the end – each line points to the topic with the details (T = topic).
Works well as a checklist for reviewing an existing installation.
-->
