---
layout: default
num: '02 · Immutability'
meta: 'Topic 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Immutability</div>

# S3 <span class="accent">Object Lock</span><span class="dot">.</span>

````md magic-move
```bash
# Object Lock must be enabled at creation (also turns on versioning)
aws s3api create-bucket --bucket k10-immutable \
  --object-lock-enabled-for-bucket \
  --endpoint-url https://s3.example.internal

aws s3api get-object-lock-configuration --bucket k10-immutable \
  --endpoint-url https://s3.example.internal
```

```yaml {14}
apiVersion: config.kio.kasten.io/v1alpha1
kind: Profile
metadata:
  name: s3-immutable
  namespace: kasten-io
spec:
  type: Location
  locationSpec:
    type: ObjectStore
    credential:
      secretType: AwsAccessKey
      secret: { apiVersion: v1, kind: Secret, name: k10-s3-creds, namespace: kasten-io }
    objectStore:
      protectionPeriod: 240h                # 10 days, allowed 1–90 days
      objectStoreType: S3
      name: k10-immutable
      region: eu-central-1
      endpoint: https://s3.example.internal
```

```json
"Action": [
  "s3:GetBucketObjectLockConfiguration",
  "s3:GetBucketVersioning",
  "s3:ListBucketVersions",
  "s3:GetObjectVersion",
  "s3:DeleteObjectVersion",
  "s3:GetObjectRetention",
  "s3:PutObjectRetention"
]
```
````

<v-clicks>
<ul class="tips">
  <li><code>protectionPeriod</code>: 1–90 days, ≠ Policy retention – it is the window to detect an attack and restore</li>
  <li>K10 extends the locks itself (refresh ≤ 2 days, + up to 20 days buffer) → never delete the Profile, plan capacity</li>
  <li>Bucket with default retention: <code>protectionPeriod</code> &lt; default retention − 20 days, otherwise conflict</li>
</ul>
</v-clicks>

<!--
Verified against docs.kasten.io 9.0.12 (usage/immutable, usage/configuration, api/profiles,
install/aws/aws_permissions):
- Bucket must exist, be reachable, region must match, Object Lock enabled (on some S3-compatible
  systems only possible at creation). Docs example uses `mc mb --with-lock`; AWS CLI equivalent
  (create-bucket --object-lock-enabled-for-bucket, get-object-lock-configuration – standard AWS CLI).
- spec.locationSpec.objectStore.protectionPeriod (Go duration; docs examples 240h, 720h0m0s, 2160h0m0s).
  API comment: "Must be shorter than the bucket default retention period minus 20 days."
- Protection Period 1–90 days, granularity days. Increasing it only takes effect at the next refresh (starts within 2 days).
- Background service refreshes retain-until at least every 2 days, only on the cluster that exported
  (imported Restore Points are NOT extended). Buffer of up to 20 days on retain-until (implementation detail,
  do not count it into the Protection Period). This requires a valid Profile on the bucket to remain in place.
- IAM: exactly the 7 additional actions on the slide (on top of the normal S3 permissions:
  PutObject, GetObject, ListBucket, DeleteObject, GetBucketLocation, bucket policy actions).
- UI: "Enable Immutable Backups" + "Validate Bucket" – validation must pass, otherwise no saving.
- Restore: point-in-time = shortly after export (within Protection Period) or one Protection Period before restore start.
- Generic Storage Backup and Shareable Volume Backup ignore the Protection Period.

⚠️ verify: retention mode (GOVERNANCE/COMPLIANCE) – the docs do not mention it → read it at the customer via
get-object-retention (spot check on slide "Limits").
⚠️ verify: ODF – Ceph RGW supports S3 Object Lock; MCG/NooBaa only partially → check against customer's ODF version.

Background: since 2023 AWS also allows enabling Object Lock on existing buckets
(put-object-lock-configuration); MinIO and many on-prem systems only at creation.
For S3 without its own region (MinIO, RGW): docs say pass region "" if the provider has no region;
many setups use us-east-1 anyway.
-->
