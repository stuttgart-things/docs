---
layout: default
num: 'Glossary · API groups'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · API groups</div>

# Eleven API groups, <span class="accent">44</span> kinds<span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 44%">Meaning</th><th style="width: 32%">Kinds</th></tr></thead>
  <tbody>
    <tr><td class="g-term">config.kio</td><td>What you write yourself and keep in git: policies, profiles, bindings, transforms</td><td class="g-ex"><code v-pre>Policy · PolicyPreset · Profile · BlueprintBinding · TransformSet · AuditConfig · StorageSecurityContext(Binding) · ActionPodSpec(Binding)</code></td></tr>
    <tr><td class="g-term">actions.kio</td><td>One-off operations – the <code>status</code> is the result, not for git</td><td class="g-ex"><code v-pre>Run · Backup · Export · Import · Restore · BatchRestore · Cancel · Retire · Validate · Report · Upgrade · Stage · Backup-/RestoreCluster</code></td></tr>
    <tr><td class="g-term">apps.kio</td><td>What K10 has seen and backed up</td><td class="g-ex"><code v-pre>Application · RestorePoint · RestorePointContent · ClusterRestorePoint</code></td></tr>
    <tr><td class="g-term">repositories · datamover</td><td>Where the data lives and what moves it</td><td class="g-ex"><code v-pre>StorageRepository · FileRecoverySession · RepositoryServer(Request)</code></td></tr>
    <tr><td class="g-term">dr · reporting · vault</td><td>Recover K10 itself, report, protect the keys</td><td class="g-ex"><code v-pre>KastenDRReview · KastenDRRestore · Report · Passkey</code></td></tr>
    <tr><td class="g-term">dist · auth</td><td>Multi-cluster: distribute and authorize (namespace <code>kasten-io-mc</code>)</td><td class="g-ex"><code v-pre>Distribution · Cluster · Bootstrap · K10ClusterRole · K10ClusterRoleBinding</code></td></tr>
    <tr><td class="g-term">cr.kanister.io</td><td>Kanister: application-consistent actions</td><td class="g-ex"><code v-pre>Blueprint · ActionSet · Profile</code></td></tr>
  </tbody>
</table>

<!--
All groups end in .kasten.io (except cr.kanister.io) and are served as v1alpha1.
List taken live from `kubectl api-resources` on a K10 9.0.12 cluster (Helm install).
Use full resource names, e.g. `kubectl get profiles.config.kio.kasten.io` –
`profiles` alone is ambiguous (also cr.kanister.io).
GitOps rule of thumb: config.kio into git; actions.kio / apps.kio never (runtime objects).
-->
