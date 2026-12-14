---
layout: default
num: '04 · GitOps with Argo CD'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · GitOps with Argo CD</div>

# Argo CD waits for <span class="accent">validation</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: { name: kasten-config, namespace: argocd }   # OpenShift GitOps: openshift-gitops
spec:
  project: default
  source:
    repoURL: https://git.example.com/platform/backup.git
    targetRevision: main
    path: kasten/config            # Profiles → Presets → Policies (sync waves 0/1/2)
  destination: { server: https://kubernetes.default.svc, namespace: kasten-io }
  syncPolicy:
    automated: { prune: true, selfHeal: true }
    syncOptions: [SkipDryRunOnMissingResource=true]   # CRDs only arrive with the chart
```

```yaml
apiVersion: v1
kind: ConfigMap
metadata: { name: argocd-cm, namespace: argocd }
data:
  resource.customizations: |
    config.kio.kasten.io/*:
      health.lua: |
        hs = { status = "Progressing", message = "K10 still validating" }
        if obj.status ~= nil and obj.status.validation == "Success" then
          hs.status = "Healthy"; hs.message = "validated"
        elseif obj.status ~= nil and obj.status.validation == "Failed" then
          hs.status = "Degraded"; hs.message = "validation failed"
        end
        return hs
```
````

<v-clicks>
<ul class="tips">
  <li>Without a health check Argo CD knows no state for Kasten CRs – a <code>Failed</code> policy stays "Synced"</li>
  <li>With health check + <code>argocd.argoproj.io/sync-wave</code> the policy only starts once profile &amp; preset are <code>Success</code></li>
  <li><Ocp /> OpenShift GitOps: the operator overwrites <code>argocd-cm</code> → Lua goes into the <code>ArgoCD</code> CR, <code>spec.resourceHealthChecks</code> (per kind)</li>
</ul>
</v-clicks>

<!--
Verified against the argo-cd docs (stable: operator-manual/health.md, user-guide/diffing.md, sync-options.md, sync-waves.md)
and argocd-operator docs/reference/argocd.md:
- Custom health checks in argocd-cm: resource.customizations.health.<group>_<kind> OR key resource.customizations with
  a wildcard in the kind ("config.kio.kasten.io/*" → health.lua). Wildcards only work in the resource.customizations key.
- Lua receives obj; returns status (Healthy/Progressing/Degraded/Suspended/Missing/Unknown) + message.
  Snippet tested with lupa against sample objects: no status/Pending → Progressing, Success → Healthy, Failed → Degraded.
- All Kasten config CRs (Policy, PolicyPreset, Profile, BlueprintBinding, TransformSet) have .status.validation
  (Pending/Success/Failed) per docs.kasten.io 9.0.12 → one health check for the whole group.
- Sync waves: annotation argocd.argoproj.io/sync-wave: "0"/"1"/"2" on profile/preset/policy; Argo waits between
  waves until the resources of the previous wave are healthy.
- SkipDryRunOnMissingResource=true: dry run skipped while the CRD is missing (e.g. initial bootstrap with the chart).
- Status diff: since Argo CD 3.0 the default is ignoreResourceStatusField: all (before: crd) → the .status written
  by K10 causes no diff. Never commit status to Git (the Kasten docs also recommend leaving status out).
- OpenShift GitOps = argocd-operator: argocd-cm is generated from the ArgoCD CR; spec.resourceHealthChecks
  (group, kind, check). ⚠️ verify: whether wildcards in kind work there – otherwise add one per kind (Policy, PolicyPreset, Profile).
- Profile secrets: not in plain text → Sealed Secrets / External Secrets Operator / argocd-vault-plugin.
- Restoring a GitOps-managed app (Kasten docs "restrictions"): disable auto-sync
  (`argocd app set <app> --sync-policy none`), otherwise the controller works against the restore; docs recommend a data-only restore.
Customer versions (Kasten, OCP, Argo CD) unknown → the status default depends on the Argo version (< 3.0: crd).
-->
