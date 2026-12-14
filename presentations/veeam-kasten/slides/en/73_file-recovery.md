---
layout: default
num: '07 · Single files'
meta: 'Topic 7 · Restore'
---

<div class="page-label">07 · Single files</div>

# One file, no <span class="accent">full restore</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: datamover.kio.kasten.io/v1alpha1
kind: FileRecoverySession
metadata: { name: frs-shop, namespace: shop }
spec:
  volumes:                           # exported restore points only
  - { restorePointName: scheduled-qtkpwv58rd, pvcName: data-db-0 }
  - { restorePointName: scheduled-7xk2mfp9ab, pvcName: data-db-0 }   # 2nd version to compare
  transports:
    sftp:
      userPublicKey: "ssh-ed25519 AAAA… admin@laptop"
```

```bash
kubectl create -f frs-shop.yaml
kubectl get frs -n shop -w                              # Starting → Processing → Ready

SVC=$(kubectl get frs frs-shop -n shop -o jsonpath='{.status.transports.sftp.serviceName}')
kubectl port-forward -n kasten-io svc/$SVC 8222:2222 &

sftp -P 8222 root@localhost                             # read-only: /<restorepoint>/<pvc>/…
# sftp> get /scheduled-qtkpwv58rd/data-db-0/conf/app.yaml ./app.yaml

kubectl cp ./app.yaml shop/db-0:/data/conf/app.yaml     # back into the pod (needs tar)
kubectl delete frs frs-shop -n shop                     # never deleted automatically
```
````

<v-clicks>
<ul class="tips">
  <li>Exports only: filesystem mode or block mode with ext4/xfs/ntfs, unencrypted – all RPs in the same location</li>
  <li>Data is fetched on demand via FUSE, not the whole volume – the session expires at <code>expiryTime</code></li>
  <li>The FRS pod in <code>kasten-io</code> runs privileged (root, <code>SYS_ADMIN</code>, host <code>/dev</code>)</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/filerecoverysessions, usage/restorefiles):
- FileRecoverySession datamover.kio.kasten.io/v1alpha1 in the app namespace; spec.volumes[] {restorePointName, pvcName};
  several RPs for the same PVC = compare changes; spec.transports.sftp.userPublicKey (required, at least one transport).
- Status: state Starting/Processing/Ready/Failed/Resetting; expiryTime; transports.sftp: endpoints, hostKeyFingerprint,
  hostKeySignature (known_hosts format), portNumber 2222, serviceName, serviceNamespace (kasten-io).
- Short name `frs` from the docs (`kubectl get frs -n app2 -w`).
- Staging host variant per docs: `kubectl port-forward -n kasten-io svc/FRS_SVC_NAME 8222:2222`, `sftp -P 8222 root@localhost`,
  `kubectl cp` (tar needed in the container). Alternatives: SFTP client in an app pod or sidecar pod (the k10tools image has
  a built-in SFTP client; k10tools frs subcommand). Temporary pods are otherwise backed up on the next run.
- Tree: /<restorepoint>/<pvc>/ (or /pN per partition), read-only.
- Requirements: same location for all RPs; filesystem mode export or block mode with unpartitioned ext4/xfs/ntfs
  or GPT/MBR with such partitions; guest filesystem not encrypted.
- Pod: privileged (root) for FUSE/loop devices, host /dev, SYS_ADMIN; Service + NetworkPolicy protect SFTP.
- Limits via Helm: frs.maxMountsPerSession, frs.maxMountsPerNamespace, frs.maxSystemMounts, frs.sessionExpiryTimeInMinutes.
- RBAC: get/create/delete on FileRecoverySession (datamover.kio.kasten.io) – included in k10-admin and k10-basic.
  Port-forward in kasten-io additionally needs pods/portforward rights there.
- Important: quiesce the app before replacing files – app-specific.
- <Ocp /> ⚠️ verify: SCC for the privileged FRS pod – probably brought by Kasten (scc.create), test in the cluster.
- Restore point names are examples.
-->
