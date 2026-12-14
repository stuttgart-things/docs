---
layout: default
num: '00 · Kubernetes vs. OpenShift'
meta: 'Orientation'
---

<div class="page-label">Orientation</div>

# What is different on <span class="accent">OpenShift</span><span class="dot">?</span>

<table class="mapping" style="margin-top: 28px;">
  <thead><tr><th>Aspect</th><th>Kubernetes (generic)</th><th class="th-ocp">OpenShift</th><th style="text-align:right">Topic</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Installation</td><td class="col-k8s">Helm chart <code>kasten/k10</code></td><td class="col-ocp">Operator (OLM), CR <code>K10</code> = Helm values</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Dashboard</td><td class="col-k8s">Ingress / <code>port-forward</code></td><td class="col-ocp">Route (<code>route.enabled</code>) + console plugin</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Login</td><td class="col-k8s">Token · OIDC · Basic Auth</td><td class="col-ocp">OpenShift OAuth (via Dex)</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Pod Security</td><td class="col-k8s">Pod Security Admission</td><td class="col-ocp">Own SCC: Helm with <code>scc.create=true</code> (default <code>false</code>)</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Storage</td><td class="col-k8s">Install CSI driver + snapshot controller yourself</td><td class="col-ocp">ODF Ceph-RBD/CephFS, snapshot controller built in</td><td class="col-topic">01 · 03</td></tr>
    <tr><td class="col-aspect">Restore</td><td class="col-k8s">Ingress, Deployments, PVCs</td><td class="col-ocp">+ Routes, ImageStreams, DeploymentConfigs</td><td class="col-topic">07 · 08</td></tr>
    <tr><td class="col-aspect">Monitoring</td><td class="col-k8s">K10's own Prometheus</td><td class="col-ocp">+ Cluster Monitoring / User Workload Monitoring</td><td class="col-topic">10</td></tr>
  </tbody>
</table>

<!--
Guideline for the deck: Kasten itself behaves identically on OpenShift – the differences lie
almost exclusively in installation/access, security model, storage stack and OpenShift-specific resources.

Verified (operator bundle 9.0.12): the operator is Helm-based (project_layout helm.sdk.operatorframework.io/v1),
route fields route.enabled / route.host / route.tls.enabled, console plugin "veeam-kasten-console-plugin",
ClusterPermissions on security.openshift.io/securitycontextconstraints.

OpenShift ships the CSI snapshot controller via the Cluster Storage Operator; on vanilla K8s
the external-snapshotter CRDs + controller must be installed separately.

DeploymentConfigs are deprecated since OCP 4.14 – check whether the customer still uses them.
Verified (chart 9.0.12): OpenShift login goes through Dex (ConfigMap k10-dex, connector type openshift); the SCC comes from templates/k10-scc.yaml and is only created with scc.create=true (default false, checked via helm template).
Integration with OpenShift monitoring: official ServiceMonitor + PrometheusRules from docs.kasten.io – topic 10.
-->
