---
layout: section
num: '09'
kicker: 'Topic 9'
meta: 'DR & Multi-Cluster'
---

<h1 style="font-size: 76px; line-height: 1.05;">Disaster Recovery &amp; <span class="accent">Multi-Cluster</span><span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Kasten protects itself (KDR), recovering Kasten, moving apps to another cluster via export/import.
</p>

<!--
Two levels: (1) KDR = Kasten's own catalog (restore points, policies, profiles …) – without it, the backups in the
bucket are invisible to a new Kasten. (2) App mobility = export in the source cluster, import policy in the target.
Multi-Cluster Manager (multicluster/concepts): a primary distributes policies/config to secondaries and
aggregates metrics; secondaries enforce policies locally even if the primary is gone. The primary dashboard ingress
must be reachable from the secondaries. Not a replacement for KDR – every cluster needs its own KDR.
-->
