---
layout: default
num: '04 · GitOps mit Flux'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · GitOps mit Flux</div>

# Flux prüft per <span class="accent">CEL</span><span class="dot">.</span>

```yaml {1-9|10-12|13-18}
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata: { name: kasten-config, namespace: flux-system }
spec:
  dependsOn: [{ name: kasten }]      # Kustomization mit HelmRelease/CRDs zuerst
  interval: 10m
  path: ./kasten/config
  prune: true
  sourceRef: { kind: GitRepository, name: flux-system }
  decryption:                        # Profile-Secrets SOPS-verschlüsselt in Git
    provider: sops
    secretRef: { name: sops-age }
  wait: true
  timeout: 5m
  healthCheckExprs:                  # ohne kind: gilt für alle Kinds der Gruppe
  - apiVersion: config.kio.kasten.io/v1alpha1
    failed: status.validation == 'Failed'
    current: status.validation == 'Success'
```

<v-clicks>
<ul class="tips">
  <li><code>healthCheckExprs</code> erst ab Flux 2.5 – ohne zählt nur „angewendet“, nicht „von K10 validiert“</li>
  <li><code>Pending</code> ist weder <code>failed</code> noch <code>current</code> ⇒ Flux wartet bis <code>timeout</code>, dann Kustomization not Ready</li>
  <li>Restore einer GitOps-App: vorher <code>flux suspend kustomization &lt;app&gt;</code> – sonst überschreibt Flux den Restore</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen fluxcd/kustomize-controller docs/spec/v1/kustomizations.md (main) + CHANGELOG:
- healthCheckExprs: apiVersion (nur Gruppe zählt), kind optional (ohne = alle Kinds der Gruppe), current (Pflicht),
  inProgress, failed (optional). Auswertung inProgress → failed → current; erster Treffer bestimmt den Zustand.
  Eingeführt mit kustomize-controller 1.5.0 (RFC-0009) = Flux v2.5.
- Fehlende Felder: Doku warnt, dass Ausdrücke auf nicht existierende Felder bis zum Timeout warten → passt hier,
  weil K10 status.validation kurz nach dem Apply setzt.
- wait: true → Health-Checks für alle Ressourcen der Kustomization (healthChecks wird dann ignoriert).
- dependsOn: Kustomization wird erst angewendet, wenn die referenzierte Kustomization Ready ist. "kasten" = die
  Kustomization, die HelmRelease + CRDs von Kasten ausrollt (Name frei gewählt).
- decryption.provider: sops, secretRef auf Secret mit Age/PGP-Key (Datei-Suffix .agekey bzw. .asc).
- Alle Kasten-Config-CRs haben .status.validation (Pending/Success/Failed), docs.kasten.io 9.0.12.
- Reihenfolge Profile → Preset → Policy: entweder getrennte Kustomizations mit dependsOn oder darauf vertrauen,
  dass K10 revalidiert (Policies werden bei Preset-Statuswechsel revalidiert).
- Restore GitOps-verwalteter Apps (Kasten-Doku "restrictions"): Reconcile pausieren (flux suspend …,
  danach flux resume …), Data-only-Restore bevorzugen.
- Flux ändert .status nicht und vergleicht per Server-Side Apply nur eigene Felder → kein Dauer-Diff durch K10-Status.
Kundenversionen unbekannt → ⚠️ prüfen: Flux ≥ 2.5 beim Kunden, sonst nur healthChecks auf HelmRelease/Deployments.
-->
