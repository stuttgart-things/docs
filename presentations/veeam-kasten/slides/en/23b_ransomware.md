---
layout: default
num: '02 · Ransomware scenario'
meta: 'Topic 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Ransomware scenario</div>

# The attacker knows the <span class="accent">S3 secret</span><span class="dot">.</span>

```mermaid
flowchart LR
  A["PVC<br/>encrypted"] --> B["Namespace +<br/>Kasten deleted"] --> C["Empty bucket<br/>with Kasten credentials"]
  C -->|Object Lock · compliance| X["AccessDenied<br/>versions locked"]
  X --> N["Clean cluster<br/>+ Kasten + profile"] --> I["Import policy<br/>receiveString"] --> R["Restore state<br/>before the attack"]
```

<v-clicks>
<ul class="tips">
  <li>Enable Object Lock when <b>creating</b> the bucket – usually impossible afterwards · mode <code>COMPLIANCE</code>, not <code>GOVERNANCE</code></li>
  <li>Noticed late → the latest backups are already encrypted: keep S3 retention long enough for a clean state to survive (Topic 4)</li>
  <li>Run S3 separately from cluster and virtualization, with its own administration and admin accounts</li>
  <li>On-prem with Object Lock: NetApp StorageGRID · Dell ObjectScale/ECS · Pure FlashBlade · Cloudian · Scality · Ceph RGW · MinIO</li>
</ul>
</v-clicks>

<!--
Attack path: whoever has cluster-admin can also read the Location Profile secret in kasten-io and thus the
S3 credentials. Without Object Lock they can delete Kasten and empty the bucket – then nothing is left.
With Object Lock (Topic 2, previous slides): object versions are locked until retain-until; DeleteObjectVersion → AccessDenied.

Recovery: build a new, clean cluster (do not "clean" the compromised one), install Kasten,
Location Profile on the same bucket (read is enough), import policy with the receiveString of the export policy (Topic 9)
→ restore points appear → restore a state from before the attack.
Prerequisite: receiveString and Kasten passkey are stored outside the cluster (vault, runbook).

Docs 9.0.12 (usage/immutable): Kasten extends retain-until itself (background service, checks at least every 2 days,
safety buffer up to 20 days); the profile must stay in place for this. protectionPeriod 1–90 days.
The docs do not mention compliance vs. governance – recommending COMPLIANCE is our own derivation: in governance mode an
account with s3:BypassGovernanceRetention can lift the lock (see limits slide).

On-prem S3 options (all with S3 Object Lock, check details per product/version):
NetApp StorageGRID (common in public sector), Dell ObjectScale/ECS, Pure FlashBlade, Cloudian HyperStore, Scality RING/ARTESCA, Ceph RGW (ODF: RGW yes, MCG/NooBaa limited).
MinIO: community repository github.com/minio/minio archived since 2026-04-25 ("no longer maintained"), community edition
source-only (AGPLv3), no more pre-built binaries/images; successor AIStor (Free/Enterprise).
→ ⚠️ verify: clarify license/support before use, do not recommend community MinIO as a production backup target.

Question for the audience: which S3/storage is available in-house, does it support Object Lock (compliance), who runs it?
-->
