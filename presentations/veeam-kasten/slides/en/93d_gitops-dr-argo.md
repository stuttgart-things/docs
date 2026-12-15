---
layout: default
num: '09 · DR with Argo CD'
meta: 'Topic 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · GitOps &amp; DR · Argo CD</div>

# Sync waves and a <span class="accent">PostSync</span> hook<span class="dot">.</span>

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: shop-dr-restore
  namespace: shop
  annotations:
    argocd.argoproj.io/hook: PostSync              # only once everything is Synced + Healthy
    argocd.argoproj.io/hook-delete-policy: HookSucceeded
spec:
  backoffLimit: 0
  template:
    spec:
      serviceAccountName: kasten-restore
      restartPolicy: Never
      containers:
      - name: restore
        image: registry.example.internal/tools/kubectl:1.33   # sh + kubectl
        command: ["/bin/sh", "/scripts/restore-latest.sh"]     # same script as with Flux
        volumeMounts: [{ name: scripts, mountPath: /scripts }]
      volumes: [{ name: scripts, configMap: { name: shop-dr-restore } }]
```

<v-clicks>
<ul class="tips">
  <li>RestoreAction directly as an Argo resource? Then a Lua health check on <code>status.state</code> is needed – Argo does not know Kasten CRs</li>
  <li>Hook only in the DR Application, not in the production app – otherwise a restore on every sync</li>
</ul>
</v-clicks>

<!--
- Sync waves (argocd.argoproj.io/sync-wave) replace dependsOn – within one Application.
- PostSync hooks run after a sync once all resources are Healthy – fits a one-time restore
  into a freshly built DR cluster. hook-delete-policy: HookSucceeded removes the job.
- Caution: hooks run again on EVERY sync of the Application → only include them in a dedicated DR Application or
  the DR overlay (ApplicationSet generator, Kustomize overlay).
- Alternative with sync waves: wave 0 app, wave 1 RestoreAction as a resource. Downside: RestoreAction uses generateName
  (Argo needs fixed names), needs a concrete RestorePoint name and a health check, e.g.:
    actions.kio.kasten.io/RestoreAction:
      health.lua: |
        hs = { status = "Progressing" }
        if obj.status ~= nil then
          if obj.status.state == "Complete" then hs.status = "Healthy" end
          if obj.status.state == "Failed" then hs.status = "Degraded" end
        end
        return hs
  → for DR the job is the better choice (it looks up the latest RestorePoint itself).
- Health checks for config.kio.kasten.io (Profile/Policy) → Topic 4, Argo CD slide.
- Image: use your own, maintained tools image with sh + kubectl from the internal registry.
-->
