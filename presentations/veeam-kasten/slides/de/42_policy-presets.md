---
layout: default
num: '04 · PolicyPresets'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · PolicyPresets</div>

# SLA vom Team <span class="accent">trennen</span><span class="dot">.</span>

````md magic-move
```yaml
# Plattform-Team: SLA "gold" – Zeitplan, Retention, Exportziel
apiVersion: config.kio.kasten.io/v1alpha1
kind: PolicyPreset
metadata: { name: gold, namespace: kasten-io }
spec:
  comment: Stündlich, 7 Tage lokal, täglicher Export nach S3 (immutable)
  backup:
    frequency: '@hourly'
    retention: { hourly: 24, daily: 7 }
  export:
    frequency: '@daily'
    exportData: { enabled: true }
    profile: { name: s3-immutable, namespace: kasten-io }
```

```yaml
# App-Team: nur "was" – das "wie" kommt aus dem Preset
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: team-a-gold, namespace: kasten-io }
spec:
  presetRef: { name: gold, namespace: kasten-io }
  selector:
    matchExpressions:
    - { key: k10.kasten.io/appNamespace, operator: In, values: ['team-a-*'] }
  actions:
  - action: backup                   # export ergänzt K10 aus dem Preset
```
````

<v-clicks>
<ul class="tips">
  <li>Mit <code>presetRef</code> sind <code>frequency</code>, <code>retention</code>, <code>backupWindow</code>, Export-<code>profile</code> in der Policy verboten</li>
  <li>Preset ändern ⇒ alle abhängigen Policies werden neu validiert – Preset ungültig/gelöscht ⇒ Runs werden übersprungen</li>
  <li>Presets per RBAC beim Plattform-Team, Policies beim App-Team – SLA-Änderung an einer Stelle</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/policypresets, api/policies):
- PolicyPreset (config.kio.kasten.io/v1alpha1) im K10-Namespace, Name nicht änderbar; spec.backup.frequency
  (ohne @onDemand), subFrequency, backupWindow, enableStaggering, retention; spec.export.frequency, profile,
  exportData, retention, …
- Policy mit spec.presetRef {name, namespace}; Beispiel der Doku enthält nur actions: [backup] + selector.
- "If policy uses a preset that enables export, export action will be added to the policy automatically."
  Wird der Export im Preset deaktiviert, entfernt K10 die Export-Action wieder (außer sie hat eigene Settings).
- Mit Preset nicht erlaubt: frequency, subFrequency, backupWindow, enableStaggering, retention, Kanister-profile der
  Backup-Action, Export-frequency/profile/retention/blockModeProfile/volumeSnapshots.
- Warnungen der Doku: Jede Statusänderung eines Presets revalidiert alle Policies, die es nutzen. Wird das Preset
  ungültig, werden die Policies ungültig und ihre Runs übersprungen. Gelöschtes Preset ⇒ Policies ungültig.
  Typwechsel (backup-only ↔ backup+export) revalidiert ebenfalls.
- Empfehlung der Doku: beim Ändern den status-Teil nicht mitschicken.
- Status: `kubectl get policypresets.config.kio.kasten.io -n kasten-io -w`.

Praxis: Zwei bis drei Presets (z. B. bronze/silver/gold) decken die meisten Apps ab; Monitoring auf ungültige
Policies (Thema 10), weil ein kaputtes Preset viele Policies auf einmal stilllegt.
-->
