---
layout: default
num: '02 · Limits of Immutability'
meta: 'Topic 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Immutability · Limits</div>

# What the lock <span class="accent">protects</span> – and what not<span class="dot">.</span>

<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 20px;">

<div class="surface-accent" style="padding: 24px 30px;">
<div class="eyebrow" style="font-size: 16px;">Protected</div>
<ul class="tips">
  <li>Backup data in the bucket against deletion/overwrite – even via compromised K10 or S3 credentials</li>
  <li>Accidental retire / Policy deletion: data remains until the Protection Period expires</li>
</ul>
</div>

<div class="surface" style="padding: 24px 30px;">
<div class="eyebrow" style="font-size: 16px; color: var(--ocp);">Not protected</div>
<ul class="tips">
  <li>K10 catalog in the cluster: manual retire “deletes” Restore Points from K10's view → make K10 DR immutable too (Topic 9)</li>
  <li>Lost passkey (passphrase / KMS / Vault) → data unreadable</li>
  <li>Retention in <code>GOVERNANCE</code> mode: <code>s3:BypassGovernanceRetention</code> can delete</li>
</ul>
</div>

</div>

<div style="margin-top: 32px;">

```bash
# Spot check: is a K10 object actually locked – and in which mode?
aws s3api list-object-versions --bucket k10-immutable --max-items 1 --endpoint-url https://s3.example.internal
aws s3api get-object-retention --bucket k10-immutable --key <key> --version-id <id> --endpoint-url https://s3.example.internal
```

</div>

<!--
Message: immutability is a property of the bucket, not of K10. It protects the exported data,
but not the ability to find it again (catalog) or to decrypt it (key).

- Without K10 DR (Topic 9), an immutable backup can only be imported with effort after losing the cluster.
- Docs usage/immutable "Comprehensive Protection": an attacker with cluster access can retire all Restore Points –
  from K10's view they then no longer exist. Remedy: DR Policy to an immutable Profile, at least as frequent
  as the most frequent immutable Policy; DR Protection Period ≥ longest Protection Period of the app Profiles.
- Encryption (operating/passkey): envelope encryption – passkeys (passphrase, AWS KMS, HashiCorp Vault Transit,
  Azure Key Vault) protect the primary key. At least one valid passkey required; store the passphrase outside the cluster,
  it is needed for DR. Docs recommend KMS/Vault instead of a passphrase.
- GOVERNANCE vs. COMPLIANCE is generic S3 behavior. The Kasten docs do not mention the mode → ⚠️ verify;
  the spot check on the slide shows it directly in the customer's system (field Retention.Mode).
- Organizational: bucket in a separate account/tenant, K10 credentials without admin rights on the bucket,
  no s3:BypassGovernanceRetention, no s3:PutBucketObjectLockConfiguration for the K10 user
  (per docs K10 only needs GetBucketObjectLockConfiguration – verified, install/aws/aws_permissions).
-->
