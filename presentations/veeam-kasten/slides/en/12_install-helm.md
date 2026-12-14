---
layout: default
num: '01 · Installation (Helm)'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Installation · generic</div>

# Installation via <span class="accent">Helm</span><span class="dot">.</span>

````md magic-move
```bash
helm repo add kasten https://charts.kasten.io/
helm repo update

# Only reliable reference: the values of the target version
helm show values kasten/k10 --version 9.0.12 > k10-values-default.yaml
```

```yaml
# values.yaml
global:
  persistence:
    storageClass: <storageclass>   # for K10's own PVCs (catalog, jobs, …)
ingress:
  create: true
  class: nginx
  host: k10.example.com
  tls:
    enabled: true
auth:
  tokenAuth:
    enabled: true                  # lab – production: OIDC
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
  <li>Always pin <code>--version</code> – diff values between releases via <code>helm show values</code></li>
  <li>Values in Git, install via GitOps (Argo CD / Flux) – the OpenShift operator uses the same values</li>
  <li><code>ingress.class</code> is rendered as annotation <code>kubernetes.io/ingress.class</code>, not as <code>ingressClassName</code></li>
  <li>Without Ingress: <code>kubectl port-forward svc/gateway 8080:80 -n kasten-io</code> → <code>/k10/#/</code></li>
</ul>
</v-clicks>

<!--
Generic path on any Kubernetes (incl. OpenShift, if the customer uses Helm there instead of the operator).

Verified (via the operator bundle 9.0.12, whose CR spec = Helm values):
- global.persistence.storageClass, global.persistence.catalog.size
- auth.tokenAuth.enabled, auth.basicAuth.enabled / htpasswd / secretName
- route.* (OpenShift only)

Verified against the Helm chart k10 9.0.12 (rancher/partner-charts, appVersion 9.0.12),
the slide's values.yaml rendered with `helm template` (no errors):
- Ingress k10-ingress, path /k10/, backend gateway:80; class as annotation kubernetes.io/ingress.class (deprecated) –
  controllers that only evaluate spec.ingressClassName may need ingress.annotations or a default IngressClass.
- tls.secretName empty → controller default certificate.
- ingress.create / class / host / urlPath (default release name) / pathType / tls.enabled / tls.secretName
- Service "gateway", port gateway.service.externalPort = 80; NOTES.txt states exactly:
  kubectl --namespace kasten-io port-forward service/gateway 8080:80 → http://127.0.0.1:8080/k10/#/
- global.persistence: storageClass, size 20Gi, metering.size 2Gi, catalog/jobs/logging.size
- auth: basicAuth, tokenAuth, oidcAuth, openshift, ldap (exactly one method active)
- Grafana is no longer installed: grafana.dashboards.enabled only creates dashboards as ConfigMaps
  for an external Grafana sidecar (→ Topic 10).

Verified against docs.kasten.io (9.0.12):
- Repo: `helm repo add kasten https://charts.kasten.io/` (docs quickstart; index.yaml reachable).
- OIDC (access/authentication): auth.oidcAuth.enabled, providerURL, redirectURL, scopes, prompt, clientID,
  clientSecret or clientSecretName, usernameClaim, usernamePrefix, groupClaim, groupPrefix,
  sessionDuration, refreshTokenSupport, pkceRequired.
- Upgrade (install/upgrade): max. 4 versions per jump (otherwise step upgrade with --version),
  ≥ 50 % free space in the catalog PVC; recommended path via Settings → System Information or
  `k10tools primer upgrade`. Docs command: helm get values k10 -o yaml > k10_val.yaml && helm upgrade … -f k10_val.yaml.
- OpenShift with Helm instead of the operator: the docs always set `--set scc.create=true`.

Tip: diff `helm show values` against the values of the previous version before upgrading – Kasten occasionally
renames or removes values (e.g. Grafana).
`kubectl wait deploy --all` waits for all Deployments in the namespace; on problems start with
`kubectl get pods -n kasten-io` and `kubectl get events -n kasten-io --sort-by=.lastTimestamp`.

Docs:
- https://docs.kasten.io/latest/install/install/
- https://docs.kasten.io/latest/install/advanced/
- https://docs.kasten.io/latest/install/upgrade/
-->
