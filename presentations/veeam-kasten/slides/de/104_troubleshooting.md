---
layout: default
num: '10 · Troubleshooting'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Troubleshooting</div>

# Erst der Fehler, dann <span class="accent">debug</span><span class="dot">.</span>

````md magic-move
```bash
# Welche Backups sind gescheitert – und warum?
COLS='NS:.metadata.namespace,NAME:.metadata.name,POLICY:.metadata.labels.k10\.kasten\.io/policyName,STATE:.status.state'
kubectl get backupactions.actions.kio.kasten.io -A -o "custom-columns=$COLS" | grep -E 'NS|Failed'
kubectl get backupactions.actions.kio.kasten.io -n shop <NAME> -o jsonpath='{.status.error.message}{"\n"}'

# Katalog voll? Dann scheitert alles
k10tools debug catalog size
```

```bash
# Einen Service auf debug – ohne Neustart (features.restartlessLogLevelChange=true)
helm upgrade k10 kasten/k10 -n kasten-io --reuse-values --set logLevelOverrides.executor=debug

# Fehler reproduzieren, dann Support-Bundle ziehen – inkl. 4 h Metriken
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_debug.sh | bash -s -- --prom-duration 4h

# Zurück auf info: leerer String, nicht null
helm upgrade k10 kasten/k10 -n kasten-io --reuse-values --set-string logLevelOverrides.executor=
```
````

<v-clicks>
<ul class="tips">
  <li>Override mit <code>null</code> entfernen klappt nicht – Helm holt den alten Wert per <code>--reuse-values</code> zurück</li>
  <li>Globales <code>logLevel=debug</code> startet alle Pods neu – der ConfigMap-Patch überlebt kein <code>helm upgrade</code></li>
  <li>Bundle enthält Logs aller Services – vor dem Upload an den Support auf Secrets/Hostnamen prüfen</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/support, operating/k10tools, api/actions, install/advanced):
- BackupAction: Label k10.kasten.io/policyName nur bei Policy-initiierten Actions; status.state Pending|Running|
  AttemptFailed|Failed|Complete|Skipped|Deleting; status.error.message "only included if the action does not succeed";
  dazu status.exceptions. Details per Phase: actionDetails (siehe Thema 7, jq auf .status).
  custom-columns quoten (Shell-Glob/Escape \. im Label-Key).
- k10tools debug catalog size: Katalog-Größe + Disk Usage des Catalog-Volumes. Weitere: debug backupactions,
  debug applications -n <ns>, debug node, debug auth; repository inventory/cleanup (über k10_repo_checker.sh,
  -d = dry-run, DR-Repos nie betroffen). k10tools-Binary von GitHub (kastenhq/external-tools) bzw. als Pod.
- Log-Level: nur info|debug. features.restartlessLogLevelChange=true (Default bei Neuinstallation; bei Upgrades mit
  --reuse-values einmal explizit setzen → Pods starten einmal neu). logLevelOverrides.<service> wirkt binnen Sekunden.
  Entfernen: --set-string logLevelOverrides.executor= ("Setting the override to null does not remove it").
  Global: --set logLevel=debug (Neustart) oder kubectl patch configmap k10-config '{"data":{"loglevel":"debug"}}'
  (live, aber nächstes helm upgrade setzt logLevel zurück). Pro Service auch loglevel.<service> in k10-config.
  Pods, die ein Service für eine Operation startet (Datamover, FRS), erben dessen Level.
- k10_debug.sh: Default-Ausgabe k10_debug_logs.tar.gz; -n <namespace> -o <datei>; --prom-duration / --prom-start-time /
  --prom-metrics-only. Metriken nur mit dem Kasten-eigenen Prometheus. Alternative: Settings → System Information →
  Support-Logs im Dashboard.
- Support: Fall über my.veeam.com. Supportmatrix: OCP 4.18 – 4.22 (Seite operating/support, Stand 9.0.12).
- Bundle-Inhalt prüfen = eigene Empfehlung, kein Doku-Zitat.
-->
