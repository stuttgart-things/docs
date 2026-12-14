---
layout: default
num: 'Glossar · API-Gruppen'
meta: 'Anhang · Glossar'
---

<div class="page-label">Glossar · API-Gruppen</div>

# Elf API-Gruppen, <span class="accent">44</span> Kinds<span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr><th style="width: 24%">Begriff</th><th style="width: 44%">Bedeutung</th><th style="width: 32%">Kinds</th></tr></thead>
  <tbody>
    <tr><td class="g-term">config.kio</td><td>Was man selbst schreibt und ins Git legt: Policies, Profiles, Bindings, Transforms</td><td class="g-ex"><code v-pre>Policy · PolicyPreset · Profile · BlueprintBinding · TransformSet · AuditConfig · StorageSecurityContext(Binding) · ActionPodSpec(Binding)</code></td></tr>
    <tr><td class="g-term">actions.kio</td><td>Einmalige Vorgänge – der <code>status</code> ist das Ergebnis, nicht ins Git</td><td class="g-ex"><code v-pre>Run · Backup · Export · Import · Restore · BatchRestore · Cancel · Retire · Validate · Report · Upgrade · Stage · Backup-/RestoreCluster</code></td></tr>
    <tr><td class="g-term">apps.kio</td><td>Was K10 gesehen und gesichert hat</td><td class="g-ex"><code v-pre>Application · RestorePoint · RestorePointContent · ClusterRestorePoint</code></td></tr>
    <tr><td class="g-term">repositories · datamover</td><td>Wo die Daten liegen und wer sie bewegt</td><td class="g-ex"><code v-pre>StorageRepository · FileRecoverySession · RepositoryServer(Request)</code></td></tr>
    <tr><td class="g-term">dr · reporting · vault</td><td>K10 selbst wiederherstellen, berichten, Schlüssel schützen</td><td class="g-ex"><code v-pre>KastenDRReview · KastenDRRestore · Report · Passkey</code></td></tr>
    <tr><td class="g-term">dist · auth</td><td>Multi-Cluster: verteilen und berechtigen (Namespace <code>kasten-io-mc</code>)</td><td class="g-ex"><code v-pre>Distribution · Cluster · Bootstrap · K10ClusterRole · K10ClusterRoleBinding</code></td></tr>
    <tr><td class="g-term">cr.kanister.io</td><td>Kanister: anwendungskonsistente Aktionen</td><td class="g-ex"><code v-pre>Blueprint · ActionSet · Profile</code></td></tr>
  </tbody>
</table>

<!--
Alle Gruppen enden auf .kasten.io (außer cr.kanister.io) und laufen als v1alpha1.
Liste live aus `kubectl api-resources` eines K10-9.0.12-Clusters (Helm-Installation).
Volle Ressourcennamen verwenden, z. B. `kubectl get profiles.config.kio.kasten.io` –
`profiles` allein ist mehrdeutig (auch cr.kanister.io).
Faustregel GitOps: config.kio ins Git; actions.kio / apps.kio nie (Laufzeitobjekte).
-->
