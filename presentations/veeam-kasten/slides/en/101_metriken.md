---
layout: default
num: '10 · Metrics'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Metrics</div>

# Metrics out, <span class="accent">answers</span> in<span class="dot">.</span>

````md magic-move
```yaml
# values-monitoring.yaml – Kasten's Prometheus pushes to Thanos/Mimir/Grafana Cloud …
clusterName: prod-ocp-01               # required with remote_write → label cluster_name
prometheus:
  server:
    remote_write:
    - url: https://metrics.example.com/api/v1/receive
      bearer_token_file: /etc/prometheus-secrets/token
      write_relabel_configs:           # only what is needed centrally
      - source_labels: [__name__]
        regex: '(action_.+|catalog_actions_count|policies_count|profiles_count|compliance_count)'
        action: keep
    extraSecretMounts:
    - name: remote-write-token
      mountPath: /etc/prometheus-secrets
      secretName: prometheus-remote-write-token
      readOnly: true
```

```txt
# Successful backups in the last 24 h – counters always need increase()/rate()
sum(round(increase(action_ended_total{action="backup",state="succeeded"}[24h])))

# Failed backups that have not been cleaned up yet – per policy
sum by (policy) (catalog_actions_count{type="backup",status="failed",liveness="live"}) > 0

# Broken config: location profiles / backup+export policies with validation Failed
profiles_count{type="Location",status="Failed"} > 0
policies_count{action="backup",chained="export",status="Failed"} > 0

# Dedup ratio of exported data
export_storage_size_bytes{type="logical"} / ignoring(type) export_storage_size_bytes{type="physical"}
```
````

<v-clicks>
<ul class="tips">
  <li>Keep the built-in Prometheus – dashboard, reports and multi-cluster read from it</li>
  <li><code>clusterName</code> missing ⇒ deployment with <code>remote_write</code> fails</li>
  <li>Grafana is no longer included since 7.5 – <code>grafana.dashboards.enabled</code> ships the dashboard as a ConfigMap</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/monitoring, operating/monitoring/exporting-metrics, install/advanced):
- remote_write: docs "Option 2: Bearer Token File" – create the secret first:
  kubectl create secret generic prometheus-remote-write-token --from-literal=token=<TOKEN> -n kasten-io
  Then helm upgrade k10 kasten/k10 -n kasten-io --reuse-values -f values-monitoring.yaml.
  clusterName "REQUIRED … deployment will fail without it"; shows up as cluster_name, cluster_uid is added automatically.
  write_relabel_configs / metricDrop: [k10_debug_.*] / proxy_from_environment supported per docs. Regex here is our own pick.
- Pull alternative: external Prometheus scrapes /<release>/prometheus/federate (global.prometheus.external.*) – then
  an additional NetworkPolicy is needed, because Kasten has strict NetworkPolicies.
- Queries: example 1 verbatim from the docs. catalog_actions_count{type,status,liveness} from the official
  alert rule KastenBackupJobsWithFailures. profiles_count/policies_count verbatim from "Status Metrics".
  export_storage_size_bytes{type=logical|physical}: "deduplication ratio is calculated by logical / physical".
  All queries syntax-checked with promql-parser.
- More useful ones: compliance_count (states NotCompliant/Unmanaged; ⚠️ verify: label name "state" – only documented
  for mc_compliance_count), metering_license_compliance_status (1 = compliant), jobs_duration,
  repository_data_procedure_total{status!="success",operation="maintenance_full"} (failed repo maintenance),
  data_operation_* (throughput per PVC/StorageClass/profile).
- Grafana: removed in 7.5.0 (release notes). grafana.dashboards.enabled → dashboards as ConfigMaps for the
  Grafana sidecar; grafana.link = URL for the button in the Kasten dashboard (grafana.external.url deprecated, switch before 9.0).
- PromQL has no Shiki grammar → block as txt.
-->
