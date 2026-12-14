---
layout: default
num: '02 · Grenzen der Immutability'
meta: 'Thema 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Immutability · Grenzen</div>

# Was der Lock <span class="accent">schützt</span> – und was nicht<span class="dot">.</span>

<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 20px;">

<div class="surface-accent" style="padding: 24px 30px;">
<div class="eyebrow" style="font-size: 16px;">Geschützt</div>
<ul class="tips">
  <li>Backup-Daten im Bucket gegen Löschen/Überschreiben – auch durch kompromittierte K10- oder S3-Credentials</li>
  <li>Versehentliches Retire / Policy-Löschen: Daten bleiben bis Ablauf der Protection Period</li>
</ul>
</div>

<div class="surface" style="padding: 24px 30px;">
<div class="eyebrow" style="font-size: 16px; color: var(--ocp);">Nicht geschützt</div>
<ul class="tips">
  <li>K10-Catalog im Cluster: manuelles Retire „löscht“ Restore Points aus K10-Sicht → K10 DR ebenfalls immutable (Thema 9)</li>
  <li>Verlorener Passkey (Passphrase / KMS / Vault) → Daten unlesbar</li>
  <li>Retention im Mode <code>GOVERNANCE</code>: <code>s3:BypassGovernanceRetention</code> kann löschen</li>
</ul>
</div>

</div>

<div style="margin-top: 32px;">

```bash
# Stichprobe: Ist ein K10-Objekt tatsächlich gesperrt – und in welchem Mode?
aws s3api list-object-versions --bucket k10-immutable --max-items 1 --endpoint-url https://s3.example.internal
aws s3api get-object-retention --bucket k10-immutable --key <key> --version-id <id> --endpoint-url https://s3.example.internal
```

</div>

<!--
Botschaft: Immutability ist eine Eigenschaft des Buckets, nicht von K10. Sie schützt die exportierten Daten,
aber nicht die Fähigkeit, sie wiederzufinden (Catalog) oder zu entschlüsseln (Key).

- Ohne K10 DR (Thema 9) ist ein immutables Backup nach Cluster-Verlust nur mit Aufwand importierbar.
- Doku usage/immutable "Comprehensive Protection": Angreifer mit Cluster-Zugriff kann alle Restore Points retiren –
  aus K10-Sicht existieren sie dann nicht mehr. Abhilfe: DR-Policy auf ein immutables Profile, mindestens so häufig
  wie die häufigste immutable Policy; DR-Protection-Period ≥ längste Protection Period der App-Profile.
- Encryption (operating/passkey): Envelope Encryption – Passkeys (Passphrase, AWS KMS, HashiCorp Vault Transit,
  Azure Key Vault) schützen den Primary Key. Mind. ein gültiger Passkey nötig; Passphrase außerhalb des Clusters
  sichern, sie wird für DR gebraucht. Doku empfiehlt KMS/Vault statt Passphrase.
- GOVERNANCE vs. COMPLIANCE ist generisches S3-Verhalten. Die Kasten-Doku nennt den Mode nicht → ⚠️ prüfen;
  die Stichprobe auf der Folie zeigt es im Kundensystem direkt (Feld Retention.Mode).
- Organisatorisch: Bucket in separatem Account/Tenant, K10-Credentials ohne Admin-Rechte am Bucket,
  kein s3:BypassGovernanceRetention, kein s3:PutBucketObjectLockConfiguration für den K10-User
  (laut Doku braucht K10 nur GetBucketObjectLockConfiguration – verifiziert, install/aws/aws_permissions).
-->
