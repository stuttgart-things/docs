---
layout: default
num: '09 · App-Mobilität'
meta: 'Thema 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · App-Mobilität</div>

# Export hier, <span class="accent">Import</span> dort<span class="dot">.</span>

````md magic-move
```bash
# Quellcluster: receiveString der letzten Export-Action der Policy holen
kubectl get exportactions.actions.kio.kasten.io -n shop \
  -l k10.kasten.io/policyName=team-a-daily --sort-by=.metadata.creationTimestamp \
  -o jsonpath='{.items[-1:].spec.receiveString}{"\n"}'
```

```yaml
# Zielcluster: holt neue Restore Points stündlich ab und stellt sie direkt wieder her
apiVersion: config.kio.kasten.io/v1alpha1
kind: Policy
metadata: { name: import-shop, namespace: kasten-io }
spec:
  frequency: '@hourly'
  actions:
  - action: import
    importParameters:
      profile: { name: s3-immutable, namespace: kasten-io }
      receiveString: bIzAPpoanmFUkXV/lh1KoM...Cg5Mov3xvqgpCbL73levOuISe553w
  - action: restore                  # optional: "Restore after Import"
    restoreParameters:
      targetNamespace: shop
      transforms:
      - { transformSetRef: { name: migrate-to-dr, namespace: kasten-io }, json: [] }
```
````

<v-clicks>
<ul class="tips">
  <li>Import nur in einen <b>anderen</b> Cluster – Zielcluster braucht nur Read/List auf den Bucket</li>
  <li>Ohne Restore-Action kommen nur Metadaten – Volumes entstehen erst beim Restore</li>
  <li>Auto-Restore mit Bedacht: gleiche Credentials, externe Dienste, Jobs laufen doppelt</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (usage/migration, api/policies, api/actions ExportAction):
- receiveString: `kubectl get -n mysql exportactions.actions.kio.kasten.io <name> -ojsonpath="{.spec.receiveString}"`;
  nach Löschen der ExportAction nicht mehr abrufbar. Dashboard zeigt den String beim Anlegen der Export-Policy.
  Label k10.kasten.io/policyName auf policy-erzeugten ExportActions laut api/actions dokumentiert.
  Im Testcluster geprüft (K10 9.0.12, 2026-12-15): der String bleibt pro Export-Policy konstant (alle ExportActions identisch) und steht auch in der Policy
  selbst: spec.actions[export].exportParameters.receiveString.
- Import-Policy: action import mit importParameters {profile, receiveString}; frequency = wie oft der Speicher auf neue
  Daten geprüft wird (mehrere RPs pro Lauf möglich). Optionale action restore mit restoreParameters: dataOnly,
  volumeClones, restoreClusterResources, filters, transforms (inline oder transformSetRef), targetNamespace (Default:
  Namespace aus dem importierten RP; kasten-io nie als Ziel), pointInTime, hooks.
- "Import policies are only supported for importing applications into a cluster that is different than where the
  application was captured from." Zielcluster braucht meist nur read/list auf den Speicher.
- Ohne Restore after Import nur Metadaten; Volumes aus Object Storage/NFS werden erst beim Restore zu nativen Volumes.
- Warnung der Doku: Konflikte beim Auto-Restore – Credential-Wiederverwendung, Zugriff auf externe Dienste, exklusive
  Ressourcen. → Transforms (Thema 8), z. B. scaleToZero, oder Restore manuell auslösen.
- Export mit "Snapshot References Only" funktioniert nur, wo der Zielcluster die Snapshots sieht (gleiche Cloud/Account);
  für Cross-Cloud/On-Prem exportData: enabled (Thema 3).
- VBR-Profile: Namen in Quell- und Zielcluster müssen identisch sein.
- receiveString im Snippet = gekürztes Doku-Beispiel. YAML mit Python yaml geparst.
-->
