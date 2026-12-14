---
layout: default
num: '01 · Installation (Helm)'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Installation · generisch</div>

# Installation per <span class="accent">Helm</span><span class="dot">.</span>

````md magic-move
```bash
helm repo add kasten https://charts.kasten.io/
helm repo update

# Einzige verlässliche Referenz: die Values der Zielversion
helm show values kasten/k10 --version 9.0.12 > k10-values-default.yaml
```

```yaml
# values.yaml
global:
  persistence:
    storageClass: <storageclass>   # für K10-eigene PVCs (catalog, jobs, …)
ingress:
  create: true
  class: nginx
  host: k10.example.com
  tls:
    enabled: true
auth:
  tokenAuth:
    enabled: true                  # Labor – produktiv: OIDC
```

```bash
helm upgrade --install k10 kasten/k10 \
  --namespace kasten-io --create-namespace \
  --version 9.0.12 -f values.yaml

kubectl wait deploy --all -n kasten-io \
  --for=condition=Available --timeout=10m
```
````

<v-clicks>
<ul class="tips">
  <li><code>--version</code> immer pinnen – Values zwischen Releases per <code>helm show values</code> diffen</li>
  <li>Values in Git, Install per GitOps (Argo CD / Flux) – dieselben Values nutzt auch der OpenShift-Operator</li>
  <li><code>ingress.class</code> wird als Annotation <code>kubernetes.io/ingress.class</code> gerendert, nicht als <code>ingressClassName</code></li>
  <li>Ohne Ingress: <code>kubectl port-forward svc/gateway 8080:80 -n kasten-io</code> → <code>/k10/#/</code></li>
</ul>
</v-clicks>

<!--
Generischer Weg auf jedem Kubernetes (inkl. OpenShift, falls der Kunde dort Helm statt Operator nutzt).

Verifiziert (über das Operator-Bundle 9.0.12, dessen CR-spec = Helm-Values):
- global.persistence.storageClass, global.persistence.catalog.size
- auth.tokenAuth.enabled, auth.basicAuth.enabled / htpasswd / secretName
- route.* (nur OpenShift)

Verifiziert gegen das Helm-Chart k10 9.0.12 (rancher/partner-charts, appVersion 9.0.12),
die values.yaml der Folie mit `helm template` gerendert (fehlerfrei):
- Ingress k10-ingress, Pfad /k10/, Backend gateway:80; Klasse als Annotation kubernetes.io/ingress.class (deprecated) –
  Controller, die nur spec.ingressClassName auswerten, brauchen ggf. ingress.annotations bzw. eine Default-IngressClass.
- tls.secretName leer → Controller-Default-Zertifikat.
- ingress.create / class / host / urlPath (Default Release-Name) / pathType / tls.enabled / tls.secretName
- Service "gateway", Port gateway.service.externalPort = 80; NOTES.txt nennt exakt:
  kubectl --namespace kasten-io port-forward service/gateway 8080:80 → http://127.0.0.1:8080/k10/#/
- global.persistence: storageClass, size 20Gi, metering.size 2Gi, catalog/jobs/logging.size
- auth: basicAuth, tokenAuth, oidcAuth, openshift, ldap (genau eine Methode aktiv)
- Grafana wird nicht mehr mitinstalliert: grafana.dashboards.enabled legt nur Dashboards als ConfigMaps
  für einen externen Grafana-Sidecar an (→ Thema 10).

⚠️ prüfen: Chart-Repo-URL https://charts.kasten.io/ (Chart-Name k10 verifiziert; Repo-URL aus Kenntnisstand)
OIDC-Felder (auth.oidcAuth.*) → https://docs.kasten.io/latest/access/authentication.html

Tipp: `helm show values` gegen die Values der Vorversion diffen, bevor man upgradet – Kasten benennt
Values gelegentlich um bzw. entfernt sie (z. B. Grafana).
`kubectl wait deploy --all` wartet auf alle Deployments im Namespace; bei Problemen zuerst
`kubectl get pods -n kasten-io` und `kubectl get events -n kasten-io --sort-by=.lastTimestamp`.

Doku:
- https://docs.kasten.io/latest/install/install.html
- https://docs.kasten.io/latest/install/advanced.html
-->
