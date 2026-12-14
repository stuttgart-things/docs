---
layout: default
num: '01 · Licensing'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Licensing</div>

# License = <span class="accent">Secret</span><span class="dot">.</span>

````md magic-move
```bash
# At install time: license file as Helm value (plain text or base64)
helm upgrade --install k10 kasten/k10 --namespace kasten-io --version 9.0.12 \
  -f values.yaml \
  --set-file license=./kasten-enterprise.lic
```

```bash
# Later / renewal / node expansion: additional Secret with key "license"
kubectl create secret generic k10-license-2027 -n kasten-io \
  --from-file=license=./kasten-enterprise.lic

# Remove old license = delete the Secret – no pod restart needed
kubectl delete secret k10-license-2026 -n kasten-io
```

```bash
# Status: LICENSE column in the report (reports must be enabled)
kubectl get reports.reporting.kio.kasten.io -n kasten-io
kubectl get reports.reporting.kio.kasten.io <report> -n kasten-io \
  -o jsonpath='{.results.licensing}{"\n"}'   # type, expiry, nodeCount, nodeLimit, status

# Alerting (Prometheus): 1 = compliant, 0 = not compliant
metering_license_compliance_status
```
````

<v-clicks>
<ul class="tips">
  <li>Free Edition is built in: 50 worker nodes for 30 days, then 5 – license Secrets stack, K10 checks all periodically</li>
  <li>Invalid (e.g. node limit exceeded): manual actions + new policies blocked, scheduled ones run 30 days of grace</li>
  <li>Air-gapped: <code>metering.mode=airgap</code>, else “Unable to validate license” – multi-cluster: license on primary, pool for all</li>
  <li><Ocp /> Operator ships the free license; RHMP listings (PAYGO/Term) removed since 8.0.11 → license as Secret as above</li>
</ul>
</v-clicks>

<!--
Question "Is there a dedicated CLI?" → No. Licenses are Kubernetes Secrets in the K10 namespace with the key "license";
managed via Helm value, kubectl or dashboard (Settings → Licenses: paste text or upload .lic).
The Kasten CLIs k10tools (debug/primer) and k10multicluster (multi-cluster bootstrap) have no license commands
(searched k10tools docs 9.0.12). Status: Report CR, Prometheus metric, dashboard.

Verified against docs.kasten.io 9.0.12 (install/advanced, operating/reporting, api/reports, operating/monitoring,
install/offline, multicluster/concepts/license, releasenotes) and chart 9.0.12:
- Helm: --set license=<text> or --set-file license=<file>. Chart (_helpers.tpl k10.getlicense): if the value is
  not base64, the chart encodes it itself; it ends up in Secret k10-license (data.license).
  Without a license value, the chart puts the embedded free license into k10-license (+ possibly k10-trial-license).
- Additional licenses: any Secret name in the K10 namespace, field "license". Multiple Secrets allowed at once,
  K10 periodically checks whether one is valid; "Enterprise license node limits now stack". No restart needed.
- Free Edition: max. 50 worker nodes in the first 30 days, then 5; the free license may need regular updates
  to stay within the 6-month support window.
- Grace period: Enterprise 30 days (since 8.0.x, previously 50), trial without grace. With an invalid license: manual actions
  and new policies blocked, scheduled policies keep running; after expiry no new jobs. Time spent in the
  invalid state is deducted from later grace periods. Trial evaluation: 60 days.
- Node usage of the last two months: Settings → Licenses; Prometheus node_usage_history{timePeriod="YYYYMM"}.
- Report (reporting.kio.kasten.io/v1alpha1, Developer Preview!): results.licensing.{type, expiry, nodeCount,
  nodeLimit, status}; kubectl get reports shows a LICENSE column. Reports: Usage & Reports → Enable Reports
  (creates a report policy).
- Air-gapped: --set metering.mode=airgap; without it: "Unable to validate license", logs "License check failed",
  metering service restarts after 24 h without internet.
- Multi-cluster: license on the primary, leases (valid 1 h) to secondaries; surplus capacity of the secondaries
  goes into the pool. Primary needs an ingress reachable by the secondaries.
- OpenShift: Operator "bundled with the Kasten free license" (5 nodes), Enterprise license on top.
  Release notes 8.0.11: after the Red Hat Marketplace shut down (April 2025) no more license purchases there;
  Enterprise Term/PAYGO listings removed from OperatorHub (kasten-k10-operator-paygo-rhmp-bundle /
  -term-rhmp-bundle) → KB4774. The note about the error "Unable to validate Red Hat Marketplace license"
  on the Operator page only affects legacy installations of the PAYGO edition.

Alerting idea: PrometheusRule on metering_license_compliance_status == 0 (→ Topic 10).
-->
