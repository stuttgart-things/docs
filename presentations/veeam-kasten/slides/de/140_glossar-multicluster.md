---
layout: default
num: 'Glossar · Multi-Cluster'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · Multi-Cluster</div>

# Ein Primary, viele <span class="accent">Secondaries</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 44%">Bedeutung</th><th style="width: 32%">Beispiel</th></tr></thead>
  <tbody>
    <tr><td class="g-term">Cluster<small>dist.kio · ns kasten-io-mc</small></td><td>Ein Cluster im Verbund: Primary oder Secondary, API-Server und K10-Endpunkt</td><td class="g-ex"><code v-pre>spec: { primary: false, secret: … }</code></td></tr>
    <tr><td class="g-term">Bootstrap<small>dist.kio · ns kasten-io-mc</small></td><td>Richtet Primary und Secondaries ein (Join) – wird beim Setup erzeugt</td><td class="g-ex"><code v-pre>spec: { clusters: { … } }</code></td></tr>
    <tr><td class="g-term">Distribution<small>dist.kio · ns kasten-io-mc</small></td><td>Verteilt Policies, Profiles &amp; Co. vom Primary auf ausgewählte Cluster</td><td class="g-ex"><code v-pre>sources: [{ kind: Policy, … }]<br/>clusters: [{ name: … }]</code></td></tr>
    <tr><td class="g-term">K10ClusterRole<small>auth.kio · ns kasten-io-mc</small></td><td>Rolle über alle Cluster: vordefiniert <code>k10-multi-cluster-admin</code> · <code>-basic</code> · <code>-config-view</code></td><td class="g-ex"><code v-pre>kubectl get k10clusterroles.auth.kio.kasten.io -n kasten-io-mc</code></td></tr>
    <tr><td class="g-term">K10ClusterRoleBinding<small>auth.kio · ns kasten-io-mc</small></td><td>Bindet Benutzer/Gruppen an eine K10ClusterRole für benannte Cluster oder per Selector</td><td class="g-ex"><code v-pre>k10ClusterRole: k10-multi-cluster-admin</code></td></tr>
  </tbody>
</table>

<!--
Multi-Cluster-Manager: eigener Namespace kasten-io-mc auf dem Primary.
Distribution: docs.kasten.io/latest/multicluster/reference/api_distribution (sources, clusters).
K10ClusterRoleBinding: docs.kasten.io/latest/multicluster/reference/rbac (k10ClusterRole, subjects, clusters).
Cluster, Bootstrap, K10ClusterRole als CRD: Felder nur per kubectl explain (Cluster: apiserver, k10, primary, secret;
Bootstrap: clusters; K10ClusterRole: clusterRole, group, rules) – in der API-Doku nicht einzeln beschrieben.
Normale (Single-Cluster) RBAC: ClusterRoles k10-admin, k10-basic, k10-config-view – keine CRDs (docs access/rbac).
Namen im Beispiel sind Platzhalter.
-->
