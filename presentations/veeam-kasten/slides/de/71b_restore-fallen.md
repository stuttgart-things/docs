---
layout: default
num: '07 · Restore-Fallen'
meta: 'Thema 7 · Restore'
---

<div class="page-label">07 · Restore in neuen Namespace</div>

# Daneben zurückholen – mit <span class="accent">Fallen</span><span class="dot">.</span>

<table class="mapping" style="margin-top: 16px;">
  <thead><tr><th style="width:30%">Situation</th><th>Was passiert / was tun</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">Restore nach <code>shop-restore</code></td><td>RestoreAction im <b>Ziel</b>-Namespace – Kasten legt ihn an und <b>kopiert die Namespace-Labels</b> (Policy-Selektor greift auch dort); RestorePoint bleibt in der Quelle</td></tr>
    <tr><td class="col-aspect">Feste Namen &amp; Adressen</td><td>Ingress-Hostname, Route, LoadBalancer-IP, externe DB-URL kollidieren mit dem Original → per Transform ändern (Thema 8) oder ausfiltern</td></tr>
    <tr><td class="col-aspect">Quell-Namespace gelöscht</td><td>RestorePoints weg, <b>RestorePointContent bleibt</b> → Namespace anlegen, RestorePoint aus dem Content erzeugen</td></tr>
    <tr><td class="col-aspect">Kasten / Cluster weg</td><td>Nur noch der Export im Location Profile zählt → Import (Thema 9)</td></tr>
  </tbody>
</table>

```yaml
apiVersion: apps.kio.kasten.io/v1alpha1
kind: RestorePoint
metadata: { name: shop-before-delete, namespace: shop }    # Namespace neu angelegt
spec:
  restorePointContentRef: { name: shop-scheduled-qtkpwv58rd }
```

<!--
Docs 9.0.12 (api/actions, api/restorepoints):
- RestoreAction: metadata.namespace = "The target namespace where the application is being restored";
  spec.targetNamespace wird in der Doku noch gezeigt, ist aber als künftig entfernt kommentiert → beides gleich setzen.
  spec.subject { kind: RestorePoint, name, namespace } – der RestorePoint bleibt im Quell-Namespace.
- Gelöschter Namespace, verbatim: "the RestorePoints associated with the application are no longer available, but the
  corresponding RestorePointContent resources remain available." RestorePoint manuell mit spec.restorePointContentRef.name
  anlegen (Szenario S2). Ein automatisches Wiederauftauchen nach dem Neuanlegen des Namespace beschreibt die Doku nicht.
  Dashboard: Applications → Filter „Removed“.
  RPC-Namen finden: kubectl get restorepointcontents.apps.kio.kasten.io -l k10.kasten.io/appNamespace=shop
- Kollisionen: Restore in einen anderen Namespace ändert keine Hostnamen. Zwei Ingresses mit gleichem Host → je nach
  Ingress-Controller abgelehnt oder Traffic-Split. Typische Kandidaten: Ingress/Route-Hosts, Services vom Typ LoadBalancer
  mit fester IP, Cronjobs, die extern schreiben, Credentials/URLs auf Produktions-Backends.
- Kasten oder Cluster weg: Katalog weg → nur das Kopia-Repository im Profile (Export) und der receiveString helfen.
-->
