---
layout: default
num: '07 · Restore pitfalls'
meta: 'Topic 7 · Restore'
---

<div class="page-label">07 · Restore into a new namespace</div>

# Restore next to it – mind the <span class="accent">pitfalls</span><span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:30%">Situation</th><th>What happens / what to do</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Restore to <code>shop-restore</code></td><td>RestoreAction in the <b>target</b> namespace – Kasten creates it and <b>copies the namespace labels</b> (policy selectors match there too); the RestorePoint stays in the source</td></tr>
    <tr><td class="col-aspect">Fixed names &amp; addresses</td><td>Ingress hostname, route, LoadBalancer IP, external DB URL collide with the original → change via transform (Topic 8) or filter out</td></tr>
    <tr><td class="col-aspect">Source namespace deleted</td><td>RestorePoints gone, <b>RestorePointContent stays</b> → create the namespace, create a RestorePoint from the content</td></tr>
    <tr><td class="col-aspect">Kasten / cluster gone</td><td>Only the export in the Location Profile counts → import (Topic 9)</td></tr>
  </tbody>
</table>

```yaml
apiVersion: apps.kio.kasten.io/v1alpha1
kind: RestorePoint
metadata: { name: shop-before-delete, namespace: shop }    # namespace recreated
spec:
  restorePointContentRef: { name: shop-scheduled-qtkpwv58rd }
```

<!--
Docs 9.0.12 (api/actions, api/restorepoints):
- RestoreAction: metadata.namespace = "The target namespace where the application is being restored";
  spec.targetNamespace is still shown in the docs but commented as to be removed → set both to the same value.
  spec.subject { kind: RestorePoint, name, namespace } – the RestorePoint stays in the source namespace.
- Deleted namespace, verbatim: "the RestorePoints associated with the application are no longer available, but the
  corresponding RestorePointContent resources remain available." Create the RestorePoint manually with
  spec.restorePointContentRef.name (scenario S2). The docs do not describe RestorePoints reappearing automatically
  after the namespace is recreated. Dashboard: Applications → filter "Removed".
  Find RPC names: kubectl get restorepointcontents.apps.kio.kasten.io -l k10.kasten.io/appNamespace=shop
- Collisions: restoring into another namespace does not change hostnames. Two Ingresses with the same host → rejected or
  traffic split, depending on the ingress controller. Typical candidates: Ingress/Route hosts, LoadBalancer services
  with fixed IPs, CronJobs writing externally, credentials/URLs pointing to production backends.
- Kasten or cluster gone: catalog gone → only the Kopia repository in the profile (export) and the receiveString help.
-->
