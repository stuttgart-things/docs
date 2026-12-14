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
metadata:
  name: k10
  namespace: kasten-io
spec:                                # = Helm-Values des Charts
  global:
    persistence:
      storageClass: ocs-storagecluster-ceph-rbd
  route:                             # statt ingress.*
    enabled: true
    tls:
      enabled: true                  # Edge-Route
  auth:
    openshift:
      enabled: true                  # Login via OpenShift OAuth
```
````

<v-clicks>
<ul class="tips">
  <li>Helm-basierter Operator: <code>spec</code> des <code>K10</code>-CRs = Helm-Values → alles aus der Helm-Folie gilt, nur <code>ingress.*</code> → <code>route.*</code></li>
  <li>SCCs legt der Operator selbst an – kein <code>oc adm policy add-scc-to-user</code></li>
  <li><code>installPlanApproval: Manual</code>: Upgrades bewusst freigeben, Upgrade-Pfad in den Release Notes prüfen</li>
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

⚠️ prüfen: auth.openshift.* – Feldnamen nach Helm-Chart-Doku (Kenntnisstand): auth.openshift.enabled,
auth.openshift.serviceAccount, auth.openshift.clientSecret / clientSecretName, auth.openshift.dashboardURL,
auth.openshift.openshiftURL, auth.openshift.insecureCA, auth.openshift.caCertsAutoExtraction.
Ob in 9.x serviceAccount/dashboardURL automatisch ermittelt werden oder gesetzt werden müssen:
https://docs.kasten.io/latest/access/authentication.html#openshift-authentication
(OAuth-Client = ServiceAccount mit serviceaccounts.openshift.io/oauth-redirectreference-Annotation; Dex läuft in K10.)

Status prüfen: `oc get k10 k10 -n kasten-io -o jsonpath='{.status.conditions}' | jq`
→ Helm-Operator setzt Conditions (Initialized, Deployed, ReleaseFailed …); bei ReleaseFailed steht die Helm-Fehlermeldung im Status.

⚠️ prüfen: Upgrade-Pfad https://docs.kasten.io/latest/operating/upgrade.html
Doku: https://docs.kasten.io/latest/install/openshift/operator.html
-->
