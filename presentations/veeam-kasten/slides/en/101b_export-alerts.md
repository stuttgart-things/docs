---
layout: default
num: '10 · Export alerts'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Export alerts</div>

# Otherwise nobody notices the missing <span class="accent">export</span><span class="dot">.</span>

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata: { name: kasten-export, namespace: kasten-io }
spec:
  groups:
  - name: kasten.export
    rules:
    - alert: KastenExportFailed                    # an export went wrong
      expr: sum by (policy) (increase(action_ended_total{action="export",state="failed"}[1h])) > 0
      labels: { severity: critical }
    - alert: KastenNoSuccessfulExport              # exports stopped running altogether
      expr: sum(increase(action_ended_total{action="export",state="succeeded"}[26h])) == 0
      labels: { severity: critical }
    - alert: KastenPolicyWithoutValidExport        # policy/profile misconfigured
      expr: policies_count{action="backup",chained="export",status="Failed"} > 0
            or profiles_count{type="Location",status="Failed"} > 0
      labels: { severity: warning }
```

<v-clicks>
<ul class="tips">
  <li>Measure success on the <b>ExportAction</b>, not on the RestorePoint – local snapshots create RestorePoints too</li>
  <li>“No success since X” matters more than “error”: a deleted or paused policy raises no error</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (operating/monitoring): action_ended_total with labels action and state (values succeeded / failed, not success);
always use counters with increase()/rate(). policies_count{action,chained,status}, profiles_count{type,status}.
Ready-made rules: Kasten ships PrometheusRules as a download (OpenShift/ACM variant, previous slide) and a Grafana dashboard
via grafana.dashboards.enabled (ConfigMap) – Topic 10, metrics.
- Threshold 26h for a daily export: one day + buffer for backup window/staggering. Adjust to the export frequency.
- Manual check: kubectl get exportactions.actions.kio.kasten.io -A --sort-by=.metadata.creationTimestamp
  -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name,STATE:.status.state
- Minimum alerting: failed backups, failed exports, no export since X, profiles/policies Failed,
  Kasten pods not Ready, catalog PVC full.
- With Kasten's own Prometheus: no Alertmanager included → evaluate the rules in cluster monitoring (OpenShift UWM) or
  centrally via remote_write.
-->
