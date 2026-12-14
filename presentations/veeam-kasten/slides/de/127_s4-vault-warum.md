---
layout: default
num: 'S4 · Vault (Raft)'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S4 · Vault (Raft)</div>

# Vault ist eine <span class="accent">Datenbank</span><span class="dot">.</span>

<table class="mapping" style="margin-bottom: 22px;">
  <thead><tr><th style="width: 22%"></th><th style="width: 39%">Volume-Snapshot von <code>/vault/data</code></th><th style="width: 39%">Raft-Snapshot per Blueprint</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Konsistenz</td><td>crash-konsistente Kopie einer laufenden bolt-DB</td><td>konsistent, von Vault selbst erzeugt</td></tr>
    <tr><td class="col-aspect">HA (3–5 Nodes)</td><td>ein PVC je Node, Snapshots zu verschiedenen Zeitpunkten</td><td>ein Snapshot vom Leader deckt den Cluster ab</td></tr>
    <tr><td class="col-aspect">Restore-Ziel</td><td>dieselbe StorageClass / derselbe CSI</td><td>jedes Vault: andere StorageClass, anderer Cluster</td></tr>
    <tr><td class="col-aspect">Verschlüsselt</td><td colspan="2">beide: ohne die <b>originalen</b> Unseal-Keys bzw. KMS wertlos</td></tr>
  </tbody>
</table>

```yaml
backgroundCommand:                     # Backup-Phase im Vault-Container (sh, kein jq)
- sh
- -ec
- |
  vault operator raft snapshot save /tmp/vault.snap
  cat /tmp/vault.snap > /tmp/data      # FIFO → kando location push → Profile s3
```

<v-clicks>
<ul class="tips">
  <li>Keys getrennt vom Backup halten: Auto-Unseal (KMS, Transit, HSM) oder Shamir bei Personen</li>
  <li>Token im Blueprint: nur <code>sys/storage/raft/snapshot</code> (read) + <code>snapshot-force</code> (update) – nicht root</li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12, Vault 2.2.2, Single Node, Raft-Storage):
- Backup Complete – Kanister-Artefakt vaultSnapshot (KandoKopiaSnapshot, vault.snap im Profile s3); KEIN VolumeSnapshot.
- Export Complete.
- Demo 1 (Secret + Policy gelöscht, neues Secret danach) → In-place-Restore Complete.
- Demo 2 (delete ns) → Restore aus Export Complete in ~2 min in ein leeres Vault.

NUR DEMO: Im Lab liegen Unseal-Key und Root-Token in Secret vault-keys neben Vault, der Blueprint nutzt den Root-Token.
Produktion: Auto-Unseal (dann entfallen die Unseal-Schritte im Restore, der Wegwerf-Init bleibt), Snapshot-Token mit
eigener Policy über Kubernetes-Auth-Rolle für den Kanister-Pod oder Secret, das nur K10 lesen kann. Kein TLS im Lab (tls_disable).
HA mit 3 Nodes: Blueprint spricht den Leader an (Service vault-active im Helm-Chart); Restore erst in einen 1-Node-Cluster,
die anderen joinen danach.

Vault auf VMs (außerhalb von Kubernetes): K10 kommt nicht ran – dort dasselbe Kommando als Cron/systemd-Timer nach S3.

Lab-Hinweis Storage: Vault läuft im Lab auf lokalem Disk-Storage (openebs-hostpath). Auf NFS hing Raft am File-Lock der
bolt-DB (vault.db 0 Bytes, Port 8200 nie offen). Da der Blueprint den Volume-Backup ersetzt, ist die StorageClass für K10 egal.
<Ocp /> ⚠️ prüfen: Vault-Image unter restricted-v2 SCC (IPC_LOCK / disable_mlock) – beim Kunden üblich: Vault-Helm-Chart
mit global.openshift=true; Blueprint dann auf dessen Service-Namen (vault-active) anpassen.
Manifeste: showcase-Repo kasten/vault-raft-blueprint.
-->
