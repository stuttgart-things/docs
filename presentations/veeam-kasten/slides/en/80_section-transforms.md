---
layout: section
num: '08'
kicker: 'Topic 8'
meta: 'Transforms'
---

<h1 style="font-size: 76px; line-height: 1.05;">Transforms<span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Rewrite resources on restore: StorageClass, registry, hostnames – reusable as a TransformSet.
</p>

<!--
Transforms = JSON-patch-like operations (RFC 6902) plus regex and path wildcards, applied to the manifests
from the restore point before they are created in the target. Used in: RestoreAction, RestoreClusterAction and
import policies (restoreParameters, topic 9). TransformSet = CRD config.kio.kasten.io → GitOps-ready.
-->
