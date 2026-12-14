---
layout: default
num: '10 · Metriken'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Metriken</div>

# Metriken raus, <span class="accent">Fragen</span> rein<span class="dot">.</span>

````md magic-move
```yaml
# values-monitoring.yaml – Kasten-Prometheus pusht an Thanos/Mimir/Grafana Cloud …
clusterName: prod-ocp-01               # Pflicht bei remote_write → Label cluster_name
prometheus:
  server:
    remote_write:
    - url: https://metrics.example.com/api/v1/receive
      bearer_token_file: /etc/prometheus-secrets/token
      write_relabel_configs:           # nur, was zentral gebraucht wird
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
# Erfolgreiche Backups der letzten 24 h – Counter immer mit increase()/rate()
sum(round(increase(action_ended_total{action="backup",state="succeeded"}[24h])))

# Fehlgeschlagene Backups, die noch nicht aufgeräumt sind – pro Policy
sum by (policy) (catalog_actions_count{type="backup",status="failed",liveness="live"}) > 0

# Konfiguration kaputt: Location Profiles / Backup+Export-Policies mit Validation Failed
profiles_count{type="Location",status="Failed"} > 0
policies_count{action="backup",chained="export",status="Failed"} > 0

# Dedup-Faktor der exportierten Daten
export_storage_size_bytes{type="logical"} / ignoring(type) export_storage_size_bytes{type="physical"}
```
````

<v-clicks>
<ul class="tips">
  <li>Eingebautes Prometheus anlassen – Dashboard, Reports und Multi-Cluster lesen daraus</li>
  <li><code>clusterName</code> fehlt ⇒ Deployment mit <code>remote_write</code> schlägt fehl</li>
  <li>Grafana ist seit 7.5 nicht mehr dabei – <code>grafana.dashboards.enabled</code> liefert das Dashboard als ConfigMap</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/monitoring, operating/monitoring/exporting-metrics, install/advanced):
- remote_write: Doku-"Option 2: Bearer Token File" – Secret vorher anlegen:
  kubectl create secret generic prometheus-remote-write-token --from-literal=token=<TOKEN> -n kasten-io
  Dann helm upgrade k10 kasten/k10 -n kasten-io --reuse-values -f values-monitoring.yaml.
  clusterName "REQUIRED … deployment will fail without it"; erscheint als cluster_name, cluster_uid kommt automatisch.
  write_relabel_configs / metricDrop: [k10_debug_.*] / proxy_from_environment laut Doku unterstützt. Regex hier eigene Auswahl.
- Alternative Pull: externes Prometheus scrapt /<release>/prometheus/federate (global.prometheus.external.*) – dann
  zusätzlich NetworkPolicy, weil Kasten strikte NetworkPolicies hat.
- Queries: Beispiel 1 wörtlich aus der Doku. catalog_actions_count{type,status,liveness} aus der offiziellen
  Alert-Regel KastenBackupJobsWithFailures. profiles_count/policies_count wörtlich aus "Status Metrics".
  export_storage_size_bytes{type=logical|physical}: "deduplication ratio is calculated by logical / physical".
  Alle Queries mit promql-parser syntaktisch geprüft.
- Weitere nützliche: compliance_count (States NotCompliant/Unmanaged; ⚠️ prüfen: Label-Name "state" – nur für
  mc_compliance_count dokumentiert), metering_license_compliance_status (1 = compliant), jobs_duration,
  repository_data_procedure_total{status!="success",operation="maintenance_full"} (fehlgeschlagene Repo-Wartung),
  data_operation_* (Durchsatz pro PVC/StorageClass/Profile).
- Grafana: seit 7.5.0 entfernt (Release Notes). grafana.dashboards.enabled → Dashboards als ConfigMaps für den
  Grafana-Sidecar; grafana.link = URL für den Button im Kasten-Dashboard (grafana.external.url deprecated, vor 9.0 umstellen).
- PromQL hat in Shiki keine Grammatik → Block als txt.
-->
