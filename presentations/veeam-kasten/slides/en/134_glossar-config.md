---
layout: default
num: 'Glossary · config.kio'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · config.kio</div>

# Configuration – belongs in <span class="accent">git</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Policy<small>ns kasten-io</small></td><td>What, when, how long: selector, frequency, retention, actions (backup, export, import, report)</td><td class="g-ex"><code v-pre>frequency: '@daily'<br/>actions: [{ action: backup }]</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">PolicyPreset<small>ns kasten-io</small></td><td>Frequency, retention, export target set by the admin – teams only reference it</td><td class="g-ex"><code v-pre>presetRef: { name: gold, namespace: kasten-io }</code></td><td class="ref" style="text-align: right">04</td></tr>
    <tr><td class="g-term">Profile<small>ns kasten-io</small></td><td>Location Profile (export target) or Infrastructure Profile (provider access)</td><td class="g-ex"><code v-pre>kubectl get profiles.config.kio.kasten.io -n kasten-io</code></td><td class="ref" style="text-align: right">02</td></tr>
    <tr><td class="g-term">BlueprintBinding<small>ns kasten-io</small></td><td>Assigns a Blueprint to all matching workloads automatically – instead of an annotation</td><td class="g-ex"><code v-pre>blueprintRef: { name: mongo-hooks, namespace: kasten-io }</code></td><td class="ref" style="text-align: right">06</td></tr>
    <tr><td class="g-term">TransformSet<small>ns kasten-io</small></td><td>Named, reusable list of transforms for restores</td><td class="g-ex"><code v-pre>transforms:<br/>- transformSetRef: { name: migrate-to-dr, … }</code></td><td class="ref" style="text-align: right">08</td></tr>
  </tbody>
</table>

<!--
All in kasten-io (the install namespace). PolicyPreset: with presetRef, frequency, retention, backupWindow
and the export profile are forbidden in the policy (topic 04). Profile: the kubectl short form `profiles` is ambiguous
(cr.kanister.io has `profiles` too) – use full names.
Docs: docs.kasten.io/latest/api/policies, /api/policypresets, /api/profiles, /api/blueprintbindings, /api/transformsets.
-->
