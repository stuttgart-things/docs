---
layout: default
num: '10 · Alerts in OpenShift'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Alerts in OpenShift</div>

# Kasten-Alarme im <span class="accent">Cluster-Monitoring</span> <Ocp label="UWM" />

````md magic-move
```bash
# User Workload Monitoring aktiv? (enableUserWorkload: true)
oc get configmap cluster-monitoring-config -n openshift-monitoring -o jsonpath='{.data.config\.yaml}'

# Offizielle Dateien: ServiceMonitor (Federation) + PrometheusRules
BASE=https://docs.kasten.io/downloads/9.0.12/prometheus/alerts/acm
for f in servicemonitor alerts-k10 alerts-infra; do curl -sO $BASE/kasten-k10-acm-$f.yaml; done

# Clusternamen eintragen, dann alles nach kasten-io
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
  <li><code>leaf-prometheus</code>: nur UWM-Prometheus sieht die föderierten Kasten-Metriken – Label nicht entfernen</li>
  <li>UWM-Alertmanager muss extra aktiviert werden, sonst feuern die Regeln ins Leere</li>
  <li>Console → Alerting: Filter „Platform“ abwählen, sonst sind Kasten-Alerts unsichtbar</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/monitoring/acm-alerts) und die Original-Dateien unter
docs.kasten.io/downloads/9.0.12/prometheus/alerts/acm/ (heruntergeladen und gelesen):
- ServiceMonitor kasten-k10-federation: selector app=prometheus,release=k10, port http, path /k10/prometheus/federate,
  match[] auf eine Metrik-Liste (niedrige Kardinalität), interval 60s, honorLabels, metricRelabelings setzt cluster_name.
  Platzhalter im File ist "<ACM_managed_cluster_name>" (die Doku-Prosa nennt REPLACE_WITH_ACM_CLUSTER_NAME) –
  vor dem Apply prüfen, ob noch ein alter Clustername drinsteht. Pfad /k10/ setzt Release-Name k10 voraus.
- alerts-k10 (leaf-prometheus → UWM-Prometheus): KastenBackupJobFailed (increase action_ended_total failed|cancelled 5m),
  KastenBackupJobsWithFailures (persistiert bis die Action retired ist), KastenBackupJobSkipped, KastenBackupDurationHigh
  (>130 % der 1h-Baseline, Faktor 1.3 anpassbar), KastenRetireJobFailed. Folie zeigt einen Auszug aus kasten-k10-acm-alerts-k10.yaml, gekürzt (annotations,
  interval, Kommentare, Labels app/release weggelassen; Labels-Maps in Flow-Schreibweise).
- alerts-infra (ohne Scope-Label → Thanos Ruler, kubelet_volume_stats_*): KastenPVNearFullWarning >50 %, Critical >85 %
  für catalog-pv-claim / jobs-pv-claim.
- UWM-Alertmanager: uwm-alertmanager-config.yaml (alertmanager.enabled: true + additionalAlertmanagerConfigs zum ACM-Hub).
  Ohne ACM: nur alertmanager.enabled: true in user-workload-monitoring-config – eigene Ableitung, die Doku beschreibt
  den ACM-Weg. ⚠️ prüfen beim Kunden, ob ACM/MCO im Einsatz ist.
- Mit ACM zusätzlich: Metriken per remote_write an Observatorium + Allowlist-ConfigMap auf dem Hub (acm-configure),
  Dashboard-ConfigMap auf dem Hub (acm-dashboard). Voraussetzung OCP: scc.create: true.
- Doku-Troubleshooting: "KastenBackupJobsWithFailures never clears – expected, bis die Action retired ist".
- Rule-Ausdrücke mit promql-parser geprüft, YAML mit Python yaml geparst.
-->
