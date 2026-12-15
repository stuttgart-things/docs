---
layout: default
num: 'Glossary · actions.kio I'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · actions.kio I</div>

# Actions: run <span class="accent">once</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">RunAction<small>policy ns</small></td><td>Runs a policy now ("Run Once"); manual runs are not subject to retention</td><td class="g-ex"><code v-pre>subject: { kind: Policy, name: k10-test-backup, … }</code></td><td class="ref" style="text-align: right">S1</td></tr>
    <tr><td class="g-term">BackupAction<small>app ns</small></td><td>One-off backup of an app without a policy</td><td class="g-ex"><code v-pre>kubectl get backupactions.actions.kio.kasten.io -n shop</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">ExportAction<small>ns kasten-io</small></td><td>Exports an existing restore point to a Location Profile</td><td class="g-ex"><code v-pre>subject: { kind: RestorePoint, … }<br/>profile: { name: s3, … }</code></td><td class="ref" style="text-align: right">03</td></tr>
    <tr><td class="g-term">ImportAction<small>ns kasten-io</small></td><td>Reads exports via <code>receiveString</code> – in practice through an import policy</td><td class="g-ex"><code v-pre>- action: import</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">RestoreAction<small>target ns</small></td><td>Restores a restore point – whole, filtered, data-only, as a clone</td><td class="g-ex"><code v-pre>targetNamespace: shop<br/>overwriteExisting: true</code></td><td class="ref" style="text-align: right">07 · S2</td></tr>
    <tr><td class="g-term">BatchRestoreAction<small>ns kasten-io</small></td><td>Restores several namespaces at once (one RestoreAction each)</td><td class="g-ex"><code v-pre>subjects: [{ namespace: shop }, { namespace: crm }]</code></td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">CancelAction<small>action ns</small></td><td>Cancels a running action; not persisted – check the target's status</td><td class="g-ex"><code v-pre>subject: { kind: ExportAction, name: … }</code></td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
All actions.kio.kasten.io/v1alpha1, with generateName → `kubectl create -f`. Scope per api-resources: namespaced.
RunAction: in the policy's namespace (kasten-io). RestoreAction: in the target namespace (topic 07, S1–S4).
BatchRestoreAction: must live in the Kasten namespace; creates RestoreActions labelled k10.kasten.io/batchRestoreActionName.
ImportAction: used only through import policies in the lab (topic 09). The comment in the example is explanation, not a field.
ImportAction/ExportAction/CancelAction details from docs.kasten.io/latest/api/actions (long page, partly read as a summary).
⚠️ verify: can an ImportAction be created directly (without a policy)?
-->
