---
layout: default
num: '04 · Zuständigkeiten'
meta: 'Thema 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Plattform vs. App-Team</div>

# Plattform stellt bereit, das Team <span class="accent">labelt</span><span class="dot">.</span>

<div style="display: grid; grid-template-columns: 1fr 230px; gap: 28px; align-items: center; margin-top: 14px;">
<div>
<div class="surface" style="padding: 16px 22px;">
<div class="eyebrow" style="font-size: 15px; margin-bottom: 10px;">App-Teams · setzen nur das Label</div>
<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;"><code>ns shop</code><br/><code>backup: hourly</code></div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;"><code>ns crm</code><br/><code>backup: daily</code></div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;"><code>ns db-team</code><br/><code>backup: hourly</code><br/>+ eigener Blueprint</div>
</div>
</div>
<div style="text-align: center; font-size: 17px; color: var(--fg-faint); margin: 6px 0;">↓ Label am Namespace ↓</div>
<div class="surface" style="padding: 16px 22px;">
<div class="eyebrow" style="font-size: 15px; margin-bottom: 10px;">Plattform · stellt bereit</div>
<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;">StorageClass +<br/>VolumeSnapshotClass</div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;">Kasten +<br/>Snapshot-Controller</div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;">Profile + Secret ·<br/>Policies je Service-Klasse</div>
</div>
</div>
</div>
<div style="text-align: center;">
<div style="font-size: 17px; color: var(--fg-faint); margin-bottom: 8px;">→ Export · immutable →</div>
<div class="surface-accent" style="padding: 26px 14px; font-size: 19px; line-height: 1.4;"><b>S3</b><br/>eigene Administration</div>
</div>
</div>

<v-clicks>
<ul class="tips">
  <li>Plattform: Kasten, Snapshot-CRDs/-Controller, VolumeSnapshotClass mit Annotation, S3-Secret + Profile, Standard-Policies als Service-Klassen inkl. Export &amp; Retention</li>
  <li>App-Team: setzt das Label – und verantwortet alles mit App-Wissen: Datenbanken, Blueprints, Restore-Prüfung</li>
</ul>
</v-clicks>

<!--
Service-Klassen = je eine Policy pro Label-Wert (oder PolicyPreset + Policy, vorige Folie), Selektor per Namespace-Label:
  selector:
    matchLabels: { backup: hourly }
Namespace-Labels sind in Policy-Selektoren nutzbar (Kasten matcht Labels des Namespace der App).
Im Testcluster geprüft (K10 9.0.12, 2026-12-15): matchLabels auf ein selbst gesetztes Namespace-Label wählt den Namespace aus. Achtung: ein Restore-Klon
übernimmt die Namespace-Labels der Quelle und fällt damit ebenfalls unter die Policy.

Abgrenzung:
- Plattform: Betrieb Kasten, Storage, Snapshot-Klassen, Location Profiles, Standard-Policies, Monitoring/Alerting,
  Kasten DR, Import-Vorbereitung (receiveString, Passkey im Tresor).
- App-Team: Label setzen, applikationskonsistente Sicherung (Blueprint/BlueprintBinding, Thema 5/6), Restore-Tests mit
  Datenprüfung (Thema 10), Restore im eigenen Namespace (RBAC: k10-basic / k10-ns-admin).
-->
