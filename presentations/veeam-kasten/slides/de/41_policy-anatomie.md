---
layout: default
num: '04 · Policy-Anatomie'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Policy-Anatomie</div>

# Eine Policy, drei <span class="accent">Schichten</span><span class="dot">.</span>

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
  enableStaggering: true             # K10 verteilt Starts im Fenster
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
  retention: { daily: 7 }                    # lokale Snapshots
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
    retention: { daily: 14, weekly: 8, monthly: 3 }   # Backups im S3
```
````

<v-clicks>
<ul class="tips">
  <li>Snapshot nicht innerhalb des <code>backupWindow</code> fertig ⇒ wird abgebrochen; Export danach ohne Zeitlimit</li>
  <li>Ohne Fenster laufen Daily-Policies um 00:00 <b>UTC</b> – alle gleichzeitig. Fenster + Staggering entzerrt</li>
  <li>Zwei Retentions: <code>spec.retention</code> = Snapshots im Cluster, Export-<code>retention</code> = Backups im Profile</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12, api/policies (Beispiele + Policy API Type):
- frequency: @hourly, @daily, @weekly, @monthly, @yearly, @onDemand.
- Default-Zeitpunkte ohne subFrequency/backupWindow: hourly zur vollen Stunde, daily Mitternacht UTC,
  weekly Sonntag Mitternacht UTC, monthly am 1., yearly am 1. Januar (UTC).
- backupWindow start/end (hour, minute; Minute Vielfaches von 5), max. 24 h, end < start = nächster Tag.
  Run zum Fensterstart; Snapshot-Action wird abgebrochen, wenn sie nicht im Fenster fertig wird; Export danach
  ohne Zeitlimit. Bei @hourly + Fenster > 1 h: alle 60 min im Fenster.
- enableStaggering nur mit backupWindow: K10 wählt den Startzeitpunkt im Fenster (Lastverteilung).
- subFrequency (minutes, hours, weekdays, days, months) für feinere Zeitpunkte; Stunden/Minuten nicht zusammen mit
  backupWindow. Erster Wert bestimmt, welcher Snapshot in höhere Retention-Stufen "graduiert".
- retention: Stufen nur gleich oder gröber als die frequency. Export-retention optional, sonst gilt spec.retention;
  Export-frequency ≤ Policy-frequency.
- selector: Spezial-Label k10.kasten.io/appNamespace; matchExpressions mit In (Pflicht) und optional NotIn zum
  Ausschließen; Wildcards wie team-a-*; In: ["*"] = alle Namespaces. Wert kasten-io-cluster = clusterweite Ressourcen.
  Label-Selector auf eine Ressource wählt die ganze App (Namespace) aus.
- paused: true pausiert alle geplanten Runs.
- Status: `kubectl get policies.config.kio.kasten.io -n kasten-io -w` → STATUS Success/Failed.
- Policies liegen immer im K10-Namespace (Ausnahme: app-scoped Policies, Folie Policy-as-Code).

Schritt 3 zeigt nur spec (Kopf wie Schritt 2). Export-Details (exportData, overrides) → Thema 3.
-->
