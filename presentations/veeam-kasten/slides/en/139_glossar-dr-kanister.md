---
layout: default
num: 'Glossary · DR, reports, Kanister'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · DR, reports, Kanister</div>

# Rescue K10, report, <span class="accent">extend</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 42%">Meaning</th><th style="width: 28%">Example</th><th style="width: 6%; text-align: right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="g-term">KastenDRReview<small>dr.kio · ns kasten-io</small></td><td>Lists the KDR restore points of a source cluster from a profile; one instance only</td><td class="g-ex"><code v-pre>sourceClusterInfo: { profileName: …, sourceClusterID: … }</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">KastenDRRestore<small>dr.kio · ns kasten-io</small></td><td>Restores K10 itself (catalog, policies, profiles); without <code>pointInTime</code> the latest state</td><td class="g-ex"><code v-pre>skipResources: "secrets"</code></td><td class="ref" style="text-align: right">09</td></tr>
    <tr><td class="g-term">Report<small>reporting.kio · ns kasten-io</small></td><td>Snapshot of state and metrics over a time window</td><td class="g-ex"><code v-pre>kubectl get reports.reporting.kio.kasten.io -n kasten-io</code></td><td class="ref" style="text-align: right">10</td></tr>
    <tr><td class="g-term">Blueprint<small>cr.kanister.io · ns kasten-io</small></td><td>Kanister recipe: actions <code>backup</code> · <code>restore</code> · <code>delete</code> or hooks</td><td class="g-ex"><code v-pre>kanister.kasten.io/blueprint: postgres-logical-bp</code></td><td class="ref" style="text-align: right">05 · S3</td></tr>
    <tr><td class="g-term">ActionSet<small>cr.kanister.io · ns</small></td><td>Job for standalone Kanister; K10 drives Blueprints itself – do not create</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
    <tr><td class="g-term">Profile (Kanister)<small>cr.kanister.io · ns</small></td><td>Kanister's own storage target; in K10 the config.kio Profile applies</td><td class="g-ex">—</td><td class="ref" style="text-align: right"></td></tr>
  </tbody>
</table>

<!--
KastenDRReview/-Restore: docs.kasten.io/latest/api/dr; one instance each; delete after completion (topic 09).
sourceClusterInfo fields as on the topic 09 slide (KDR restore). pointInTime only with immutable profiles.
Report: developer preview (docs api/reports).
Blueprint: must live in the Kasten namespace; assigned via annotation (example) or BlueprintBinding.
ActionSet and Kanister profile: Kanister CRDs installed with K10; 0 instances in the lab. Mentioned only in passing in the K10 docs
(ActionSets may be created briefly internally).
-->
