---
layout: default
num: '09 · DR mit Argo CD'
meta: 'Thema 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · GitOps &amp; DR · Argo CD</div>

# Sync Waves und ein <span class="accent">PostSync</span>-Hook<span class="dot">.</span>

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: shop-dr-restore
  namespace: shop
  annotations:
    argocd.argoproj.io/hook: PostSync              # erst, wenn alles Synced + Healthy ist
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
        command: ["/bin/sh", "/scripts/restore-latest.sh"]     # gleiches Skript wie bei Flux
        volumeMounts: [{ name: scripts, mountPath: /scripts }]
      volumes: [{ name: scripts, configMap: { name: shop-dr-restore } }]
```

<v-clicks>
<ul class="tips">
  <li>RestoreAction direkt als Argo-Ressource? Dann Lua-Health-Check auf <code>status.state</code> nötig – Argo kennt Kasten-CRs nicht</li>
  <li>Hook nur in der DR-Application, nicht in der Produktions-App – sonst Restore bei jedem Sync</li>
</ul>
</v-clicks>

<!--
- Sync Waves (argocd.argoproj.io/sync-wave) ersetzen dependsOn – innerhalb einer Application.
- PostSync-Hooks laufen nach einem Sync, wenn alle Ressourcen Healthy sind – passt für einen einmaligen Restore
  in einen frisch aufgebauten DR-Cluster. hook-delete-policy: HookSucceeded räumt den Job weg.
- Achtung: Hooks laufen bei JEDEM Sync der Application erneut → nur in einer eigenen DR-Application bzw. im
  DR-Overlay (ApplicationSet-Generator, Kustomize-Overlay) einbinden.
- Alternative mit Sync Waves: Wave 0 App, Wave 1 RestoreAction als Ressource. Nachteil: RestoreAction hat generateName
  (Argo braucht feste Namen), braucht einen konkreten RestorePoint-Namen und einen Health-Check, z. B.:
    actions.kio.kasten.io/RestoreAction:
      health.lua: |
        hs = { status = "Progressing" }
        if obj.status ~= nil then
          if obj.status.state == "Complete" then hs.status = "Healthy" end
          if obj.status.state == "Failed" then hs.status = "Degraded" end
        end
        return hs
  → für DR besser der Job (sucht den neuesten RestorePoint selbst).
- Health-Checks für config.kio.kasten.io (Profile/Policy) → Thema 4, Argo-CD-Folie.
- Image: eigenes, gepflegtes Tools-Image mit sh + kubectl aus der internen Registry verwenden.
-->
