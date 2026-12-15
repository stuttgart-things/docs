---
layout: default
num: '02 · Veeam Repository'
meta: 'Topic 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Veeam Repository (VBR)</div>

# Volumes to <span class="accent">VBR</span>, metadata to S3<span class="dot">.</span>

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
spec:                                # Policy: two targets
  actions:
  - action: backup
  - action: export
    exportParameters:
      frequency: '@daily'
      profile: { name: s3-immutable, namespace: kasten-io }       # metadata (manifests, catalog)
      blockModeProfile: { name: vbr-repo, namespace: kasten-io }  # volume data → VBR
      exportData: { enabled: true }
```
````

<v-clicks>
<ul class="tips">
  <li>Forces block mode export for all volumes of the policy – only provisioners with block mode support (e.g. vSphere CSI, Ceph RBD, Azure Disk)</li>
  <li>The gain is mostly organizational: K8s backups in the Veeam console next to the VMs, hardened repository, tape, offsite copies</li>
  <li>Configure immutability in the VBR repository – the Kasten <code>protectionPeriod</code> must not be longer</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (api/profiles, usage/protect, install/storage):
- Profile: locationSpec.type: VBR, credential.secretType: VBRKey, secret keys vbr_user / vbr_password,
  vbr.repoName, vbr.serverAddress, vbr.serverPort (default 9419 = VBR REST API), vbr.skipSSLVerify.
- Policy: exportParameters.profile (metadata) + exportParameters.blockModeProfile (snapshot data), both verbatim in the docs.
  ⚠️ verify: api/profiles says a VBR profile is always used together with a second profile; usage/protect allows
  a VBR profile alone as export target in the dashboard (block mode automatic). For operations: always two targets.
- Block mode is mandatory for all snapshots of the policy; only provisioners with block mode export are compatible
  (docs name vSphere CSI, Ceph RBD CSI, Azure Disk CSI among others). Originally vSphere-only – check the support
  matrix of the deployed version (⚠️ verify).
- Immutability: in the VBR repository (7–9999 days); Kasten protectionPeriod ≤ VBR immutability.
- Interesting where vSphere + Veeam Backup & Replication are already in place: same console, same
  hardened repository, same offsite/tape processes as for VMs. Clarify licensing with Veeam.
-->
