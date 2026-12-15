---
layout: default
num: '10 · Alarm auf Exporte'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Alarm auf Exporte</div>

# Sonst merkt keiner, dass der <span class="accent">Export</span> fehlt<span class="dot">.</span>

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata: { name: kasten-export, namespace: kasten-io }
spec:
  groups:
  - name: kasten.export
    rules:
    - alert: KastenExportFailed                    # Export ist schiefgegangen
      expr: sum by (policy) (increase(action_ended_total{action="export",state="failed"}[1h])) > 0
      labels: { severity: critical }
    - alert: KastenNoSuccessfulExport              # Export läuft gar nicht mehr
      expr: sum(increase(action_ended_total{action="export",state="succeeded"}[26h])) == 0
      labels: { severity: critical }
    - alert: KastenPolicyWithoutValidExport        # Policy/Profile kaputt konfiguriert
      expr: policies_count{action="backup",chained="export",status="Failed"} > 0
            or profiles_count{type="Location",status="Failed"} > 0
      labels: { severity: warning }
```

<v-clicks>
<ul class="tips">
  <li>Erfolg an der <b>ExportAction</b> messen, nicht am RestorePoint – lokale Snapshots erzeugen auch RestorePoints</li>
  <li>„Kein Erfolg seit X“ ist wichtiger als „Fehler“: eine gelöschte oder pausierte Policy wirft keinen Fehler</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (operating/monitoring): action_ended_total mit Labels action und state (Werte succeeded / failed, nicht success);
Counter immer mit increase()/rate(). policies_count{action,chained,status}, profiles_count{type,status}.
Fertige Regeln: Kasten liefert PrometheusRules als Download (OpenShift/ACM-Variante, Folie davor) und ein Grafana-Dashboard
über grafana.dashboards.enabled (ConfigMap) – Thema 10, Metriken.
- Schwelle 26h bei täglichem Export: ein Tag + Puffer für Backup-Window/Staggering. Anpassen an die Export-Frequenz.
- Prüfen von Hand: kubectl get exportactions.actions.kio.kasten.io -A --sort-by=.metadata.creationTimestamp
  -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name,STATE:.status.state
- Mindest-Alerting: fehlgeschlagene Backups, fehlgeschlagene Exporte, kein Export seit X, Profile/Policies Failed,
  Kasten-Pods nicht Ready, Katalog-PVC voll.
- Bei Kasten-eigenem Prometheus: Alertmanager ist nicht dabei → Regeln im Cluster-Monitoring (OpenShift UWM) oder
  zentral per remote_write auswerten.
-->
