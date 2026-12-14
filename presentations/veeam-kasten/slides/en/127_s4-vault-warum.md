---
layout: default
num: 'S4 · Vault (Raft)'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S4 · Vault (Raft)</div>

# Vault is a <span class="accent">database</span><span class="dot">.</span>

<table class="mapping" style="margin-bottom: 22px;">
  <thead><tr><th style="width: 22%"></th><th style="width: 39%">Volume snapshot of <code>/vault/data</code></th><th style="width: 39%">Raft snapshot via Blueprint</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Consistency</td><td>crash-consistent copy of a running bolt DB</td><td>consistent, produced by Vault itself</td></tr>
    <tr><td class="col-aspect">HA (3–5 Nodes)</td><td>one PVC per node, snapshots taken at different moments</td><td>one snapshot from the leader covers the cluster</td></tr>
    <tr><td class="col-aspect">Restore target</td><td>the same StorageClass / CSI</td><td>any Vault: other StorageClass, other cluster</td></tr>
    <tr><td class="col-aspect">Encrypted</td><td colspan="2">both: worthless without the <b>original</b> unseal keys or KMS</td></tr>
  </tbody>
</table>

```yaml
backgroundCommand:                     # backup phase in the vault container (sh, no jq)
- sh
- -ec
- |
  vault operator raft snapshot save /tmp/vault.snap
  cat /tmp/vault.snap > /tmp/data      # FIFO → kando location push → Profile s3
```

<v-clicks>
<ul class="tips">
  <li>Keep the keys apart from the backup: auto-unseal (KMS, transit, HSM) or Shamir shares with people</li>
  <li>Token in the Blueprint: only <code>sys/storage/raft/snapshot</code> (read) + <code>snapshot-force</code> (update) – not root</li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12, Vault 2.2.2, single node, Raft storage):
- Backup Complete – Kanister artifact vaultSnapshot (KandoKopiaSnapshot, vault.snap in Profile s3); NO VolumeSnapshot.
- Export Complete.
- Demo 1 (secret + policy deleted, new secret afterwards) → in-place restore Complete.
- Demo 2 (delete ns) → restore from the export Complete in ~2 min into an empty Vault.

DEMO ONLY: in the lab the unseal key and root token sit in Secret vault-keys next to Vault, the Blueprint uses the root token.
Production: auto-unseal (the unseal steps in the restore go away, the throw-away init stays), a snapshot token with
its own policy via a Kubernetes auth role for the Kanister pod or a Secret only K10 can read. No TLS in the lab (tls_disable).
HA with 3 nodes: the Blueprint talks to the leader (Service vault-active in the Helm chart); restore into a 1-node cluster
first, the others join afterwards.

Vault on VMs (outside Kubernetes): out of K10's reach – run the same command as a cron job / systemd timer to S3.

Lab note on storage: in the lab Vault runs on local disk storage (openebs-hostpath). On NFS, Raft hung on the file lock
of the bolt DB (vault.db 0 bytes, port 8200 never open). The Blueprint replaces the volume backup, so the StorageClass does not matter to K10.
<Ocp /> ⚠️ verify: Vault image under the restricted-v2 SCC (IPC_LOCK / disable_mlock) – common at customers: the Vault Helm chart
with global.openshift=true; then adapt the Blueprint to its Service name (vault-active).
Manifests: showcase repo kasten/vault-raft-blueprint.
-->
