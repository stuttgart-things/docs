---
layout: default
num: 'Glossary · Terms I'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · Terms I</div>

# Back up &amp; <span class="accent">retain</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Application</td><td>One app = one namespace; K10 discovers namespaces automatically</td><td class="g-ex"><code v-pre>key: k10.kasten.io/appNamespace</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">Backup / Snapshot</td><td>Local restore point: manifests + CSI snapshots, stays on the cluster's storage</td><td class="g-ex"><code v-pre>- action: backup</code></td><td class="ref" style="text-align: right">01 · 04</td></tr>
    <tr><td class="g-term">Export</td><td>Copy of a restore point to a Location Profile – only this protects against losing storage or cluster</td><td class="g-ex"><code v-pre>- action: export</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">Import</td><td>Make exported restore points known in another cluster</td><td class="g-ex"><code v-pre>- action: import</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">Retention</td><td>How many restore points to keep per tier (GFS); exports optionally with their own retention</td><td class="g-ex"><code v-pre>retention: { daily: 7, weekly: 4, monthly: 12 }</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">Immutability</td><td>S3 Object Lock + <code>protectionPeriod</code> in the profile; retain-until = period + up to 20 days buffer</td><td class="g-ex"><code v-pre>protectionPeriod: 240h</code></td><td class="ref" style="text-align: right">02</td></tr>
    <tr><td class="g-term">Transform</td><td>JSON patch operation on objects during restore: add · remove · replace · copy · move · test</td><td class="g-ex"><code v-pre>{ op: replace, path: /spec/storageClassName, value: fast }</code></td><td class="ref" style="text-align: right">08</td></tr>
  </tbody>
</table>

<!--
Terms, not kinds of their own (Application also exists as a read-only kind, see apps.kio).
Backup vs. export: a restore point without an export sits on the same storage as the app – lose the storage = lose both.
Immutability: protectionPeriod 1–90 days; K10 sets retain-until = protectionPeriod + buffer (up to 20 days) – ~21 days at 24h in the lab.
Transform ops per RFC 6902; reusable as a TransformSet.
Docs: docs.kasten.io/latest/api/policies, /api/profiles, /api/transformsets.
-->
