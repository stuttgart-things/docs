---
layout: default
num: '04 · PolicyPresets'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · PolicyPresets</div>

# Separate the SLA from the <span class="accent">team</span><span class="dot">.</span>

````md magic-move
```yaml
# Platform team: SLA "gold" – schedule, retention, export target
apiVersion: config.kio.kasten.io/v1alpha1
kind: PolicyPreset
metadata: { name: gold, namespace: kasten-io }
spec:
  comment: Hourly, 7 days local, daily export to S3 (immutable)
  backup:
    frequency: '@hourly'
    retention: { hourly: 24, daily: 7 }
  export:
    frequency: '@daily'
    exportData: { enabled: true }
    profile: { name: s3-immutable, namespace: kasten-io }
```

```yaml
# App team: only "what" – the "how" comes from the preset
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: team-a-gold, namespace: kasten-io }
spec:
  presetRef: { name: gold, namespace: kasten-io }
  selector:
    matchExpressions:
    - { key: k10.kasten.io/appNamespace, operator: In, values: ['team-a-*'] }
  actions:
  - action: backup                   # K10 adds export from the preset
```
````

<v-clicks>
<ul class="tips">
  <li>With <code>presetRef</code>, <code>frequency</code>, <code>retention</code>, <code>backupWindow</code> and export <code>profile</code> are forbidden in the policy</li>
  <li>Change the preset ⇒ all dependent policies are revalidated – preset invalid/deleted ⇒ runs are skipped</li>
  <li>Presets owned by the platform team via RBAC, policies by the app team – SLA changes in one place</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/policypresets, api/policies):
- PolicyPreset (config.kio.kasten.io/v1alpha1) in the K10 namespace, name immutable; spec.backup.frequency
  (no @onDemand), subFrequency, backupWindow, enableStaggering, retention; spec.export.frequency, profile,
  exportData, retention, …
- Policy with spec.presetRef {name, namespace}; the docs example contains only actions: [backup] + selector.
- "If policy uses a preset that enables export, export action will be added to the policy automatically."
  If export is disabled in the preset, K10 removes the export action again (unless it has its own settings).
- Not allowed with a preset: frequency, subFrequency, backupWindow, enableStaggering, retention, Kanister profile of
  the backup action, export frequency/profile/retention/blockModeProfile/volumeSnapshots.
- Docs warnings: every status change of a preset revalidates all policies using it. If the preset becomes
  invalid, the policies become invalid and their runs are skipped. Deleted preset ⇒ policies invalid.
  Type change (backup-only ↔ backup+export) also revalidates.
- Docs recommendation: do not send the status part when modifying.
- Status: `kubectl get policypresets.config.kio.kasten.io -n kasten-io -w`.

Practice: two or three presets (e.g. bronze/silver/gold) cover most apps; monitor for invalid
policies (topic 10), because a broken preset disables many policies at once.
-->
