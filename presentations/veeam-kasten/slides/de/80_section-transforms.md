---
layout: section
num: '08'
kicker: 'Thema 8'
meta: 'Transforms'
---

<h1 style="font-size: 76px; line-height: 1.05;">Transforms<span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Ressourcen beim Restore umschreiben: StorageClass, Registry, Hostnamen – wiederverwendbar als TransformSet.
</p>

<!--
Transforms = JSON-Patch-ähnliche Operationen (RFC 6902) plus Regex und Pfad-Wildcards, angewendet auf die Manifeste
aus dem Restore Point, bevor sie im Ziel angelegt werden. Einsatz: RestoreAction, RestoreClusterAction und
Import-Policies (restoreParameters, Thema 9). TransformSet = CRD config.kio.kasten.io → GitOps-fähig.
-->
