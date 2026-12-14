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
      protectionPeriod: 240h                # 10 Tage unveränderbar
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
  <li>Object Lock lässt sich bei vielen S3-kompatiblen Systemen nicht nachträglich einschalten → neuen Bucket anlegen</li>
  <li><code>protectionPeriod</code> ≠ Policy-Retention: retirte Restore Points belegen Speicher, bis der Lock abläuft</li>
  <li>Zusätzliche IAM-Rechte für Versionen &amp; Retention – fehlen sie, scheitert die Profile-Validierung</li>
</ul>
</v-clicks>

<!--
Verifiziert:
- spec.locationSpec.objectStore.protectionPeriod (Go-Duration, z. B. 240h): Profile-Beispiel und Tooling von
  Michael Courcy (Kasten/Veeam), michaelcourcy/kasten-on-eks + kasten-mcp ("its presence is how we tell an immutable
  profile from a mutable one"). Die IAM-Action-Liste stammt aus derselben Anleitung.
- AWS CLI: create-bucket --object-lock-enabled-for-bucket, get-object-lock-configuration (Standard-AWS-CLI).

⚠️ prüfen gegen https://docs.kasten.io/latest/usage/immutable.html :
- Minimale Protection Period und ob K10 eine Default-Retention am Bucket voraussetzt oder ablehnt.
- Welcher Retention-Mode (GOVERNANCE/COMPLIANCE) von K10 gesetzt wird.
- K10 verlängert die Retention der noch referenzierten Objekte periodisch (Refresh) → effektive Sperrzeit kann
  über protectionPeriod liegen; Kapazitätsplanung entsprechend (Doku nennt einen Puffer).
- Vollständige IAM-Policy aus der Doku übernehmen (die Folie zeigt nur die Object-Lock-relevanten Actions).

Hintergrund: AWS erlaubt seit 2023 auch das Aktivieren von Object Lock auf bestehenden Buckets
(put-object-lock-configuration); MinIO und viele On-Prem-Systeme nur beim Anlegen.
Ceph RGW unterstützt S3 Object Lock; ⚠️ prüfen für ODF/MCG (NooBaa) – Object-Lock-Support dort eingeschränkt.

Bei S3 ohne eigene Region (MinIO, RGW): region trotzdem setzen (z. B. us-east-1), viele Clients erwarten einen Wert.
-->
