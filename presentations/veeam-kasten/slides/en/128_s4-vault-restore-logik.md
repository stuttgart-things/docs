---
layout: default
num: 'S4 · Restore logic'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S4 · Restore logic</div>

# Restore into an <span class="accent">empty</span> Vault<span class="dot">.</span>

```mermaid
flowchart LR
  A["kando location pull<br/>→ /tmp/vault.snap"] --> B{"vault status<br/>initialized?"}
  B -->|no · empty PVC| C["init with throw-away keys<br/>+ unseal"]
  B -->|yes · in place| D["unseal with<br/>original key"]
  C --> E["wait for<br/>Raft leader"]
  D --> E
  E --> F["raft snapshot<br/>restore -force"]
  F --> G["unseal with<br/>original key"]
  G --> H["original root token<br/>works again"]
```

<v-clicks>
<ul class="tips">
  <li>A Raft snapshot can only be restored through the API of an initialized, unsealed Vault – hence the throw-away init</li>
  <li><code>restore -force</code> replaces <b>everything</b>, the keyring too: the throw-away keys are void afterwards</li>
  <li>Readiness probe with <code>uninitcode=200&amp;sealedcode=200</code> – otherwise K10 waits forever for an empty Vault</li>
</ul>
</v-clicks>

<!--
Flow of the Blueprint action restore (MultiContainerRun, two containers via a FIFO in /tmp):
- background (kanister-tools): kando location pull --kopia-snapshot <artifact> > /tmp/data
- output (hashicorp/vault): /tmp/data → /tmp/vault.snap, then:
  vault status → Initialized?
    false (new empty PVC after delete ns): vault operator init -key-shares=1 -key-threshold=1, unseal with the throw-away key,
          token = throw-away root token
    true (in place): unseal with the original key if sealed, token = original root token
  wait until `vault operator raft list-peers` works (leader elected)
  vault operator raft snapshot restore -force /tmp/vault.snap
  unseal with the original key (keyring from the snapshot)
  vault token lookup with the original root token as a check

The original key and token come from Secret vault-keys – K10 restores the Secret together with the namespace
BEFORE the Blueprint runs.

Readiness probe: /v1/sys/health?uninitcode=200&sealedcode=200 – reports ready also while uninitialized/sealed.
K10 waits for the workload to be ready before the Blueprint; with the default probe an empty Vault would never get there.

With auto-unseal (production) the unseal steps go away; the throw-away init stays.
-->
