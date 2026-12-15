---
layout: default
num: '09 · App mobility'
meta: 'Topic 9 · DR & Multi-Cluster'
---

<div class="page-label">09 · App mobility</div>

# Export here, <span class="accent">import</span> there<span class="dot">.</span>

````md magic-move
```bash
# Source cluster: get the receiveString of the policy's latest export action
kubectl get exportactions.actions.kio.kasten.io -n shop \
  -l k10.kasten.io/policyName=team-a-daily --sort-by=.metadata.creationTimestamp \
  -o jsonpath='{.items[-1:].spec.receiveString}{"\n"}'
```

```yaml
# Target cluster: picks up new restore points hourly and restores them right away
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
  <li>Import only into a <b>different</b> cluster – the target only needs read/list on the bucket</li>
  <li>Without a restore action only metadata arrives – volumes are created at restore time</li>
  <li>Auto-restore with care: same credentials, external services, jobs running twice</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (usage/migration, api/policies, api/actions ExportAction):
- receiveString: `kubectl get -n mysql exportactions.actions.kio.kasten.io <name> -ojsonpath="{.spec.receiveString}"`;
  no longer retrievable once the ExportAction is deleted. The dashboard shows the string when creating the export policy.
  Label k10.kasten.io/policyName on policy-created ExportActions is documented in api/actions.
  Verified in the test cluster (K10 9.0.12, 2026-12-15): the string stays constant per export policy (all ExportActions identical) and is also stored in the
  policy itself: spec.actions[export].exportParameters.receiveString.
- Import policy: action import with importParameters {profile, receiveString}; frequency = how often the storage is
  checked for new data (several RPs per run possible). Optional action restore with restoreParameters: dataOnly,
  volumeClones, restoreClusterResources, filters, transforms (inline or transformSetRef), targetNamespace (default:
  namespace from the imported RP; never kasten-io as target), pointInTime, hooks.
- "Import policies are only supported for importing applications into a cluster that is different than where the
  application was captured from." The target cluster usually needs only read/list on the storage.
- Without Restore after Import only metadata; volumes from object storage/NFS become native volumes only at restore.
- Docs warning: conflicts on auto-restore – credential reuse, access to external services, exclusive
  resources. → Transforms (topic 8), e.g. scaleToZero, or trigger the restore manually.
- Export with "Snapshot References Only" only works where the target cluster sees the snapshots (same cloud/account);
  for cross-cloud/on-prem use exportData: enabled (topic 3).
- VBR profiles: names must be identical in source and target cluster.
- receiveString in the snippet = shortened docs example. YAML parsed with Python yaml.
-->
