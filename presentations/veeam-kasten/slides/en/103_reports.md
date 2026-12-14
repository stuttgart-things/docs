---
layout: default
num: '10 · Reports'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Reports</div>

# The daily report as a <span class="accent">CR</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: k10-system-reports-policy, namespace: kasten-io }
spec:
  comment: Daily system report
  frequency: '@daily'
  retention: { daily: 30 }          # exactly ONE field, matching the frequency
  actions:
  - action: report
    reportParameters: { statsIntervalDays: 1, statsIntervalHours: 0 }
```

```bash
kubectl get reports.reporting.kio.kasten.io -n kasten-io --sort-by=.spec.reportTimestamp

# Latest report – the numbers for the ops meeting
R=$(kubectl get reports.reporting.kio.kasten.io -n kasten-io \
      --sort-by=.spec.reportTimestamp -o name | tail -1)
kubectl get -n kasten-io "$R" -o json | jq '.results | {
  license: .licensing.status, nodes: "\(.licensing.nodeCount)/\(.licensing.nodeLimit)",
  backups: .actions.countStats.backup, nonCompliant: .compliance.someNonCompliantApps }'
```
````

<v-clicks>
<ul class="tips">
  <li>The Report API is a developer preview – the schema may change, don't hard-wire your evaluations</li>
  <li>Without Prometheus the metric sections (<code>actions</code>, <code>k10Services</code>) silently go missing</li>
  <li>Without <code>retention</code> every report stays in the cluster</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/reporting, api/reports, api/policies):
- Dashboard: Usage & Reports → Reports → Enable Reports creates a policy. ⚠️ verify: name of the policy created by
  the dashboard (k10-system-reports-policy assumed here) and whether the report policy validates without a selector –
  the docs example only shows actions/reportParameters. After apply: kubectl get policy -n kasten-io → status.validation.
- reportParameters {statsIntervalDays, statsIntervalHours}; interval = 24*days + hours, must be > 0.
- Retention: "can only have one child field … must correspond to the policy frequency"; only automatically created
  reports are deleted, manual ones remain. Default: no retention.
- kubectl get … --sort-by=.spec.reportTimestamp: docs tip (list is unsorted otherwise). Columns LICENSE / DR / TIME.
- Report fields (api/reports): results.general, .licensing {type, expiry, nodeCount, nodeLimit, status},
  .actions.countStats.{backup,export,restore,…}.{completed,failed,cancelled,skipped}, .compliance
  {applicationCount, compliantCount, nonCompliantCount, unmanagedCount, someNonCompliantApps (max 10)},
  .storage, .k10Services (diskUsage of catalog/jobs/logging!). The KDR section is called "polices" (sic) in the docs
  spec → ⚠️ verify on a real report, therefore not in the jq.
- "Developer preview … breaking changes … may happen". Prometheus off → metrics omitted from the report.
- YAML parsed with Python yaml.
-->
