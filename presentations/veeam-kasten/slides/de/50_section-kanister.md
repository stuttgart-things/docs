---
layout: section
num: '05'
kicker: 'Thema 5'
meta: 'Kanister & Blueprints'
---

<h1 style="font-size: 76px; line-height: 1.05;">Kanister &amp; <span class="accent">Blueprints</span><span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
App-konsistente Snapshots per Hook, logische Backups mit kando, und wo Blueprints im Ablauf eingreifen.
</p>

<!--
Kanister = Open-Source-Framework (kanisterio/kanister), in Kasten eingebaut. Blueprint-CRD: cr.kanister.io/v1alpha1.
Blueprints liegen immer im Kasten-Namespace. Zuweisung per Annotation (hier) oder BlueprintBinding (Thema 6).
Deprecation: Die drei eingebauten Blueprints (K8ssandra, Crunchy PGO, RDS PostgreSQL) werden entfernt → auf
user-managed Blueprints aus dem Kanister-Repo migrieren (kanister/how-tos/migrate-builtin-blueprints, KB4956).
-->
