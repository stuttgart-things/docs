---
layout: default
num: '04 · Retention'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Retention</div>

# Retention counts <span class="accent">states</span>, not days<span class="dot">.</span>

```yaml
spec:
  frequency: '@hourly'
  retention:                         # local: short – snapshots on primary storage
    hourly: 24
    daily: 7
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'
      profile: { name: s3-immutable, namespace: kasten-io }
      exportData: { enabled: true }
    retention:                       # S3: long – history against attacks noticed late
      daily: 14
      weekly: 8
      monthly: 12
```

<v-clicks>
<ul class="tips">
  <li><code>hourly: 48</code> = 2 days, <code>72</code> = 3 days – restore points are counted per tier</li>
  <li>Stackable GFS: one state per tier is “promoted” (hour → day → week → month → year)</li>
  <li>Export with its own, longer retention: local cheap and short, in S3 long and immutable</li>
  <li>Manual runs (RunAction) are not covered by retention – clean up yourself</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (api/policies, usage/protect):
- retention: hourly, daily, weekly, monthly, yearly – number of restore points per tier (GFS).
  Which state per tier is kept is optionally controlled by spec.subFrequency (e.g. daily state at 22:00).
- Separate retention for exported restore points: retention: next to exportParameters on the export action
  (actions[].retention – confirmed via kubectl explain policies.config.kio.kasten.io.spec.actions against 9.0.12;
  the VBR example in the docs nests it differently inside exportParameters).
- retention is not allowed on @onDemand policies.
- Verbatim (usage/protect): "The retention schedule for a policy does not apply to snapshots and backups produced by
  manual policy runs." → remove manual restore points via RetireAction or the dashboard.
- Term: restore point = one backup state of the app; nothing is restored except via RestoreAction.
- Link to ransomware (Topic 2): long export retention + protectionPeriod, so a state before the attack survives.
-->
