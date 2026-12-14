---
layout: default
num: 'S4 · Step by step'
meta: 'Topic 11 · Hands-on scenarios'
---

<div class="page-label">S4 · Step by step</div>

# Initialize, back up, <span class="accent">lose it</span>, bring it back<span class="dot">.</span>

````md magic-move
```bash
# 1 · Vault + Blueprint + policy, initialize – keys only into the Secret
kubectl apply -k .
kubectl -n k10-vault-test rollout status sts/vault

out=$(kubectl -n k10-vault-test exec vault-0 -- vault operator init -key-shares=1 -key-threshold=1)
KEY=$(echo "$out" | awk '/^Unseal Key 1:/ {print $4}')
TOKEN=$(echo "$out" | awk '/^Initial Root Token:/ {print $4}')
kubectl -n k10-vault-test create secret generic vault-keys \
  --from-literal=unseal-key="$KEY" --from-literal=root-token="$TOKEN"
kubectl -n k10-vault-test exec vault-0 -- vault operator unseal "$KEY"
unset out KEY
```

```bash
# 2 · Test data, then back up
v() { kubectl -n k10-vault-test exec -i vault-0 -- env VAULT_TOKEN="$TOKEN" vault "$@"; }
v secrets enable -path=secret kv-v2
v kv put secret/demo/app db-password=k10-vault-demo-1 api-key=abc123
echo 'path "secret/data/demo/*" { capabilities = ["read"] }' | v policy write demo-read -

kubectl create -f 05-runaction.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w          # → Complete
kubectl get volumesnapshots -n k10-vault-test                          # empty – the Blueprint replaces it
```

```bash
# 3 · Demo 1: secret + policy deleted, new secret afterwards → in-place restore
v kv metadata delete secret/demo/app
v policy delete demo-read
v kv put secret/demo/after-backup note=written-after-backup

export RESTORE_POINT=$(kubectl get restorepoints -n k10-vault-test -l '!k10.kasten.io/exportProfile' \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-vault-test -w  # → Complete

v kv list secret/demo          # app is back – after-backup is GONE
v policy list                  # demo-read is back
```

```bash
# 4 · Demo 2: namespace gone → restore from the export into an empty Vault
kubectl delete ns k10-vault-test && kubectl create namespace k10-vault-test
export RESTORE_POINT_CONTENT=$(kubectl get restorepointcontents \
  -l k10.kasten.io/appName=k10-vault-test,k10.kasten.io/exportProfile=s3 \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 07-restorepoint-from-content.yaml | kubectl create -f -
export RESTORE_POINT=before-delete
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-vault-test -w  # → Complete (~2 min)

kubectl -n k10-vault-test logs vault-0 | grep -E "not initialized|applying snapshot|unsealed"
v kv get -field=db-password secret/demo/app                            # k10-vault-demo-1
```
````

<v-clicks>
<ul class="tips">
  <li>A Raft restore resets the <b>whole</b> Vault – everything written after the backup is gone</li>
  <li>The original root token from step 1 works again after demo 2 – keep <code>$TOKEN</code> in the shell</li>
</ul>
</v-clicks>

<!--
Tested in the lab (K10 9.0.12, Vault 2.2.2). Both demos Complete.
Manifests: showcase repo kasten/vault-raft-blueprint (kustomization = 01–04: namespace, Vault, Blueprint, policy).

Step 1: do not show the init output, keep the keys out of git; only Secret vault-keys (the Blueprint reads it).
Step 2 (repo): also secret/demo/team; the Kanister artifact can be checked via /details as in S3 → "vaultSnapshot".
Demo 1: the local restore point is enough – this is the restore of a database, not of a single key.
Demo 2 expected log lines in vault-0:
  seal configuration missing, not initialized   ← new, empty PVC
  security barrier initialized                  ← throw-away init by the Blueprint
  applying snapshot                             ← raft snapshot restore -force
  vault is unsealed                             ← with the ORIGINAL key
Also: v token lookup | grep display_name → root (the original token is valid again).

Cleanup: kubectl delete ns k10-vault-test; kubectl delete -f 04-policy.yaml -f 03-blueprint.yaml
-->
