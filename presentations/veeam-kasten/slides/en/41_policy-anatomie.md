---
layout: default
num: '04 · Policy anatomy'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Policy anatomy</div>

# One policy, three <span class="accent">layers</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: team-a-daily, namespace: kasten-io }
spec:
  frequency: '@daily'
  retention: { daily: 7 }
  selector:
    matchLabels: { k10.kasten.io/appNamespace: team-a-shop }
  actions:
  - action: backup
```

```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: team-a-daily, namespace: kasten-io }
spec:
  frequency: '@daily'
  backupWindow: { start: { hour: 22, minute: 0 }, end: { hour: 4, minute: 0 } }
  enableStaggering: true             # K10 spreads starts across the window
  retention: { daily: 7 }
  selector:
    matchExpressions:
    - { key: k10.kasten.io/appNamespace, operator: In,    values: ['team-a-*'] }
    - { key: k10.kasten.io/appNamespace, operator: NotIn, values: ['team-a-sandbox'] }
  actions:
  - action: backup
```

```yaml
spec:
  frequency: '@daily'
  backupWindow: { start: { hour: 22, minute: 0 }, end: { hour: 4, minute: 0 } }
  enableStaggering: true
  retention: { daily: 7 }                    # local snapshots
  selector:
    matchExpressions:
    - { key: k10.kasten.io/appNamespace, operator: In,    values: ['team-a-*'] }
    - { key: k10.kasten.io/appNamespace, operator: NotIn, values: ['team-a-sandbox'] }
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'
      profile: { name: s3-immutable, namespace: kasten-io }
      exportData: { enabled: true }
    retention: { daily: 14, weekly: 8, monthly: 3 }   # backups in S3
```
````

<v-clicks>
<ul class="tips">
  <li>Snapshot not finished within the <code>backupWindow</code> ⇒ cancelled; the export afterwards has no time limit</li>
  <li>Without a window, daily policies run at 00:00 <b>UTC</b> – all at once. Window + staggering spread the load</li>
  <li>Two retentions: <code>spec.retention</code> = snapshots in the cluster, export <code>retention</code> = backups in the profile</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12, api/policies (examples + Policy API type):
- frequency: @hourly, @daily, @weekly, @monthly, @yearly, @onDemand.
- Default times without subFrequency/backupWindow: hourly on the hour, daily at midnight UTC,
  weekly Sunday midnight UTC, monthly on the 1st, yearly on 1 January (UTC).
- backupWindow start/end (hour, minute; minute a multiple of 5), max. 24 h, end < start = next day.
  Run at window start; the snapshot action is cancelled if it does not finish inside the window; the export afterwards
  has no time limit. With @hourly + window > 1 h: every 60 min inside the window.
- enableStaggering only with backupWindow: K10 picks the start time inside the window (load spreading).
- subFrequency (minutes, hours, weekdays, days, months) for finer times; hours/minutes not together with
  backupWindow. The first value decides which snapshot "graduates" into higher retention tiers.
- retention: tiers only equal to or coarser than the frequency. Export retention optional, otherwise spec.retention
  applies; export frequency ≤ policy frequency.
- selector: special label k10.kasten.io/appNamespace; matchExpressions with In (required) and optional NotIn to
  exclude; wildcards like team-a-*; In: ["*"] = all namespaces. Value kasten-io-cluster = cluster-scoped resources.
  A label selector on one resource selects the whole app (namespace).
- paused: true pauses all scheduled runs.
- Status: `kubectl get policies.config.kio.kasten.io -n kasten-io -w` → STATUS Success/Failed.
- Policies always live in the K10 namespace (exception: app-scoped policies, slide Policy-as-Code).

Step 3 shows only spec (header as in step 2). Export details (exportData, overrides) → topic 3.
-->
