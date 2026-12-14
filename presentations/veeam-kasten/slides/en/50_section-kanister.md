---
layout: section
num: '05'
kicker: 'Topic 5'
meta: 'Kanister & Blueprints'
---

<h1 style="font-size: 76px; line-height: 1.05;">Kanister &amp; <span class="accent">Blueprints</span><span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
App-consistent snapshots via hooks, logical backups with kando, and where blueprints step into the flow.
</p>

<!--
Kanister = open-source framework (kanisterio/kanister), built into Kasten. Blueprint CRD: cr.kanister.io/v1alpha1.
Blueprints always live in the Kasten namespace. Assignment via annotation (here) or BlueprintBinding (topic 6).
Deprecation: the three built-in blueprints (K8ssandra, Crunchy PGO, RDS PostgreSQL) will be removed → migrate to
user-managed blueprints from the Kanister repo (kanister/how-tos/migrate-builtin-blueprints, KB4956).
-->
