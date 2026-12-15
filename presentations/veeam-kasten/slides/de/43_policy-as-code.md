---
layout: default
num: '04 · Policy-as-Code'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Policy-as-Code</div>

# Leitplanken per <span class="accent">Admission</span><span class="dot">.</span>

````md magic-move
```yaml
# Jede App-Backup-Policy muss nach s3-immutable exportieren (oder ein Preset nutzen)
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata: { name: k10-require-immutable-export }
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
    - apiGroups: [config.kio.kasten.io]
      apiVersions: [v1alpha1]
      resources: [policies]
      operations: [CREATE, UPDATE]
  matchConditions:                   # System-Policies (k10-*) & Report-Policies auslassen
  - name: app-backup-only
    expression: "!object.metadata.name.startsWith('k10-') && object.spec.actions.exists(a, a.action == 'backup')"
  validations:
  - expression: >-
      has(object.spec.presetRef) || object.spec.actions.exists(a, a.action == 'export'
        && a.exportParameters.profile.name == 's3-immutable')
    message: "Kasten-Policy ohne Export nach s3-immutable"
```

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: { name: k10-require-immutable-export }
spec:
  policyName: k10-require-immutable-export
  validationActions: [Warn]          # erst beobachten, dann [Deny]
```
````

<v-clicks>
<ul class="tips">
  <li>Git-fähig sind die CRDs: Policy, PolicyPreset, Profile, BlueprintBinding, TransformSet – Actions &amp; RestorePoints nicht</li>
  <li>Admission auf Actions/RestorePoints (z. B. Löschschutz) = Technical Preview: <code>services.aggregatedapis.admissionController=true</code></li>
  <li>App-scoped Policies: Teams legen Policies im eigenen Namespace an – nur ein Selector, nur die eigene App</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (operating/admission_controller, usage/app_scoped_policies, api/policies):
- Kasten-Ressourcen sind normale Kubernetes-API-Objekte → Admission Webhooks, ValidatingAdmissionPolicy,
  Kyverno, OPA/Gatekeeper nutzbar. Use Cases der Doku: Policies ohne Secrets erzwingen, Restore-Ziel-Namenskonvention,
  RunAction mit Expiry, Löschschutz für RestorePoints (Kyverno-Beispiel mit Ausnahme der Gruppe
  system:serviceaccounts:kasten-io).
- CRD-basierte Ressourcen (Policy, Profile, …) unterliegen Admission immer; Aggregated-API-Ressourcen (Actions,
  RestorePoints, …) nur mit Helm-Value services.aggregatedapis.admissionController=true (Technical Preview, nicht für
  Produktion; sofort aktiv für bestehende Policies → erst Audit/Warn; Webhooks brauchen sideEffects None/NoneOnDryRun,
  interne Operationen werden per Dry-Run geprüft). Mutating: services.aggregatedapis.mutatingAdmissionPolicy=true.
- VAP-Unterstützung im Chart zusätzlich über die Helm-Values unter `vap` (usage/app_scoped_policies/vap) – dort
  liefert Kasten eigene VAPs für app-scoped Nutzer mit.
- App-scoped Policies: Policy im App-Namespace, Selector muss auf diesen Namespace zeigen, nur ein Selector
  (api/policies). RBAC-Setup: access/rbac.
- DR-Policy heißt k10-disaster-recovery-policy (Doku). Name der Report-Policy ist nicht dokumentiert → deshalb
  matchCondition "hat backup-Action" zusätzlich zum k10-Präfix.

Snippet getestet: CEL-Ausdrücke mit cel-go gegen Beispielobjekte ausgewertet (Export nach s3-immutable → erlaubt,
kein Export / anderes Profil → verweigert, presetRef → erlaubt, k10-* → nicht geprüft).
ValidatingAdmissionPolicy ist GA in admissionregistration.k8s.io/v1 ab Kubernetes 1.30 (OpenShift 4.17).
Im Testcluster geprüft (K10 9.0.12, 2026-12-15): Policy-CRD hat ein festes Schema (kein preserve-unknown-fields, exportParameters ist typisiertes Objekt) → CEL
kennt die Felder. Fehlt exportParameters, schlägt ein Zugriff ohne has() trotzdem fehl → failurePolicy Fail = Deny. Mit [Warn] beginnen.

GitOps-Hinweise:
- Profile-Secrets nicht im Klartext in Git → Sealed Secrets / External Secrets Operator.
- K10 schreibt .status in Policy/Profile → Argo CD und Flux: siehe die nächsten zwei Folien (Health-Checks, Status-Diff).
  Kasten-Doku empfiehlt, status beim Apply wegzulassen.
- <Ocp /> OpenShift GitOps (Argo CD) funktioniert identisch; Application-Controller braucht RBAC auf config.kio.kasten.io.
-->
