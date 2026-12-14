---
layout: section
num: '10'
kicker: 'Thema 10'
meta: 'Betrieb'
---

<h1 style="font-size: 76px; line-height: 1.05;">Betrieb: <span class="accent">Monitoring</span> &amp; Troubleshooting<span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Metriken nach außen bringen, Alarme in OpenShift, Reports als CR, Debug-Level und Support-Bundle.
</p>

<!--
Kasten bringt ein eigenes Prometheus mit (prometheus-server in kasten-io, Default 8Gi / 30d Retention,
Helm prometheus.server.persistentVolume.size / prometheus.server.retention). Dashboard, Reports, Usage-Seite und
Multi-Cluster-Dashboard lesen daraus – deshalb Doku-Empfehlung: eingebautes Prometheus aktiv lassen
(prometheus.server.enabled). Grafana ist seit 7.5.0 NICHT mehr Teil der Installation.
Doku: docs.kasten.io/latest/operating/monitoring, /operating/reporting, /operating/support, /operating/k10tools.
-->
