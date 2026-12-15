---
layout: default
num: 'Glossar · Sicherheit & Pods'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · Sicherheit &amp; Pods</div>

# Wer darf was, als <span class="accent">wer</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 44%">Bedeutung</th><th style="width: 32%">Beispiel</th></tr></thead>
  <tbody>
    <tr><td class="g-term">StorageSecurityContext<small>config.kio · ns kasten-io</small></td><td>UID/GID, mit denen K10-Pods auf Storage zugreifen (z. B. NFS mit festen Rechten)</td><td class="g-ex"><code v-pre>security: { userId: 1000, groupId: 1000 }</code></td></tr>
    <tr><td class="g-term">StorageSecurityContextBinding<small>config.kio · ns kasten-io</small></td><td>Bindet einen StorageSecurityContext an Volume, StorageClass oder Provisioner</td><td class="g-ex"><code v-pre>subjects: [{ kind: StorageClass, name: nfs-csi }]</code></td></tr>
    <tr><td class="g-term">ActionPodSpec<small>config.kio · ns kasten-io</small></td><td>Ressourcen und Env-Variablen für die kurzlebigen Pods einer Action – <i>nicht in der API-Doku</i></td><td class="g-ex"><code v-pre>options: [{ podType: …, resources: … }]</code></td></tr>
    <tr><td class="g-term">ActionPodSpecBinding<small>config.kio · ns kasten-io</small></td><td>Bindet eine ActionPodSpec – <i>nicht in der API-Doku</i></td><td class="g-ex"><code v-pre>actionPodSpecRef: { name: big-exports, … }</code></td></tr>
    <tr><td class="g-term">AuditConfig<small>config.kio · ns kasten-io</small></td><td>Schreibt K10-Audit-Logs zusätzlich in ein Location Profile</td><td class="g-ex"><code v-pre>spec: { profile: { name: s3, namespace: kasten-io } }</code></td></tr>
    <tr><td class="g-term">Passkey<small>vault.kio · cluster</small></td><td>Schützt den Master-Key von K10: Passphrase-Secret, AWS KMS, Vault Transit oder Azure Key Vault</td><td class="g-ex"><code v-pre>kubectl get passkeys.vault.kio.kasten.io</code></td></tr>
  </tbody>
</table>

<!--
StorageSecurityContext(Binding): docs.kasten.io/latest/api/storagesecuritycontexts – pro Storage nur ein Binding je Typ.
Felder per `kubectl explain`: security.userId/groupId/supplementalGroups; subjects[].kind/name/namespace.
ActionPodSpec(Binding): in 9.0.12 im Cluster vorhanden (Schema: "ephemeral pod specs"; options[].podType/resources/envVars,
actionPodSpecRef), aber nicht in der API-Doku – nur mit Support-Rückfrage einsetzen. Namen im Beispiel sind Platzhalter.
podType ist ein freier String (CRD: minLength 1, keine Enum) – gültige Werte nicht dokumentiert, Support fragen.
Passkey: docs.kasten.io/latest/operating/passkey – cluster-scoped, der letzte gültige Passkey lässt sich nicht löschen.
Im Lab: ein Passkey k10MasterKey (VALID true). Für KDR-Recovery wird die Passphrase/der KMS-Zugang gebraucht – getrennt aufbewahren.
-->
