---
layout: default
num: '02 · Immutability'
meta: 'Thema 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Immutability</div>

# S3 <span class="accent">Object Lock</span><span class="dot">.</span>

````md magic-move
```bash
# Object Lock muss beim Anlegen aktiv sein (schaltet Versioning mit ein)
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
      protectionPeriod: 240h                # 10 Tage, erlaubt 1–90 Tage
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
  <li><code>protectionPeriod</code>: 1–90 Tage, ≠ Policy-Retention – sie ist das Fenster, um einen Angriff zu bemerken und zu restoren</li>
  <li>K10 verlängert die Locks selbst (Refresh ≤ 2 Tage, + bis 20 Tage Puffer) → Profile darf nicht gelöscht werden, Kapazität einplanen</li>
  <li>Bucket mit Default-Retention: <code>protectionPeriod</code> &lt; Default-Retention − 20 Tage, sonst Konflikt</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (usage/immutable, usage/configuration, api/profiles,
install/aws/aws_permissions):
- Bucket muss existieren, erreichbar sein, Region muss passen, Object Lock aktiv (bei manchen S3-kompatiblen
  Systemen nur beim Anlegen möglich). Doku-Beispiel nutzt `mc mb --with-lock`; AWS CLI analog
  (create-bucket --object-lock-enabled-for-bucket, get-object-lock-configuration – Standard-AWS-CLI).
- spec.locationSpec.objectStore.protectionPeriod (Go-Duration; Doku-Beispiele 240h, 720h0m0s, 2160h0m0s).
  API-Kommentar: "Must be shorter than the bucket default retention period minus 20 days."
- Protection Period 1–90 Tage, Granularität Tage. Erhöhen wirkt erst beim nächsten Refresh (startet binnen 2 Tagen).
- Background-Service refresht retain-until spätestens alle 2 Tage, nur auf dem Cluster, der exportiert hat
  (importierte Restore Points werden NICHT verlängert). Puffer bis 20 Tage auf retain-until (Implementierungsdetail,
  nicht in die Protection Period einrechnen). Dafür muss ein gültiges Profile auf den Bucket bestehen bleiben.
- IAM: genau die 7 Zusatz-Actions der Folie (zusätzlich zu den normalen S3-Rechten:
  PutObject, GetObject, ListBucket, DeleteObject, GetBucketLocation, Bucket-Policy-Actions).
- UI: "Enable Immutable Backups" + "Validate Bucket" – Validierung muss bestehen, sonst kein Speichern.
- Restore: Point-in-Time = kurz nach Export (innerhalb Protection Period) bzw. eine Protection Period vor Restore-Start.
- Generic Storage Backup und Shareable Volume Backup ignorieren die Protection Period.

⚠️ prüfen: Retention-Mode (GOVERNANCE/COMPLIANCE) – die Doku nennt ihn nicht → beim Kunden per
get-object-retention ablesen (Stichprobe Folie "Grenzen").
⚠️ prüfen: ODF – Ceph RGW unterstützt S3 Object Lock; MCG/NooBaa nur eingeschränkt → mit Kunden-ODF-Version prüfen.

Hintergrund: AWS erlaubt seit 2023 auch das Aktivieren von Object Lock auf bestehenden Buckets
(put-object-lock-configuration); MinIO und viele On-Prem-Systeme nur beim Anlegen.
Bei S3 ohne eigene Region (MinIO, RGW): Doku sagt region "" übergeben, falls der Anbieter keine Region kennt;
viele Setups nutzen trotzdem us-east-1.
-->
