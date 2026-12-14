---
layout: default
class: 'is-ocp'
num: '01 · Installation (Operator)'
meta: 'Thema 1 · Architektur & Installation · OpenShift'
---

<div class="page-label">01 · Installation · OpenShift</div>

# Installation per <span class="accent">Operator</span> <Ocp />

````md magic-move
```bash
# Welche Kasten-Pakete bietet der Cluster an? (Free / Terms / Marketplace)
oc get packagemanifests -n openshift-marketplace | grep -i kasten

# Katalogquelle + Default-Channel des gewählten Pakets
oc get packagemanifest k10-kasten-operator-rhmp -n openshift-marketplace \
  -o jsonpath='{.status.catalogSource}{"  "}{.status.defaultChannel}{"\n"}'
```

```yaml
apiVersion: operators.coreos.com/v1
kind: OperatorGroup
metadata:
  name: kasten-io
  namespace: kasten-io               # vorher: oc create namespace kasten-io
spec:
  targetNamespaces: [kasten-io]      # nur OwnNamespace / SingleNamespace
---
apiVersion: operators.coreos.com/v1alpha1
kind: Subscription
metadata:
  name: k10-kasten-operator-rhmp
  namespace: kasten-io
spec:
  name: k10-kasten-operator-rhmp      # Paketname aus Schritt 1
  channel: stable
  source: redhat-marketplace          # catalogSource aus Schritt 1
  sourceNamespace: openshift-marketplace
  installPlanApproval: Manual
```

```yaml
apiVersion: apik10.kasten.io/v1alpha1
kind: K10
metadata: { name: k10, namespace: kasten-io }
spec:                                # = Helm-Values des Charts
  global:
    persistence:
      storageClass: ocs-storagecluster-ceph-rbd
  route:                             # statt ingress.*
    enabled: true
    host: k10.apps.ocp.example.com
    tls: { enabled: true }           # Edge, Redirect von http
  auth:
    openshift:
      enabled: true
      dashboardURL: https://k10.apps.ocp.example.com/k10   # Pflicht, endet auf Release-Name
      openshiftURL: https://api.ocp.example.com:6443
  scc:
    create: true                     # Default false!
```
````

<v-clicks>
<ul class="tips">
  <li>Helm-basierter Operator: <code>spec</code> des <code>K10</code>-CRs = Helm-Values → alles aus der Helm-Folie gilt, nur <code>ingress.*</code> → <code>route.*</code></li>
  <li><code>auth.openshift.dashboardURL</code> ist Pflicht und muss auf <code>/k10</code> (Release-Name) enden – sonst bricht das Rendern ab</li>
  <li><code>scc.create</code> ist per Default <code>false</code>; OAuth-ServiceAccount + Redirect-Annotation legt das Chart selbst an</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen das zertifizierte Bundle k10-kasten-operator-rhmp 9.0.12
(github.com/redhat-openshift-ecosystem/certified-operators):
- Package: k10-kasten-operator-rhmp, Channel: stable (default)
- operatorframework.io/suggested-namespace: kasten-io
- installModes: OwnNamespace + SingleNamespace = true, MultiNamespace + AllNamespaces = false
- Operand: apiVersion apik10.kasten.io/v1alpha1, kind K10, name "k10" (alm-examples)
- spec-Felder aus alm-examples/specDescriptors: route.enabled, route.host, route.tls.enabled,
  global.persistence.storageClass, global.persistence.catalog.size, auth.basicAuth.*, auth.tokenAuth.enabled, metering.mode
- project_layout helm.sdk.operatorframework.io/v1 → Helm-Operator, reconcile-period 2m
- Console-Plugin: "veeam-kasten-console-plugin"
- ClusterPermissions u. a. auf security.openshift.io/securitycontextconstraints und route.openshift.io/routes

Es gibt mehrere Pakete im OperatorHub (Free / Terms-based / Red Hat Marketplace). Daher Schritt 1:
Paketname + catalogSource NICHT raten, sondern per packagemanifest auslesen.
⚠️ prüfen: Paketnamen der Free/Terms-Varianten (vermutlich k10-kasten-operator bzw. k10-kasten-operator-term,
catalogSource certified-operators) – im Kunden-Cluster mit Schritt 1 verifizieren.

auth.openshift.* – verifiziert gegen das Helm-Chart k10 9.0.12 (appVersion 9.0.12, aus rancher/partner-charts,
vom Hersteller für Rancher veröffentlicht; templates/serviceaccount.yaml, secrets.yaml, k10-config.yaml):
- dashboardURL ist `required` und muss mit dem Release-Namen enden ("auth.openshift.dashboardURL should end with the K10's release name").
- Ist serviceAccount leer, legt das Chart einen ServiceAccount mit Annotation
  serviceaccounts.openshift.io/oauth-redirecturi.dex: <dashboardURL>/dex/callback und ein SA-Token-Secret an.
  serviceAccount ist nur Pflicht, wenn clientSecret/clientSecretName gesetzt werden.
- openshiftURL = Issuer des Dex-OpenShift-Connectors (API-Server-URL); weitere Felder: insecureCA,
  useServiceAccountCA, caCertsAutoExtraction (Default true), usernameClaim (email), groupnameClaim (groups).
- route.*: enabled, host, path (Default Release-Name), annotations, labels, tls.enabled,
  tls.insecureEdgeTerminationPolicy (Redirect), tls.termination (edge).
- scc.create (Default false, README: "Whether to create a SecurityContextConstraints for K10 ServiceAccounts"),
  scc.priority, scc.allowCSI. Mit `helm template` geprüft: erst scc.create=true erzeugt SCC "k10-scc".
  ⚠️ prüfen: ob der Operator scc.create implizit setzt – explizit setzen schadet nicht.
- `helm template` mit genau diesen Values (Chart 9.0.12): rendert fehlerfrei; ohne dashboardURL Abbruch mit
  "auth.openshift.dashboardURL field is required".
- installPlanApproval: Manual → Upgrades bewusst freigeben, Upgrade-Pfad in Release Notes prüfen.

Status prüfen: `oc get k10 k10 -n kasten-io -o jsonpath='{.status.conditions}' | jq`
→ Helm-Operator setzt Conditions (Initialized, Deployed, ReleaseFailed …); bei ReleaseFailed steht die Helm-Fehlermeldung im Status.

⚠️ prüfen: Upgrade-Pfad https://docs.kasten.io/latest/operating/upgrade.html
Doku: https://docs.kasten.io/latest/install/openshift/operator.html
-->
