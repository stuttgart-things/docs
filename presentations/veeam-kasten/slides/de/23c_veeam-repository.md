---
layout: default
num: '02 · Veeam Repository'
meta: 'Thema 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Veeam Repository (VBR)</div>

# Volumes ins <span class="accent">VBR</span>, Metadaten nach S3<span class="dot">.</span>

````md magic-move
```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Profile
metadata: { name: vbr-repo, namespace: kasten-io }
spec:
  type: Location
  locationSpec:
    type: VBR
    credential:
      secretType: VBRKey
      secret: { apiVersion: v1, kind: Secret, name: k10-vbr-secret, namespace: kasten-io }  # vbr_user, vbr_password
    vbr:
      repoName: k8s-hardened-repo
      serverAddress: vbr.example.internal
      serverPort: 9419
      skipSSLVerify: false
```
```yaml
spec:                                # Policy: zwei Ziele
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'
      profile: { name: s3-immutable, namespace: kasten-io }       # Metadaten (Manifeste, Katalog)
      blockModeProfile: { name: vbr-repo, namespace: kasten-io }  # Volume-Daten → VBR
      exportData: { enabled: true }
```
````

<v-clicks>
<ul class="tips">
  <li>Erzwingt Block-Mode-Export für alle Volumes der Policy – nur Provisioner mit Block-Mode-Support (z. B. vSphere CSI, Ceph RBD, Azure Disk)</li>
  <li>Gewinn ist vor allem organisatorisch: K8s-Backups in der Veeam-Konsole neben den VMs, Hardened Repository, Tape, Offsite-Kopien</li>
  <li>Immutability im VBR-Repository einstellen – Kasten-<code>protectionPeriod</code> darf nicht länger sein</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/profiles, usage/protect, install/storage):
- Profile: locationSpec.type: VBR, credential.secretType: VBRKey, Secret-Keys vbr_user / vbr_password,
  vbr.repoName, vbr.serverAddress, vbr.serverPort (Default 9419 = VBR REST API), vbr.skipSSLVerify.
- Policy: exportParameters.profile (Metadaten) + exportParameters.blockModeProfile (Snapshot-Daten), beide wörtlich in der Doku.
  ⚠️ prüfen: api/profiles sagt, ein VBR-Profile wird immer zusammen mit einem zweiten Profile genutzt; usage/protect erlaubt
  im Dashboard ein VBR-Profile allein als Export-Ziel (Block Mode automatisch). Für den Betrieb: immer zwei Ziele.
- Block Mode ist Pflicht für alle Snapshots der Policy; kompatibel sind nur Provisioner mit Block-Mode-Export
  (Doku nennt u. a. vSphere CSI, Ceph RBD CSI, Azure Disk CSI). Ursprünglich vSphere-only – Support-Matrix der
  eingesetzten Version prüfen (⚠️ prüfen).
- Immutability: im VBR-Repository (7–9999 Tage); Kasten-protectionPeriod ≤ VBR-Immutability.
- Interessant, wenn vSphere + Veeam Backup & Replication ohnehin im Haus sind: gleiche Konsole, gleiches
  Hardened Repository, gleiche Offsite-/Tape-Prozesse wie für VMs. Lizenzfragen mit Veeam klären.
-->
