---
layout: default
num: '00 · Kubernetes vs. OpenShift'
meta: 'Orientierung'
---

<div class="page-label">Orientierung</div>

# Was ist auf <span class="accent">OpenShift</span> anders<span class="dot">?</span>

<table class="mapping" style="margin-top: 28px;">
  <thead><tr><th>Aspekt</th><th>Kubernetes (generisch)</th><th class="th-ocp">OpenShift</th><th style="text-align:right">Thema</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Installation</td><td class="col-k8s">Helm-Chart <code>kasten/k10</code></td><td class="col-ocp">Operator (OLM), CR <code>K10</code> = Helm-Values</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Dashboard</td><td class="col-k8s">Ingress / <code>port-forward</code></td><td class="col-ocp">Route (<code>route.enabled</code>) + Console-Plugin</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Login</td><td class="col-k8s">Token · OIDC · Basic Auth</td><td class="col-ocp">OpenShift OAuth (über Dex)</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Pod Security</td><td class="col-k8s">Pod Security Admission</td><td class="col-ocp">Eigene SCC: Helm mit <code>scc.create=true</code> (Default <code>false</code>)</td><td class="col-topic">01</td></tr>
    <tr><td class="col-aspect">Storage</td><td class="col-k8s">CSI-Treiber + Snapshot-Controller selbst installieren</td><td class="col-ocp">ODF Ceph-RBD/CephFS, Snapshot-Controller ab Werk</td><td class="col-topic">01 · 03</td></tr>
    <tr><td class="col-aspect">Restore</td><td class="col-k8s">Ingress, Deployments, PVCs</td><td class="col-ocp">+ Routes, ImageStreams, DeploymentConfigs</td><td class="col-topic">07 · 08</td></tr>
    <tr><td class="col-aspect">Monitoring</td><td class="col-k8s">K10-eigenes Prometheus</td><td class="col-ocp">+ Cluster Monitoring / User Workload Monitoring</td><td class="col-topic">10</td></tr>
  </tbody>
</table>

<!--
Leitfaden für das Deck: Kasten selbst verhält sich auf OpenShift identisch – die Unterschiede liegen
fast ausschließlich in Installation/Zugang, Security-Modell, Storage-Stack und OpenShift-eigenen Ressourcen.

Verifiziert (Operator-Bundle 9.0.12): Operator ist Helm-basiert (project_layout helm.sdk.operatorframework.io/v1),
Route-Felder route.enabled / route.host / route.tls.enabled, Console-Plugin "veeam-kasten-console-plugin",
ClusterPermissions auf security.openshift.io/securitycontextconstraints.

OpenShift bringt den CSI-Snapshot-Controller über den Cluster Storage Operator mit; auf Vanilla-K8s
müssen external-snapshotter-CRDs + Controller separat installiert werden.

DeploymentConfigs sind seit OCP 4.14 deprecated – beim Kunden prüfen, ob noch im Einsatz.
Verifiziert (Chart 9.0.12): OpenShift-Login läuft über Dex (ConfigMap k10-dex, Connector type openshift); SCC kommt aus templates/k10-scc.yaml und wird nur mit scc.create=true angelegt (Default false, per helm template geprüft).
Integration in OpenShift-Monitoring: offizieller ServiceMonitor + PrometheusRules von docs.kasten.io – Thema 10.
-->
