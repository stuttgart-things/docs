---
layout: default
num: '10 · Troubleshooting'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Troubleshooting</div>

# First the error, then <span class="accent">debug</span><span class="dot">.</span>

````md magic-move
```bash
# Which backups failed – and why?
COLS='NS:.metadata.namespace,NAME:.metadata.name,POLICY:.metadata.labels.k10\.kasten\.io/policyName,STATE:.status.state'
kubectl get backupactions.actions.kio.kasten.io -A -o "custom-columns=$COLS" | grep -E 'NS|Failed'
kubectl get backupactions.actions.kio.kasten.io -n shop <NAME> -o jsonpath='{.status.error.message}{"\n"}'

# Catalog full? Then everything fails
k10tools debug catalog size
```

```bash
# One service to debug – without a restart (features.restartlessLogLevelChange=true)
helm upgrade k10 kasten/k10 -n kasten-io --reuse-values --set logLevelOverrides.executor=debug

# Reproduce the error, then grab the support bundle – incl. 4 h of metrics
curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_debug.sh | bash -s -- --prom-duration 4h

# Back to info: empty string, not null
helm upgrade k10 kasten/k10 -n kasten-io --reuse-values --set-string logLevelOverrides.executor=
```
````

<v-clicks>
<ul class="tips">
  <li>Removing an override with <code>null</code> doesn't work – Helm restores the old value via <code>--reuse-values</code></li>
  <li>Global <code>logLevel=debug</code> restarts all pods – the ConfigMap patch does not survive a <code>helm upgrade</code></li>
  <li>The bundle contains logs of all services – check for secrets/hostnames before uploading to support</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/support, operating/k10tools, api/actions, install/advanced):
- BackupAction: label k10.kasten.io/policyName only on policy-initiated actions; status.state Pending|Running|
  AttemptFailed|Failed|Complete|Skipped|Deleting; status.error.message "only included if the action does not succeed";
  plus status.exceptions. Per-phase details: actionDetails (see topic 7, jq on .status).
  Quote custom-columns (shell glob / escape \. in the label key).
- k10tools debug catalog size: catalog size + disk usage of the catalog volume. More: debug backupactions,
  debug applications -n <ns>, debug node, debug auth; repository inventory/cleanup (via k10_repo_checker.sh,
  -d = dry run, DR repos never affected). k10tools binary from GitHub (kastenhq/external-tools) or as a pod.
- Log level: only info|debug. features.restartlessLogLevelChange=true (default on new installs; on upgrades with
  --reuse-values set it explicitly once → pods restart once). logLevelOverrides.<service> takes effect within seconds.
  Removal: --set-string logLevelOverrides.executor= ("Setting the override to null does not remove it").
  Global: --set logLevel=debug (restart) or kubectl patch configmap k10-config '{"data":{"loglevel":"debug"}}'
  (live, but the next helm upgrade resets it to logLevel). Per service also loglevel.<service> in k10-config.
  Pods a service starts for an operation (datamover, FRS) inherit its level.
- k10_debug.sh: default output k10_debug_logs.tar.gz; -n <namespace> -o <file>; --prom-duration / --prom-start-time /
  --prom-metrics-only. Metrics only with Kasten's own Prometheus. Alternative: Settings → System Information →
  support logs in the dashboard.
- Support: open a case via my.veeam.com. Support matrix: OCP 4.18 – 4.22 (page operating/support, as of 9.0.12).
- Checking the bundle content = our own recommendation, not a docs quote.
-->
