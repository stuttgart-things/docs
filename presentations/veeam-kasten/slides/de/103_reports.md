---
layout: default
num: '10 · Reports'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Reports</div>

# Der Tagesbericht als <span class="accent">CR</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: k10-system-reports-policy, namespace: kasten-io }
spec:
  comment: Täglicher System-Report
  frequency: '@daily'
  retention: { daily: 30 }          # genau EIN Feld, passend zur frequency
  actions:
  - action: report
    reportParameters: { statsIntervalDays: 1, statsIntervalHours: 0 }
```

```bash
kubectl get reports.reporting.kio.kasten.io -n kasten-io --sort-by=.spec.reportTimestamp

# Neuester Report – die Kennzahlen fürs Ops-Meeting
R=$(kubectl get reports.reporting.kio.kasten.io -n kasten-io \
      --sort-by=.spec.reportTimestamp -o name | tail -1)
kubectl get -n kasten-io "$R" -o json | jq '.results | {
  license: .licensing.status, nodes: "\(.licensing.nodeCount)/\(.licensing.nodeLimit)",
  backups: .actions.countStats.backup, nonCompliant: .compliance.someNonCompliantApps }'
```
````

<v-clicks>
<ul class="tips">
  <li>Report-API ist Developer Preview – Schema kann sich ändern, Auswertungen nicht hart verdrahten</li>
  <li>Ohne Prometheus fehlen die Metrik-Abschnitte (<code>actions</code>, <code>k10Services</code>) kommentarlos</li>
  <li>Ohne <code>retention</code> bleiben alle Reports im Cluster liegen</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/reporting, api/reports, api/policies):
- Dashboard: Usage & Reports → Reports → Enable Reports legt eine Policy an. ⚠️ prüfen: Name der vom Dashboard
  erzeugten Policy (hier k10-system-reports-policy angenommen) und ob die Report-Policy ohne selector validiert –
  das Doku-Beispiel zeigt nur actions/reportParameters. Nach Apply: kubectl get policy -n kasten-io → status.validation.
- reportParameters {statsIntervalDays, statsIntervalHours}; Intervall = 24*Days + Hours, muss > 0 sein.
- Retention: "can only have one child field … must correspond to the policy frequency"; es werden nur automatisch
  erzeugte Reports gelöscht, manuelle bleiben. Default: keine Retention.
- kubectl get … --sort-by=.spec.reportTimestamp: Doku-Tipp (Liste sonst unsortiert). Spalten LICENSE / DR / TIME.
- Report-Felder (api/reports): results.general, .licensing {type, expiry, nodeCount, nodeLimit, status},
  .actions.countStats.{backup,export,restore,…}.{completed,failed,cancelled,skipped}, .compliance
  {applicationCount, compliantCount, nonCompliantCount, unmanagedCount, someNonCompliantApps (max. 10)},
  .storage, .k10Services (diskUsage von catalog/jobs/logging!). Der KDR-Abschnitt heißt in der Doku-Spec "polices"
  (sic) → ⚠️ prüfen am echten Report, darum nicht im jq.
- "Developer preview … breaking changes … may happen". Prometheus aus → Metriken im Report weggelassen.
- YAML mit Python yaml geparst.
-->
