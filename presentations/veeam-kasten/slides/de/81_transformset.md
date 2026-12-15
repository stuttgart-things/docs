---
layout: default
num: '08 · TransformSet'
meta: 'Thema 8 · Transforms'
---

<div class="page-label">08 · TransformSet</div>

# Umziehen heißt <span class="accent">umschreiben</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: TransformSet
metadata: { name: migrate-to-dr, namespace: kasten-io }
spec:
  comment: Restore im DR-Cluster – StorageClass, Registry, Routen
  transforms:
  - subject: { resource: persistentvolumeclaims }
    name: replaceStorageClassName
    json:
    - op: replace
      path: /spec/storageClassName
      regex: ^ocs-storagecluster-ceph-rbd$
      value: ceph-rbd-dr
```

```yaml
  - subject: { group: apps }         # Deployments, StatefulSets, DaemonSets
    name: rewriteRegistry
    json:
    - op: replace
      path: /spec/template/spec/containers/*/image
      regex: ^registry\.prod\.example\.com/(.*)$
      value: registry.dr.example.com/$1
```

```yaml
  - subject: { group: route.openshift.io, resource: routes }
    name: rewriteRouteHost
    json:
    - op: test                       # nur Routen mit gesetztem Host
      path: /spec/host
    - op: replace
      path: /spec/host
      regex: ^(.*)\.apps\.prod\.example\.com$
      value: $1.apps.dr.example.com
```
````

<v-clicks>
<ul class="tips">
  <li><code>replace</code> mit <code>regex</code> ändert nur passende Werte – alles andere bleibt unangetastet</li>
  <li>Pfad-Wildcards: <code>*</code> = eine Ebene, <code>**</code> = beliebig tief; <code>$1</code> = Capture-Gruppe (RE2)</li>
  <li><Ocp /> Routen tragen den Cluster-Hostnamen – ohne Transform zeigt der Restore auf den alten Cluster</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/transformsets, api/transforms):
- TransformSet config.kio.kasten.io/v1alpha1 im Kasten-Namespace; spec.comment (optional), spec.transforms (Pflicht).
  Ungültig, wenn leer oder ein Transform ungültig. Status: `kubectl get transformsets.config.kio.kasten.io -n kasten-io -w`.
- Transform: subject {group, version, resource, name} – leere Felder matchen alles, mindestens ein Feld gesetzt;
  name Pflicht; json = Liste von Operationen test/add/remove/copy/move/replace (path absolut, from bei copy/move).
- Schritt 1 = Doku-Beispiel replaceStorageClassName (dort ssd → gp2), hier mit ODF-Klassennamen.
- replace + regex + value: nur String-Elemente, die auf regex passen, werden ersetzt; Capture-Gruppen per $N.
  Regex-Syntax RE2. Wildcards: * eine Ebene, ** mehrere Ebenen; in copy/move-Zielpfaden Referenzgruppen $N.
- test ohne value/regex = Element existiert. Schlägt test fehl, wird der Rest DIESES Transform-Dokuments übersprungen,
  das nächste läuft weiter. Andere Fehler (z. B. replace auf nicht existierenden Pfad) ⇒ Restore schlägt fehl.
  Deshalb test vor replace bei optionalen Feldern (Route ohne spec.host bekommt generierten Host).
- Im Testcluster geprüft (K10 9.0.12, 2026-12-15): subject nur mit group (apps), ohne resource, ist gültig und greift auf Deployments (Image umgeschrieben).
- Im Testcluster geprüft (K10 9.0.12, 2026-12-15): replace mit Wildcard-Pfad ohne Treffer (/spec/template/spec/containers/*/workingDir, nicht gesetzt) wird
  ohne Fehler übersprungen – der Restore läuft durch. In RestoreAction.spec.transforms braucht transformSetRef zusätzlich json: [].
- Grenzen (usage/restore): PVC-Größe per Transform ändern wird nicht unterstützt; Owner References gehen verloren,
  wenn ein Transform den Namen auf generateName ändert.
- Dashboard: Transform Sets-Seite mit "Test operation"/"Test all operations" gegen Beispielressourcen und Import aus
  anderen TransformSets.
-->
