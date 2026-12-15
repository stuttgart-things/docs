---
layout: default
num: '02 · Ransomware-Szenario'
meta: 'Thema 2 · Location Profiles & Immutability'
---

<div class="page-label">02 · Ransomware-Szenario</div>

# Der Angreifer kennt das <span class="accent">S3-Secret</span><span class="dot">.</span>

```mermaid
flowchart LR
  A["PVC<br/>verschlüsselt"] --> B["Namespace +<br/>Kasten gelöscht"] --> C["Bucket leeren<br/>mit Kasten-Credentials"]
  C -->|Object Lock · Compliance| X["AccessDenied<br/>Versionen gesperrt"]
  X --> N["Sauberer Cluster<br/>+ Kasten + Profile"] --> I["Import-Policy<br/>receiveString"] --> R["Restore aus<br/>Stand vor dem Angriff"]
```

<v-clicks>
<ul class="tips">
  <li>Object Lock beim <b>Anlegen</b> des Buckets aktivieren – nachträglich meist nicht möglich · Modus <code>COMPLIANCE</code>, nicht <code>GOVERNANCE</code></li>
  <li>Spät bemerkt → jüngste Backups sind schon verschlüsselt: Retention im S3 so lang, dass ein sauberer Stand übrig bleibt (Thema 4)</li>
  <li>S3 getrennt von Cluster und Virtualisierung betreiben, mit eigener Administration und eigenen Admin-Konten</li>
  <li>On-Prem mit Object Lock: NetApp StorageGRID · Dell ObjectScale/ECS · Pure FlashBlade · Cloudian · Scality · Ceph RGW · MinIO</li>
</ul>
</v-clicks>

<!--
Ablauf des Angriffs: Wer cluster-admin hat, liest auch das Secret des Location Profiles in kasten-io und
damit die S3-Credentials. Ohne Object Lock kann er Kasten löschen und den Bucket leeren – dann gibt es nichts mehr.
Mit Object Lock (Thema 2, vorige Folien): Objektversionen sind bis retain-until gesperrt; DeleteObjectVersion → AccessDenied.

Wiederanlauf: neuen, sauberen Cluster bauen (nicht den kompromittierten „putzen“), Kasten installieren,
Location Profile auf denselben Bucket (Read reicht), Import-Policy mit dem receiveString der Export-Policy (Thema 9)
→ Restore Points erscheinen → Restore eines Stands vor dem Angriff.
Voraussetzung: receiveString und Kasten-Passkey liegen außerhalb des Clusters (Tresor, Betriebshandbuch).

Docs 9.0.12 (usage/immutable): Kasten verlängert retain-until selbst (Hintergrunddienst, Prüfung mind. alle 2 Tage,
Sicherheitspuffer bis 20 Tage); das Profile muss dafür bestehen bleiben. protectionPeriod 1–90 Tage.
Compliance vs. Governance nennt die Doku nicht – Empfehlung COMPLIANCE ist eigene Ableitung: im Governance-Modus kann
ein Konto mit s3:BypassGovernanceRetention die Sperre aufheben (siehe Grenzen-Folie).

S3-Optionen on-prem (alle mit S3 Object Lock, Details je Produkt/Version prüfen):
NetApp StorageGRID (in Behörden verbreitet), Dell ObjectScale/ECS, Pure FlashBlade, Cloudian HyperStore, Scality RING/ARTESCA, Ceph RGW (ODF: RGW ja, MCG/NooBaa eingeschränkt).
MinIO: Community-Repository github.com/minio/minio seit 25.04.2026 archiviert („no longer maintained“), Community Edition
nur noch als Quellcode (AGPLv3), keine vorkompilierten Binaries/Images mehr; Nachfolger AIStor (Free/Enterprise).
→ ⚠️ prüfen: Lizenz/Support vor dem Einsatz klären, Community-MinIO nicht als Backup-Ziel für Produktion empfehlen.

Frage an die Runde: Welcher S3/Storage steht im Haus, kann er Object Lock (Compliance), wer administriert ihn?
-->
