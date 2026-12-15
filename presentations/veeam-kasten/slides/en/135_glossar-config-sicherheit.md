---
layout: default
num: 'Glossary · Security & pods'
meta: 'Appendix · Glossary'
---

<div class="page-label">Glossary · Security &amp; pods</div>

# Who may do what, as <span class="accent">whom</span><span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Term</th><th style="width: 44%">Meaning</th><th style="width: 32%">Example</th></tr></thead>
  <tbody>
    <tr><td class="g-term">StorageSecurityContext<small>config.kio · ns kasten-io</small></td><td>UID/GID that K10 pods use to access storage (e.g. NFS with fixed ownership)</td><td class="g-ex"><code v-pre>security: { userId: 1000, groupId: 1000 }</code></td></tr>
    <tr><td class="g-term">StorageSecurityContextBinding<small>config.kio · ns kasten-io</small></td><td>Binds a StorageSecurityContext to a volume, StorageClass or provisioner</td><td class="g-ex"><code v-pre>subjects: [{ kind: StorageClass, name: nfs-csi }]</code></td></tr>
    <tr><td class="g-term">ActionPodSpec<small>config.kio · ns kasten-io</small></td><td>Resources and env vars for an action's short-lived pods – <i>not in the API docs</i></td><td class="g-ex"><code v-pre>options: [{ podType: …, resources: … }]</code></td></tr>
    <tr><td class="g-term">ActionPodSpecBinding<small>config.kio · ns kasten-io</small></td><td>Binds an ActionPodSpec – <i>not in the API docs</i></td><td class="g-ex"><code v-pre>actionPodSpecRef: { name: big-exports, … }</code></td></tr>
    <tr><td class="g-term">AuditConfig<small>config.kio · ns kasten-io</small></td><td>Also writes K10 audit logs to a Location Profile</td><td class="g-ex"><code v-pre>spec: { profile: { name: s3, namespace: kasten-io } }</code></td></tr>
    <tr><td class="g-term">Passkey<small>vault.kio · cluster</small></td><td>Protects K10's master key: passphrase Secret, AWS KMS, Vault transit or Azure Key Vault</td><td class="g-ex"><code v-pre>kubectl get passkeys.vault.kio.kasten.io</code></td></tr>
  </tbody>
</table>

<!--
StorageSecurityContext(Binding): docs.kasten.io/latest/api/storagesecuritycontexts – only one binding per type per storage.
Fields via `kubectl explain`: security.userId/groupId/supplementalGroups; subjects[].kind/name/namespace.
ActionPodSpec(Binding): present in the cluster in 9.0.12 (schema: "ephemeral pod specs"; options[].podType/resources/envVars,
actionPodSpecRef), but not in the API docs – use only after checking with support. Names in the example are placeholders.
podType is a free string (CRD: minLength 1, no enum) – valid values not documented, ask support.
Passkey: docs.kasten.io/latest/operating/passkey – cluster-scoped, the last valid passkey cannot be deleted.
In the lab: one passkey k10MasterKey (VALID true). KDR recovery needs the passphrase/KMS access – keep it separate.
-->
