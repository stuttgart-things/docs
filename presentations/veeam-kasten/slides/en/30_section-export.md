---
layout: section
num: '03'
kicker: 'Topic 3'
meta: 'Export & Datamover'
---

<h1 style="font-size: 76px; line-height: 1.05;">Export &amp; <span class="accent">Datamover</span><span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
How a Snapshot becomes a backup: filesystem vs. block export, temporary PVCs, Ceph RBD &amp; CephFS.
</p>

<!--
Follows Topic 1 (CSI snapshots, block vs. file): the Snapshot stays in the storage – only the export
writes the data to a repository on the Location Profile (Topic 2). This section covers the mechanics in between.
-->
