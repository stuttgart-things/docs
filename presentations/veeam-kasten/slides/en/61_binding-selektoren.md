---
layout: default
num: '06 · Selectors'
meta: 'Topic 6 · BlueprintBindings'
---

<div class="page-label">06 · Selectors</div>

# By rule, not by <span class="accent">annotation</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: BlueprintBinding
metadata: { name: mongo-hooks, namespace: kasten-io }
spec:
  blueprintRef: { name: mongo-hooks, namespace: kasten-io }
  resources:
    matchAll:
    - type:
        operator: In
        values: [{ group: apps, resource: deployments }]
    - labels: { key: app.kubernetes.io/name, operator: In, values: [mongodb] }
```

```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: BlueprintBinding
metadata: { name: mongo-hooks, namespace: kasten-io }
spec:
  blueprintRef: { name: mongo-hooks, namespace: kasten-io }
  resources:
    matchAll:                        # all must match …
    - type:
        operator: In
        values: [{ group: apps, resource: deployments }]
    - namespace: { operator: NotIn, values: [team-a-sandbox] }
    - annotations: { key: kanister.kasten.io/blueprint, operator: DoesNotExist }   # opt-out via annotation
    matchAny:                        # … and at least one of these
    - labels: { key: app.kubernetes.io/name, operator: In, values: [mongodb] }
    - labels: { key: app, operator: In, values: [mongo] }
```
````

<v-clicks>
<ul class="tips">
  <li>Binding beats annotation – without a <code>DoesNotExist</code> rule a team cannot override the blueprint</li>
  <li>If several bindings match, the <b>oldest</b> wins – without a warning. Keep bindings non-overlapping</li>
  <li>Also applies to workloads created later – a binding without rules is invalid</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/blueprintbindings, usage/blueprint_bindings):
- spec.blueprintRef {name, namespace}, spec.resources.matchAll / matchAny (list of requirements), spec.disabled (default false).
- Requirement = exactly one of: type (GVRN: group, version, resource, name; operators In/NotIn),
  namespace, annotations (key), labels (key) – operators In, NotIn, Exists, DoesNotExist;
  values required for In/NotIn, empty for Exists/DoesNotExist.
- Match: all of matchAll AND at least one of matchAny (if present). Without any requirement → invalid.
- Precedence: binding over annotation ("by default"). The docs example uses exactly the trick annotations
  kanister.kasten.io/blueprint DoesNotExist so annotated workloads stay excluded.
- Several matching bindings: "Veeam Kasten will use the earliest created one" – visible in the dashboard under
  Applications → Configure Blueprints → Matching Bindings.
- type.values: version and name optional (docs example only group + resource).
- Status: `kubectl get blueprintbindings.config.kio.kasten.io -n kasten-io -w` → columns DISABLED, STATUS.
- The blueprint must fit the type: mongo-hooks (topic 5) uses .Deployment ⇒ bind deployments only;
  for StatefulSets a second binding with its own blueprint (.StatefulSet templates).
- <Ocp /> DeploymentConfigs: type group apps.openshift.io, resource deploymentconfigs (⚠️ verify, DCs are deprecated).
-->
