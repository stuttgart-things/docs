---
layout: default
num: '02 · Location Profile'
meta: 'Thema 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Location Profile</div>

# Profile als <span class="accent">Code</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: k10-s3-creds
  namespace: kasten-io
type: secrets.kanister.io/aws          # Typ wird validiert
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
      name: k10-backups                     # Bucket
      region: eu-central-1
      endpoint: https://s3.example.internal  # nur bei S3-kompatiblem Storage
```

```bash
# STATUS-Spalte: Success | Failed – nur Success-Profile verwenden
kubectl get profiles.config.kio.kasten.io -n kasten-io -w

# Bei Failed: Fehlerdetails der Validierung
kubectl get profiles.config.kio.kasten.io s3-primary -n kasten-io \
  -o jsonpath='{.status.validation}{"\n"}{.status.error}{"\n"}'
```
````

<v-clicks>
<ul class="tips">
  <li>Secret-Typ <code>secrets.kanister.io/aws</code> und Key-Namen sind fix – falscher Typ ⇒ Profile wird nicht valide</li>
  <li>Self-signed Endpoint: <code>skipSSLVerify: true</code> nur im Labor – produktiv CA per Helm-Value <code>cacertconfigmap.name</code></li>
  <li><Ocp label="ODF" /> Secret einer ObjectBucketClaim hat andere Keys → ins Kanister-Format umkopieren</li>
</ul>
</v-clicks>

<!--
Verifiziert:
- Secret-Typ "secrets.kanister.io/aws", Keys aws_access_key_id / aws_secret_access_key (optional aws_session_token, role):
  kanisterio/kanister pkg/secrets/aws.go – der Typ wird dort explizit geprüft.
- Profile-Struktur (config.kio.kasten.io/v1alpha1, spec.type Location, locationSpec.type ObjectStore,
  credential.secretType AwsAccessKey, objectStore.objectStoreType/name/region/endpoint):
  Beispiel im Kasten-eigenen Repo kastenhq/blueprint-ai (redis-standalone-example/tests/profile.yaml).
- Helm-Value cacertconfigmap.name / .key: Chart k10 9.0.12 (README + _helpers.tpl).
- Doku api/profiles (9.0.12): Secret per `kubectl create secret generic … --type secrets.kanister.io/aws`,
  Profile-Beispiel identisch aufgebaut; `kubectl get profiles.config.kio.kasten.io -n kasten-io -w` → STATUS Success.
- objectStore.skipSSLVerify: optional, Default false (Profile API Type). endpoint nur für S3-kompatible Anbieter.
  region: "Required, if supported by provider. If provider does not support region, pass \"\"".
  path/pathType optional (werden bei der Validierung generiert).
- status.validation: Success | Failed ("Only profiles which have status of Success should be used"),
  status.error: Array der Validierungs-/Initialisierungsfehler.

Weitere objectStoreType-Werte: GCS, Azure (+ VeeamVaultAzure); locationSpec.type außerdem FileStore (NFS/PVC) und VBR.
Profile und Secret liegen im K10-Namespace; Policies referenzieren das Profile per Name (Thema 4).

OpenShift / ODF:
- S3 über Ceph RGW (ocs-storagecluster-cephobjectstore) oder MCG/NooBaa (ObjectBucketClaim).
- ⚠️ prüfen: OBC-Secrets heißen wie die OBC und enthalten AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY (Großbuchstaben),
  Bucket-Name + Endpoint stehen in der gleichnamigen ConfigMap (BUCKET_NAME, BUCKET_HOST, BUCKET_PORT).
- Interner Endpoint mit Service-CA → CA-ConfigMap über cacertconfigmap.name einbinden statt skipSSLVerify.
- Backup auf denselben ODF-Cluster ist kein Off-Site-Backup – Export-Ziel sollte außerhalb des Cluster-Failure-Domains liegen.
-->
