---
layout: default
num: '04 · Policy-as-Code'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Policy-as-Code</div>

# Guardrails via <span class="accent">admission</span><span class="dot">.</span>

````md magic-move
```yaml
# Every app backup policy must export to s3-immutable (or use a preset)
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
  matchConditions:                   # skip system policies (k10-*) & report policies
  - name: app-backup-only
    expression: "!object.metadata.name.startsWith('k10-') && object.spec.actions.exists(a, a.action == 'backup')"
  validations:
  - expression: >-
      has(object.spec.presetRef) || object.spec.actions.exists(a, a.action == 'export'
        && a.exportParameters.profile.name == 's3-immutable')
    message: "Kasten policy without export to s3-immutable"
```

```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: { name: k10-require-immutable-export }
spec:
  policyName: k10-require-immutable-export
  validationActions: [Warn]          # observe first, then [Deny]
```
````

<v-clicks>
<ul class="tips">
  <li>Git-ready are the CRDs: Policy, PolicyPreset, Profile, BlueprintBinding, TransformSet – not actions &amp; restore points</li>
  <li>Admission on actions/restore points (e.g. delete protection) = technical preview: <code>services.aggregatedapis.admissionController=true</code></li>
  <li>App-scoped policies: teams create policies in their own namespace – one selector, their own app only</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (operating/admission_controller, usage/app_scoped_policies, api/policies):
- Kasten resources are normal Kubernetes API objects → admission webhooks, ValidatingAdmissionPolicy,
  Kyverno, OPA/Gatekeeper usable. Docs use cases: enforce policies without secrets, restore target naming convention,
  RunAction with expiry, delete protection for restore points (Kyverno example with an exception for the group
  system:serviceaccounts:kasten-io).
- CRD-based resources (Policy, Profile, …) are always subject to admission; aggregated API resources (actions,
  restore points, …) only with Helm value services.aggregatedapis.admissionController=true (technical preview, not for
  production; active immediately for existing policies → audit/warn first; webhooks need sideEffects None/NoneOnDryRun,
  internal operations are checked via dry run). Mutating: services.aggregatedapis.mutatingAdmissionPolicy=true.
- VAP support in the chart additionally via the Helm values under `vap` (usage/app_scoped_policies/vap) – there
  Kasten ships its own VAPs for app-scoped users.
- App-scoped policies: policy in the app namespace, selector must point to that namespace, only one selector
  (api/policies). RBAC setup: access/rbac.
- The DR policy is named k10-disaster-recovery-policy (docs). The report policy name is not documented → hence the
  matchCondition "has a backup action" in addition to the k10 prefix.

Snippet tested: CEL expressions evaluated with cel-go against sample objects (export to s3-immutable → allowed,
no export / other profile → denied, presetRef → allowed, k10-* → not checked).
ValidatingAdmissionPolicy is GA in admissionregistration.k8s.io/v1 from Kubernetes 1.30 (OpenShift 4.17).
Verified in the test cluster (K10 9.0.12, 2026-12-15): the Policy CRD has a fixed schema (no preserve-unknown-fields, exportParameters is a typed object) → CEL
knows the fields. Without exportParameters an access without has() still fails → failurePolicy Fail = deny. Start with [Warn].

GitOps notes:
- Do not put profile secrets into Git in plain text → Sealed Secrets / External Secrets Operator.
- K10 writes .status into Policy/Profile → Argo CD and Flux: see the next two slides (health checks, status diff).
  The Kasten docs recommend leaving status out on apply.
- <Ocp /> OpenShift GitOps (Argo CD) works the same; the application controller needs RBAC on config.kio.kasten.io.
-->
