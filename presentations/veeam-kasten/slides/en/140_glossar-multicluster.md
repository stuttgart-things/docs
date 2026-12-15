---
layout: default
num: 'Glossary · Multi-cluster'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · Multi-cluster</div>

# One primary, many <span class="accent">secondaries</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 44%">Meaning</th><th style="width: 32%">Example</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Cluster<small>dist.kio · ns kasten-io-mc</small></td><td>A cluster in the group: primary or secondary, API server and K10 endpoint</td><td class="g-ex"><code v-pre>spec: { primary: false, secret: … }</code></td></tr>
    <tr><td class="g-term">Bootstrap<small>dist.kio · ns kasten-io-mc</small></td><td>Sets up primary and secondaries (join) – created during setup</td><td class="g-ex"><code v-pre>spec: { clusters: { … } }</code></td></tr>
    <tr><td class="g-term">Distribution<small>dist.kio · ns kasten-io-mc</small></td><td>Distributes policies, profiles etc. from the primary to selected clusters</td><td class="g-ex"><code v-pre>sources: [{ kind: Policy, … }]<br/>clusters: [{ name: … }]</code></td></tr>
    <tr><td class="g-term">K10ClusterRole<small>auth.kio · ns kasten-io-mc</small></td><td>Role across clusters: predefined <code>k10-multi-cluster-admin</code> · <code>-basic</code> · <code>-config-view</code></td><td class="g-ex"><code v-pre>kubectl get k10clusterroles.auth.kio.kasten.io -n kasten-io-mc</code></td></tr>
    <tr><td class="g-term">K10ClusterRoleBinding<small>auth.kio · ns kasten-io-mc</small></td><td>Binds users/groups to a K10ClusterRole for named clusters or by selector</td><td class="g-ex"><code v-pre>k10ClusterRole: k10-multi-cluster-admin</code></td></tr>
  </tbody>
</table>

<!--
Multi-cluster manager: its own namespace kasten-io-mc on the primary.
Distribution: docs.kasten.io/latest/multicluster/reference/api_distribution (sources, clusters).
K10ClusterRoleBinding: docs.kasten.io/latest/multicluster/reference/rbac (k10ClusterRole, subjects, clusters).
Cluster, Bootstrap, K10ClusterRole as CRDs: fields only via kubectl explain (Cluster: apiserver, k10, primary, secret;
Bootstrap: clusters; K10ClusterRole: clusterRole, group, rules) – not described individually in the API docs.
Regular (single-cluster) RBAC: ClusterRoles k10-admin, k10-basic, k10-config-view – not CRDs (docs access/rbac).
Names in the examples are placeholders.
-->
