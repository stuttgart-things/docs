---
layout: default
class: 'is-ocp'
num: '01 · Installation (Operator)'
meta: 'Topic 1 · Architecture & Installation · OpenShift'
---

<div class="page-label">01 · Installation · OpenShift</div>

# Installation via <span class="accent">Operator</span> <Ocp />

````md magic-move
```bash
# Which Kasten packages does the cluster offer? (Certified / Marketplace)
oc get packagemanifests -n openshift-marketplace | grep -i kasten

# Catalog source + default channel of the chosen package
oc get packagemanifest k10-kasten-operator-rhmp -n openshift-marketplace \
  -o jsonpath='{.status.catalogSource}{"  "}{.status.defaultChannel}{"\n"}'
```

```yaml
apiVersion: operators.coreos.com/v1
kind: OperatorGroup
metadata:
  name: kasten-io
  namespace: kasten-io               # beforehand: oc create namespace kasten-io
spec:
  targetNamespaces: [kasten-io]      # only OwnNamespace / SingleNamespace
---
apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: k10-kasten-operator-rhmp
  namespace: kasten-io
spec:
  name: k10-kasten-operator-rhmp      # package name from step 1
  channel: stable
  source: certified-operators         # or redhat-marketplace → step 1
  sourceNamespace: openshift-marketplace
  installPlanApproval: Manual
```

```yaml
apiVersion: apik10.kasten.io/v1alpha1
kind: K10
metadata: { name: k10, namespace: kasten-io }
spec:                                # = Helm values of the chart
  global:
    persistence:
      storageClass: ocs-storagecluster-ceph-rbd
  route:                             # instead of ingress.*
    enabled: true
    host: k10.apps.ocp.example.com
    tls: { enabled: true }           # edge, redirect from http
  auth:
    openshift:
      enabled: true
      dashboardURL: https://k10.apps.ocp.example.com/k10   # required, ends with release name
      openshiftURL: https://api.ocp.example.com:6443
  scc:
    create: true                     # chart default false – set explicitly
```
````

<v-clicks>
<ul class="tips">
  <li>Helm-based operator: <code>spec</code> of the <code>K10</code> CR = Helm values → everything from the Helm slide applies, only <code>ingress.*</code> → <code>route.*</code></li>
  <li><code>auth.openshift.dashboardURL</code> is required and must end with <code>/k10</code> (release name) – otherwise rendering fails</li>
  <li><code>scc.create</code> defaults to <code>false</code>; the chart creates the OAuth ServiceAccount + redirect annotation itself</li>
</ul>
</v-clicks>

<!--
Verified against the certified bundle k10-kasten-operator-rhmp 9.0.12
(github.com/redhat-openshift-ecosystem/certified-operators):
- Package: k10-kasten-operator-rhmp, channel: stable (default)
- operatorframework.io/suggested-namespace: kasten-io
- installModes: OwnNamespace + SingleNamespace = true, MultiNamespace + AllNamespaces = false
- Operand: apiVersion apik10.kasten.io/v1alpha1, kind K10, name "k10" (alm-examples)
- spec fields from alm-examples/specDescriptors: route.enabled, route.host, route.tls.enabled,
  global.persistence.storageClass, global.persistence.catalog.size, auth.basicAuth.*, auth.tokenAuth.enabled, metering.mode
- project_layout helm.sdk.operatorframework.io/v1 → Helm operator, reconcile-period 2m
- Console plugin: "veeam-kasten-console-plugin"
- ClusterPermissions incl. security.openshift.io/securitycontextconstraints and route.openshift.io/routes

Docs (install/openshift/operator): in OperatorHub the "Certified Operator" or "Marketplace" version
("Veeam Kasten (Enterprise - PAYGO)", requires a registered cluster + Red Hat Marketplace Operator).
Free license (fully functional up to 5 nodes) is bundled; Enterprise license beyond that.
Channel stable, installation mode "A specific namespace", console plugin can optionally be enabled.
Do NOT guess package name + catalogSource, read them from the packagemanifest (step 1).
⚠️ verify in the customer cluster: catalogSource of the chosen package (certified-operators vs. redhat-marketplace) –
the bundle k10-kasten-operator-rhmp lives in the repo redhat-openshift-ecosystem/certified-operators.
Air-gapped: add package k10-kasten-operator-rhmp to the ImageSetConfiguration (oc-mirror) (docs example).

auth.openshift.* – verified against the Helm chart k10 9.0.12 (appVersion 9.0.12, from rancher/partner-charts,
published by the vendor for Rancher; templates/serviceaccount.yaml, secrets.yaml, k10-config.yaml):
- dashboardURL is `required` and must end with the release name ("auth.openshift.dashboardURL should end with the K10's release name").
- If serviceAccount is empty, the chart creates a ServiceAccount with the annotation
  serviceaccounts.openshift.io/oauth-redirecturi.dex: <dashboardURL>/dex/callback and an SA token secret.
  serviceAccount is only required if clientSecret/clientSecretName are set.
- openshiftURL = issuer of the Dex OpenShift connector (API server URL); further fields: insecureCA,
  useServiceAccountCA, caCertsAutoExtraction (default true), usernameClaim (email), groupnameClaim (groups).
- route.*: enabled, host, path (default release name), annotations, labels, tls.enabled,
  tls.insecureEdgeTerminationPolicy (Redirect), tls.termination (edge).
- scc.create (default false, README: "Whether to create a SecurityContextConstraints for K10 ServiceAccounts"),
  scc.priority, scc.allowCSI. Checked with `helm template`: only scc.create=true creates SCC "k10-scc".
  Docs: Helm installation on OpenShift always with `--set scc.create=true`; the operator docs say
  "Veeam Kasten installs customized SCC" and only show scc.priority in the operand. Whether the operator sets scc.create via
  override is not visible in the bundle (it lives in the operator image) → setting it explicitly does no harm.
  Since OCP 4.14 Kasten sets the annotation openshift.io/required-scc on its own pods (not on Kanister hook pods).
- `helm template` with exactly these values (chart 9.0.12): renders without errors; without dashboardURL it aborts with
  "auth.openshift.dashboardURL field is required".
- installPlanApproval: Manual → approve upgrades deliberately, check the upgrade path in the release notes.

Check status: `oc get k10 k10 -n kasten-io -o jsonpath='{.status.conditions}' | jq`
→ the Helm operator sets conditions (Initialized, Deployed, ReleaseFailed …); on ReleaseFailed the Helm error message is in the status.

Upgrade (install/upgrade): max. 4 versions per jump, otherwise step upgrade; ≥ 50 % free space in the catalog PVC.
The recommended path is shown in Settings → System Information or via `k10tools primer upgrade`.
Proxy: the OpenShift cluster proxy does NOT apply to Kasten pods → set global.proxy.httpProxy/httpsProxy/noProxy in the operand.
Docs: https://docs.kasten.io/latest/install/openshift/operator/
-->
