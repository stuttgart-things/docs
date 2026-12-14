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
# Welche Kasten-Pakete bietet der Cluster an? (Certified / Marketplace)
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
  source: certified-operators         # oder redhat-marketplace → Schritt 1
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
    create: true                     # Chart-Default false – explizit setzen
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

Doku (install/openshift/operator): im OperatorHub "Certified Operator" oder "Marketplace"-Version
("Veeam Kasten (Enterprise - PAYGO)", braucht registrierten Cluster + Red Hat Marketplace Operator).
Free-Lizenz (voll funktionsfähig bis 5 Nodes) ist gebündelt; Enterprise-Lizenz darüber.
Channel stable, Installationsmodus "A specific namespace", Console-Plugin optional aktivierbar.
Paketname + catalogSource NICHT raten, sondern per packagemanifest (Schritt 1) auslesen.
⚠️ prüfen im Kunden-Cluster: catalogSource des gewählten Pakets (certified-operators vs. redhat-marketplace) –
das Bundle k10-kasten-operator-rhmp liegt im Repo redhat-openshift-ecosystem/certified-operators.
Air-Gapped: Paket k10-kasten-operator-rhmp ins ImageSetConfiguration (oc-mirror) aufnehmen (Doku-Beispiel).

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
  Doku: Helm-Installation auf OpenShift immer mit `--set scc.create=true`; die Operator-Doku sagt
  "Veeam Kasten installs customized SCC" und zeigt nur scc.priority im Operand. Ob der Operator scc.create per
  Override setzt, ist im Bundle nicht sichtbar (steckt im Operator-Image) → explizit setzen schadet nicht.
  Seit OCP 4.14 setzt Kasten an eigenen Pods die Annotation openshift.io/required-scc (nicht an Kanister-Hook-Pods).
- `helm template` mit genau diesen Values (Chart 9.0.12): rendert fehlerfrei; ohne dashboardURL Abbruch mit
  "auth.openshift.dashboardURL field is required".
- installPlanApproval: Manual → Upgrades bewusst freigeben, Upgrade-Pfad in Release Notes prüfen.

Status prüfen: `oc get k10 k10 -n kasten-io -o jsonpath='{.status.conditions}' | jq`
→ Helm-Operator setzt Conditions (Initialized, Deployed, ReleaseFailed …); bei ReleaseFailed steht die Helm-Fehlermeldung im Status.

Upgrade (install/upgrade): max. 4 Versionen pro Sprung, sonst Step-Upgrade; ≥ 50 % freier Platz im Catalog-PVC.
Empfohlenen Pfad zeigt Settings → System Information bzw. `k10tools primer upgrade`.
Proxy: OpenShift-Cluster-Proxy greift NICHT für Kasten-Pods → global.proxy.httpProxy/httpsProxy/noProxy im Operand setzen.
Doku: https://docs.kasten.io/latest/install/openshift/operator/
-->
