---
layout: section
num: '11'
kicker: 'Topic 11'
meta: 'Hands-on scenarios'
---

<h1 style="font-size: 76px; line-height: 1.05;">Hands-on: <span class="accent">step by step</span><span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Four tested scenarios: back up, break it, bring it back, verify – from plain YAML to a database.
</p>

<!--
Topics 01–10 are the reference. This part is about the concrete approach: every scenario
ran in the lab (K10 9.0.12, Helm, RKE2 + NFS CSI, export to MinIO/S3), each result "Complete"
and proven with a checksum or test data.

All manifests are numbered (01-…, 02-…) in the public repo:
github.com/stuttgart-things/platform-engineering-showcase/tree/main/kasten
The namespaces on the slides (k10-test, k10-granular-test, k10-pg-test, k10-vault-test) are the ones from the repo –
so slide and repo can be worked through side by side, 1:1.

Prerequisite for all four: Location Profile `s3` in status Success (topic 02).
-->
