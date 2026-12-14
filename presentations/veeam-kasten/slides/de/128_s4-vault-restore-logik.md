---
layout: default
num: 'S4 · Restore-Logik'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S4 · Restore-Logik</div>

# Restore in ein <span class="accent">leeres</span> Vault<span class="dot">.</span>

```mermaid
flowchart LR
  A["kando location pull<br/>→ /tmp/vault.snap"] --> B{"vault status<br/>initialisiert?"}
  B -->|nein · leerer PVC| C["init mit Wegwerf-Keys<br/>+ unseal"]
  B -->|ja · in-place| D["unseal mit<br/>Original-Key"]
  C --> E["warten auf<br/>Raft-Leader"]
  D --> E
  E --> F["raft snapshot<br/>restore -force"]
  F --> G["unseal mit<br/>Original-Key"]
  G --> H["Original-Root-Token<br/>funktioniert wieder"]
```

<v-clicks>
<ul class="tips">
  <li>Ein Raft-Snapshot lässt sich nur über die API eines initialisierten, entsiegelten Vault einspielen – daher der Wegwerf-Init</li>
  <li><code>restore -force</code> ersetzt <b>alles</b>, auch den Keyring: die Wegwerf-Keys sind danach ungültig</li>
  <li>Readiness-Probe mit <code>uninitcode=200&amp;sealedcode=200</code> – sonst wartet K10 ewig auf ein leeres Vault</li>
</ul>
</v-clicks>

<!--
Ablauf der Blueprint-Action restore (MultiContainerRun, zwei Container über FIFO in /tmp):
- background (kanister-tools): kando location pull --kopia-snapshot <Artefakt> > /tmp/data
- output (hashicorp/vault): /tmp/data → /tmp/vault.snap, dann:
  vault status → Initialized?
    false (neuer leerer PVC nach delete ns): vault operator init -key-shares=1 -key-threshold=1, unseal mit Wegwerf-Key,
          Token = Wegwerf-Root-Token
    true (in-place): unseal mit Original-Key falls sealed, Token = Original-Root-Token
  warten bis `vault operator raft list-peers` geht (Leader gewählt)
  vault operator raft snapshot restore -force /tmp/vault.snap
  unseal mit Original-Key (Keyring aus dem Snapshot)
  vault token lookup mit Original-Root-Token als Check

Original-Key und -Token kommen aus Secret vault-keys – K10 stellt das Secret zusammen mit dem Namespace wieder her,
BEVOR der Blueprint läuft.

Readiness-Probe: /v1/sys/health?uninitcode=200&sealedcode=200 – meldet ready auch uninitialisiert/sealed.
K10 wartet vor dem Blueprint, bis der Workload ready ist; mit der Standard-Probe käme ein leeres Vault nie dahin.

Mit Auto-Unseal (Produktion) entfallen die Unseal-Schritte; der Wegwerf-Init bleibt.
-->
