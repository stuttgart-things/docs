---
layout: default
num: '10 · Tools'
meta: 'Topic 10 · Operations'
---

<div class="page-label">10 · Tools</div>

# No backup CLI – <span class="accent">kubectl</span> and CRs<span class="dot">.</span>

```bash
# k10tools – checks & diagnostics (image matching the Kasten version)
k10tools primer                                  # cluster check: CSI, snapshot classes, RBAC
k10tools primer storage check csi -s <sc>        # round trip PVC → snapshot → restore
k10tools debug backupactions -n shop             # details of failed backups
k10tools repository inventory                    # read-only: what is in the repository?
k10tools k10genericbackup inject -n shop         # sidecar for Generic Storage Backup

# kanctl – Kanister: test Blueprints without a Kasten policy
kanctl create actionset --action backup --namespace kasten-io \
  --blueprint postgres-bp --statefulset shop/postgres --profile kasten-io/kanister-s3
```

<v-clicks>
<ul class="tips">
  <li>First check in an existing environment: <code>k10tools primer</code> – finds missing snapshot classes and annotations</li>
  <li>Day-to-day operation: policies, RunActions, RestoreActions via <code>kubectl</code> and Git – the dashboard shows the same state</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (operating/k10tools): primer (auth check oidc, gvs-cluster-check, storage connect {azure,gcs,pwx,s3,vbr,vsphere},
storage check {csi,awsebs,azure,gcepd,vsphere,blockmount}, vsphere-config, upgrade), debug (auth, catalog size,
backupactions, node, applications, ca-certificate), repository (inventory read-only; cleanup deletes orphans, -d dry run),
k10genericbackup (inject, uninject), openshift (prepare-install, extract-certificates), provider-snapshots, frs.
Usually run as a pod: kubectl run k10tools --image=gcr.io/kasten-images/k10tools:9.0.12 … or via k10_primer.sh (Topic 1).
⚠️ verify: exact flags of k10tools primer storage check csi (-s) and debug backupactions (-n) in the deployed version (k10tools <cmd> --help).

kanctl: CLI from the Kanister project (github.com/kanisterio/kanister) – create ActionSets and validate Blueprints
(kanctl validate). In Kasten environments only for developing/debugging Blueprints; in operation Kasten drives the ActionSets.
Flag syntax: --statefulset <ns>/<name>, --profile <ns>/<name> (Kanister Profile CR, not the Kasten Location Profile)
→ ⚠️ verify against the kanctl version.
k10multicluster: primary/secondary setup (Topic 9 / glossary).
-->
