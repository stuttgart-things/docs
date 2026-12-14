---
layout: section
num: '10'
kicker: 'Topic 10'
meta: 'Operations'
---

<h1 style="font-size: 76px; line-height: 1.05;">Operations: <span class="accent">Monitoring</span> &amp; Troubleshooting<span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Getting metrics out, alerts in OpenShift, reports as a CR, debug level and support bundle.
</p>

<!--
Kasten ships its own Prometheus (prometheus-server in kasten-io, default 8Gi / 30d retention,
Helm prometheus.server.persistentVolume.size / prometheus.server.retention). Dashboard, reports, usage page and
multi-cluster dashboard read from it – hence the docs recommendation: keep the built-in Prometheus enabled
(prometheus.server.enabled). Grafana has NOT been part of the installation since 7.5.0.
Docs: docs.kasten.io/latest/operating/monitoring, /operating/reporting, /operating/support, /operating/k10tools.
-->
