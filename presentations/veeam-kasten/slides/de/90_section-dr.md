---
layout: section
num: '09'
kicker: 'Thema 9'
meta: 'DR & Multi-Cluster'
---

<h1 style="font-size: 76px; line-height: 1.05;">Disaster Recovery &amp; <span class="accent">Multi-Cluster</span><span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Kasten sichert sich selbst (KDR), Kasten wiederherstellen, Apps per Export/Import in einen anderen Cluster bringen.
</p>

<!--
Zwei Ebenen: (1) KDR = Kastens eigener Katalog (Restore Points, Policies, Profiles …) – ohne ihn sind die Backups im
Bucket für ein neues Kasten unsichtbar. (2) App-Mobilität = Export im Quellcluster, Import-Policy im Zielcluster.
Multi-Cluster Manager (multicluster/concepts): ein Primary verteilt Policies/Konfiguration an Secondaries und
aggregiert Metriken; Secondaries setzen Policies lokal um, auch wenn der Primary weg ist. Primary-Dashboard-Ingress
muss von Secondaries erreichbar sein. Kein Ersatz für KDR – jeder Cluster braucht sein eigenes KDR.
-->
