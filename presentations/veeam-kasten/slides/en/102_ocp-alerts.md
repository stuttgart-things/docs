---
layout: default
num: '10 · Alerts in OpenShift'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Alerts in OpenShift</div>

# Kasten alerts in <span class="accent">cluster monitoring</span> <Ocp label="UWM" />

````md magic-move
```bash
# User Workload Monitoring enabled? (enableUserWorkload: true)
oc get configmap cluster-monitoring-config -n openshift-monitoring -o jsonpath='{.data.config\.yaml}'

# Official files: ServiceMonitor (federation) + PrometheusRules
BASE=https://docs.kasten.io/downloads/9.0.12/prometheus/alerts/acm
for f in servicemonitor alerts-k10 alerts-infra; do curl -sO $BASE/kasten-k10-acm-$f.yaml; done

# Set the cluster name, then apply everything to kasten-io
sed -i 's/<ACM_managed_cluster_name>/prod-ocp-01/' kasten-k10-acm-servicemonitor.yaml
oc apply -n kasten-io -f kasten-k10-acm-servicemonitor.yaml \
  -f kasten-k10-acm-alerts-k10.yaml -f kasten-k10-acm-alerts-infra.yaml
```

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: kasten-k10-alerts-k10
  namespace: kasten-io
  labels: { openshift.io/prometheus-rule-evaluation-scope: leaf-prometheus }
spec:
  groups:
  - name: kasten.backup
    rules:
    - alert: KastenBackupJobsWithFailures
      expr: |
        sum by (cluster_name, namespace, policy) (
          catalog_actions_count{type="backup", status="failed", liveness="live"}
        ) > 0
      for: 5m
      labels: { severity: warning, app: kasten }
```
````

<v-clicks>
<ul class="tips">
  <li><code>leaf-prometheus</code>: only UWM Prometheus sees the federated Kasten metrics – keep the label</li>
  <li>The UWM Alertmanager must be enabled separately, otherwise the rules fire into the void</li>
  <li>Console → Alerting: untick the “Platform” filter, otherwise Kasten alerts are invisible</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/monitoring/acm-alerts) and the original files under
docs.kasten.io/downloads/9.0.12/prometheus/alerts/acm/ (downloaded and read):
- ServiceMonitor kasten-k10-federation: selector app=prometheus,release=k10, port http, path /k10/prometheus/federate,
  match[] on a metric list (low cardinality), interval 60s, honorLabels, metricRelabelings sets cluster_name.
  The placeholder in the file is "<ACM_managed_cluster_name>" (the docs prose says REPLACE_WITH_ACM_CLUSTER_NAME) –
  before applying, check that no old cluster name is still in there. Path /k10/ assumes release name k10.
- alerts-k10 (leaf-prometheus → UWM Prometheus): KastenBackupJobFailed (increase action_ended_total failed|cancelled 5m),
  KastenBackupJobsWithFailures (persists until the action is retired), KastenBackupJobSkipped, KastenBackupDurationHigh
  (>130 % of the 1h baseline, factor 1.3 adjustable), KastenRetireJobFailed. The slide shows an excerpt from kasten-k10-acm-alerts-k10.yaml, shortened (annotations,
  interval, comments, labels app/release left out; label maps in flow style).
- alerts-infra (no scope label → Thanos Ruler, kubelet_volume_stats_*): KastenPVNearFullWarning >50 %, Critical >85 %
  for catalog-pv-claim / jobs-pv-claim.
- UWM Alertmanager: uwm-alertmanager-config.yaml (alertmanager.enabled: true + additionalAlertmanagerConfigs to the ACM hub).
  Without ACM: only alertmanager.enabled: true in user-workload-monitoring-config – our own derivation, the docs describe
  the ACM path. ⚠️ verify at the customer whether ACM/MCO is in use.
- With ACM additionally: metrics via remote_write to Observatorium + allowlist ConfigMap on the hub (acm-configure),
  dashboard ConfigMap on the hub (acm-dashboard). OCP prerequisite: scc.create: true.
- Docs troubleshooting: "KastenBackupJobsWithFailures never clears – expected, until the action is retired".
- Rule expressions checked with promql-parser, YAML parsed with Python yaml.
-->
