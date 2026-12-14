---
layout: default
num: '04 · GitOps mit Argo CD'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · GitOps mit Argo CD</div>

# Argo CD wartet auf <span class="accent">Validierung</span><span class="dot">.</span>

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
    path: kasten/config            # Profiles → Presets → Policies (Sync-Waves 0/1/2)
  destination: { server: https://kubernetes.default.svc, namespace: kasten-io }
  syncPolicy:
    automated: { prune: true, selfHeal: true }
    syncOptions: [SkipDryRunOnMissingResource=true]   # CRDs kommen erst mit dem Chart
```

```yaml
apiVersion: v1
kind: ConfigMap
metadata: { name: argocd-cm, namespace: argocd }
data:
  resource.customizations: |
    config.kio.kasten.io/*:
      health.lua: |
        hs = { status = "Progressing", message = "K10 validiert noch" }
        if obj.status ~= nil and obj.status.validation == "Success" then
          hs.status = "Healthy"; hs.message = "validiert"
        elseif obj.status ~= nil and obj.status.validation == "Failed" then
          hs.status = "Degraded"; hs.message = "Validierung fehlgeschlagen"
        end
        return hs
```
````

<v-clicks>
<ul class="tips">
  <li>Ohne Health-Check kennt Argo CD keinen Zustand für Kasten-CRs – eine <code>Failed</code>-Policy bleibt „Synced“</li>
  <li>Mit Health-Check + <code>argocd.argoproj.io/sync-wave</code> startet die Policy erst, wenn Profile &amp; Preset <code>Success</code> sind</li>
  <li><Ocp /> OpenShift GitOps: Operator überschreibt <code>argocd-cm</code> → Lua in die <code>ArgoCD</code>-CR, <code>spec.resourceHealthChecks</code> (je Kind)</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen argo-cd Doku (stable: operator-manual/health.md, user-guide/diffing.md, sync-options.md, sync-waves.md)
und argocd-operator docs/reference/argocd.md:
- Custom Health Checks in argocd-cm: resource.customizations.health.<group>_<kind> ODER Key resource.customizations mit
  Wildcard im Kind ("config.kio.kasten.io/*" → health.lua). Wildcards funktionieren nur im Key resource.customizations.
- Lua erhält obj; Rückgabe status (Healthy/Progressing/Degraded/Suspended/Missing/Unknown) + message.
  Snippet mit lupa gegen Beispielobjekte getestet: kein status/Pending → Progressing, Success → Healthy, Failed → Degraded.
- Alle Kasten-Config-CRs (Policy, PolicyPreset, Profile, BlueprintBinding, TransformSet) haben .status.validation
  (Pending/Success/Failed) laut docs.kasten.io 9.0.12 → ein Health-Check für die ganze Gruppe.
- Sync-Waves: Annotation argocd.argoproj.io/sync-wave: "0"/"1"/"2" auf Profile/Preset/Policy; Argo wartet zwischen den
  Waves, bis die Ressourcen der vorigen Wave healthy sind.
- SkipDryRunOnMissingResource=true: Dry-Run übersprungen, solange das CRD fehlt (z. B. beim Erst-Bootstrap mit dem Chart).
- Status-Diff: seit Argo CD 3.0 Default ignoreResourceStatusField: all (vorher crd) → .status, den K10 schreibt,
  erzeugt keinen Diff. status nie in Git committen (auch Kasten-Doku empfiehlt, status wegzulassen).
- OpenShift GitOps = argocd-operator: argocd-cm wird aus der ArgoCD-CR generiert; spec.resourceHealthChecks
  (group, kind, check). ⚠️ prüfen: ob dort Wildcards im kind gehen – sonst je Kind (Policy, PolicyPreset, Profile) eintragen.
- Profile-Secrets: nicht im Klartext → Sealed Secrets / External Secrets Operator / argocd-vault-plugin.
- Restore einer GitOps-verwalteten App (Kasten-Doku "restrictions"): Auto-Sync deaktivieren
  (`argocd app set <app> --sync-policy none`), sonst arbeitet der Controller gegen den Restore; Doku empfiehlt Data-only-Restore.
Kundenversionen (Kasten, OCP, Argo CD) unbekannt → Status-Default hängt von Argo-Version ab (< 3.0: crd).
-->
