---
layout: default
num: '04 · GitOps with Flux'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · GitOps with Flux</div>

# Flux checks via <span class="accent">CEL</span><span class="dot">.</span>

```yaml {1-9|10-12|13-18}
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata: { name: kasten-config, namespace: flux-system }
spec:
  dependsOn: [{ name: kasten }]      # Kustomization with HelmRelease/CRDs first
  interval: 10m
  path: ./kasten/config
  prune: true
  sourceRef: { kind: GitRepository, name: flux-system }
  decryption:                        # profile secrets SOPS-encrypted in Git
    provider: sops
    secretRef: { name: sops-age }
  wait: true
  timeout: 5m
  healthCheckExprs:                  # no kind: applies to all kinds of the group
  - apiVersion: config.kio.kasten.io/v1alpha1
    failed: status.validation == 'Failed'
    current: status.validation == 'Success'
```

<v-clicks>
<ul class="tips">
  <li><code>healthCheckExprs</code> only from Flux 2.5 – without it only "applied" counts, not "validated by K10"</li>
  <li><code>Pending</code> is neither <code>failed</code> nor <code>current</code> ⇒ Flux waits until <code>timeout</code>, then the Kustomization is not Ready</li>
  <li>Restoring a GitOps app: run <code>flux suspend kustomization &lt;app&gt;</code> first – otherwise Flux overwrites the restore</li>
</ul>
</v-clicks>

<!--
Verified against fluxcd/kustomize-controller docs/spec/v1/kustomizations.md (main) + CHANGELOG:
- healthCheckExprs: apiVersion (only the group counts), kind optional (omitted = all kinds of the group), current (required),
  inProgress, failed (optional). Evaluation inProgress → failed → current; the first match decides the state.
  Introduced with kustomize-controller 1.5.0 (RFC-0009) = Flux v2.5.
- Missing fields: the docs warn that expressions on non-existent fields wait until the timeout → fine here,
  because K10 sets status.validation shortly after the apply.
- wait: true → health checks for all resources of the Kustomization (healthChecks is then ignored).
- dependsOn: the Kustomization is applied only once the referenced Kustomization is Ready. "kasten" = the
  Kustomization that rolls out Kasten's HelmRelease + CRDs (name freely chosen).
- decryption.provider: sops, secretRef to a Secret with an Age/PGP key (file suffix .agekey or .asc).
- All Kasten config CRs have .status.validation (Pending/Success/Failed), docs.kasten.io 9.0.12.
- Order profile → preset → policy: either separate Kustomizations with dependsOn or rely on
  K10 revalidating (policies are revalidated when a preset's status changes).
- Restoring GitOps-managed apps (Kasten docs "restrictions"): pause reconciliation (flux suspend …,
  then flux resume …), prefer a data-only restore.
- Flux does not change .status and with server-side apply compares only its own fields → no permanent diff from K10 status.
Customer versions unknown → ⚠️ verify: Flux ≥ 2.5 at the customer, otherwise only healthChecks on HelmRelease/Deployments.
-->
