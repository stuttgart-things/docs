---
layout: default
num: '04 · Retention'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Retention</div>

# Retention zählt <span class="accent">Stände</span>, nicht Tage<span class="dot">.</span>

```yaml
spec:
  frequency: '@hourly'
  retention:                         # lokal: kurz – Snapshots auf dem Primär-Storage
    hourly: 24
    daily: 7
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'
      profile: { name: s3-immutable, namespace: kasten-io }
      exportData: { enabled: true }
    retention:                       # S3: lang – Historie gegen spät bemerkte Angriffe
      daily: 14
      weekly: 8
      monthly: 12
```

<v-clicks>
<ul class="tips">
  <li><code>hourly: 48</code> = 2 Tage, <code>72</code> = 3 Tage – gezählt werden Restore Points je Stufe</li>
  <li>Stapelbar nach GFS: ein Stand wird je Stufe einmal „befördert“ (Stunde → Tag → Woche → Monat → Jahr)</li>
  <li>Export mit eigener, längerer Retention: lokal billig und kurz, im S3 lang und immutable</li>
  <li>Manuelle Läufe (RunAction) fallen nicht unter die Retention – selbst aufräumen</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (api/policies, usage/protect):
- retention: hourly, daily, weekly, monthly, yearly – Anzahl der Restore Points pro Stufe (GFS).
  Welcher Stand je Stufe behalten wird, steuert optional spec.subFrequency (z. B. täglicher Stand um 22 Uhr).
- Eigene Retention für exportierte Restore Points: retention: neben exportParameters an der export-Action
  (actions[].retention – per kubectl explain policies.config.kio.kasten.io.spec.actions gegen 9.0.12 bestätigt;
  das VBR-Beispiel der Doku schachtelt es abweichend in exportParameters).
- retention ist bei @onDemand-Policies nicht erlaubt.
- Verbatim (usage/protect): "The retention schedule for a policy does not apply to snapshots and backups produced by
  manual policy runs." → manuelle Restore Points per RetireAction bzw. im Dashboard entfernen.
- Begriff: Restore Point = ein Backup-Stand der App; eingespielt wird nur per RestoreAction.
- Bezug Ransomware (Thema 2): lange Export-Retention + protectionPeriod, damit ein Stand vor dem Angriff übrig bleibt.
-->
