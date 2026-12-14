---
layout: default
num: '06 · Selektoren'
meta: 'Thema 6 · BlueprintBindings'
---

<div class="page-label">06 · Selektoren</div>

# Per Regel statt per <span class="accent">Annotation</span><span class="dot">.</span>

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
    matchAll:                        # alle müssen passen …
    - type:
        operator: In
        values: [{ group: apps, resource: deployments }]
    - namespace: { operator: NotIn, values: [team-a-sandbox] }
    - annotations: { key: kanister.kasten.io/blueprint, operator: DoesNotExist }   # Opt-out per Annotation
    matchAny:                        # … und mindestens einer von diesen
    - labels: { key: app.kubernetes.io/name, operator: In, values: [mongodb] }
    - labels: { key: app, operator: In, values: [mongo] }
```
````

<v-clicks>
<ul class="tips">
  <li>Binding schlägt Annotation – ohne <code>DoesNotExist</code>-Regel kann ein Team den Blueprint nicht übersteuern</li>
  <li>Passen mehrere Bindings, gewinnt das <b>älteste</b> – ohne Warnung. Bindings überschneidungsfrei schneiden</li>
  <li>Greift auch für Workloads, die erst später entstehen – Binding ohne Regeln ist ungültig</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/blueprintbindings, usage/blueprint_bindings):
- spec.blueprintRef {name, namespace}, spec.resources.matchAll / matchAny (Liste von Requirements), spec.disabled (Default false).
- Requirement = genau eins von: type (GVRN: group, version, resource, name; Operatoren In/NotIn),
  namespace, annotations (key), labels (key) – Operatoren In, NotIn, Exists, DoesNotExist;
  values Pflicht bei In/NotIn, leer bei Exists/DoesNotExist.
- Match: alle matchAll UND mindestens eins aus matchAny (falls vorhanden). Ohne jede Requirement → invalid.
- Vorrang: Binding vor Annotation ("by default"). Doku-Beispiel nutzt genau den Trick annotations
  kanister.kasten.io/blueprint DoesNotExist, damit annotierte Workloads ausgenommen bleiben.
- Mehrere passende Bindings: "Veeam Kasten will use the earliest created one" – im Dashboard unter
  Applications → Configure Blueprints → Matching Bindings sichtbar.
- type.values: version und name optional (Doku-Beispiel nur group + resource).
- Status: `kubectl get blueprintbindings.config.kio.kasten.io -n kasten-io -w` → Spalten DISABLED, STATUS.
- Der Blueprint muss zum Typ passen: mongo-hooks (Thema 5) nutzt .Deployment ⇒ nur Deployments binden;
  für StatefulSets ein zweites Binding mit eigenem Blueprint (.StatefulSet-Templates).
- <Ocp /> DeploymentConfigs: type group apps.openshift.io, resource deploymentconfigs (⚠️ prüfen, DCs sind deprecated).
-->
