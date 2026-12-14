---
layout: default
num: '02 · Location Profile'
meta: 'Topic 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Location Profile</div>

# Profiles as <span class="accent">Code</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: k10-s3-creds
  namespace: kasten-io
type: secrets.kanister.io/aws          # type is validated
stringData:
  aws_access_key_id: <ACCESS_KEY>
  aws_secret_access_key: <SECRET_KEY>
```

```yaml
apiVersion: config.kio.kasten.io/v1alpha1
kind: Profile
metadata:
  name: s3-primary
  namespace: kasten-io
spec:
  type: Location
  locationSpec:
    type: ObjectStore
    credential:
      secretType: AwsAccessKey
      secret: { apiVersion: v1, kind: Secret, name: k10-s3-creds, namespace: kasten-io }
    objectStore:
      objectStoreType: S3
      name: k10-backups                     # bucket
      region: eu-central-1
      endpoint: https://s3.example.internal  # only for S3-compatible storage
```

```bash
# STATUS column: Success | Failed – only use Success profiles
kubectl get profiles.config.kio.kasten.io -n kasten-io -w

# On Failed: validation error details
kubectl get profiles.config.kio.kasten.io s3-primary -n kasten-io \
  -o jsonpath='{.status.validation}{"\n"}{.status.error}{"\n"}'
```
````

<v-clicks>
<ul class="tips">
  <li>Secret type <code>secrets.kanister.io/aws</code> and key names are fixed – wrong type ⇒ profile won't validate</li>
  <li>Self-signed endpoint: <code>skipSSLVerify: true</code> only in the lab – in prod, CA via Helm value <code>cacertconfigmap.name</code></li>
  <li><Ocp label="ODF" /> ObjectBucketClaim Secret has different keys → copy into Kanister format</li>
</ul>
</v-clicks>

<!--
Verified:
- Secret type "secrets.kanister.io/aws", keys aws_access_key_id / aws_secret_access_key (optional aws_session_token, role):
  kanisterio/kanister pkg/secrets/aws.go – the type is explicitly checked there.
- Profile structure (config.kio.kasten.io/v1alpha1, spec.type Location, locationSpec.type ObjectStore,
  credential.secretType AwsAccessKey, objectStore.objectStoreType/name/region/endpoint):
  example in Kasten's own repo kastenhq/blueprint-ai (redis-standalone-example/tests/profile.yaml).
- Helm value cacertconfigmap.name / .key: chart k10 9.0.12 (README + _helpers.tpl).
- Docs api/profiles (9.0.12): Secret via `kubectl create secret generic … --type secrets.kanister.io/aws`,
  profile example structured identically; `kubectl get profiles.config.kio.kasten.io -n kasten-io -w` → STATUS Success.
- objectStore.skipSSLVerify: optional, default false (Profile API type). endpoint only for S3-compatible providers.
  region: "Required, if supported by provider. If provider does not support region, pass \"\"".
  path/pathType optional (generated during validation).
- status.validation: Success | Failed ("Only profiles which have status of Success should be used"),
  status.error: array of validation/initialization errors.

Other objectStoreType values: GCS, Azure (+ VeeamVaultAzure); locationSpec.type also FileStore (NFS/PVC) and VBR.
Profile and Secret live in the K10 namespace; policies reference the profile by name (Topic 4).

OpenShift / ODF:
- S3 via Ceph RGW (ocs-storagecluster-cephobjectstore) or MCG/NooBaa (ObjectBucketClaim).
- ⚠️ verify: OBC Secrets are named like the OBC and contain AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY (uppercase),
  bucket name + endpoint are in the ConfigMap of the same name (BUCKET_NAME, BUCKET_HOST, BUCKET_PORT).
- Internal endpoint with service CA → mount the CA ConfigMap via cacertconfigmap.name instead of skipSSLVerify.
- Backup to the same ODF cluster is not an off-site backup – the export target should be outside the cluster failure domain.
-->
