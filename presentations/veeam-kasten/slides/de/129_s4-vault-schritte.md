---
layout: default
num: 'S4 · Schritt für Schritt'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S4 · Schritt für Schritt</div>

# Initialisieren, sichern, <span class="accent">verlieren</span>, zurück<span class="dot">.</span>

````md magic-move
```bash
# 1 · Vault + Blueprint + Policy, initialisieren – Keys nur ins Secret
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
# 2 · Testdaten, dann sichern
v() { kubectl -n k10-vault-test exec -i vault-0 -- env VAULT_TOKEN="$TOKEN" vault "$@"; }
v secrets enable -path=secret kv-v2
v kv put secret/demo/app db-password=k10-vault-demo-1 api-key=abc123
echo 'path "secret/data/demo/*" { capabilities = ["read"] }' | v policy write demo-read -

kubectl create -f 05-runaction.yaml
kubectl get runactions.actions.kio.kasten.io -n kasten-io -w          # → Complete
kubectl get volumesnapshots -n k10-vault-test                          # leer – Blueprint ersetzt ihn
```

```bash
# 3 · Demo 1: Secret + Policy gelöscht, neues Secret danach → In-place-Restore
v kv metadata delete secret/demo/app
v policy delete demo-read
v kv put secret/demo/after-backup note=written-after-backup

export RESTORE_POINT=$(kubectl get restorepoints -n k10-vault-test -l '!k10.kasten.io/exportProfile' \
  --sort-by=.metadata.creationTimestamp -o jsonpath='{.items[-1].metadata.name}')
envsubst < 06-restoreaction.yaml | kubectl create -f -
kubectl get restoreactions.actions.kio.kasten.io -n k10-vault-test -w  # → Complete

v kv list secret/demo          # app ist zurück – after-backup ist WEG
v policy list                  # demo-read ist zurück
```

```bash
# 4 · Demo 2: Namespace weg → Restore aus dem Export in ein leeres Vault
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
  <li>Ein Raft-Restore setzt das <b>ganze</b> Vault zurück – alles nach dem Backup Geschriebene ist weg</li>
  <li>Der Original-Root-Token aus Schritt 1 funktioniert nach Demo 2 wieder – <code>$TOKEN</code> in der Shell behalten</li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12, Vault 2.2.2). Beide Demos Complete.
Manifeste: showcase-Repo kasten/vault-raft-blueprint (kustomization = 01–04: Namespace, Vault, Blueprint, Policy).

Schritt 1: Init-Ausgabe nicht anzeigen, Keys nicht ins Git; nur Secret vault-keys (Blueprint liest es).
Schritt 2 (Repo): zusätzlich secret/demo/team; Kanister-Artefakt per /details prüfbar wie bei S3 → "vaultSnapshot".
Demo 1: Restore Point lokal genügt – das ist die Restore einer Datenbank, nicht eines einzelnen Keys.
Demo 2 erwartete Log-Zeilen in vault-0:
  seal configuration missing, not initialized   ← neuer, leerer PVC
  security barrier initialized                  ← Wegwerf-Init durch den Blueprint
  applying snapshot                             ← raft snapshot restore -force
  vault is unsealed                             ← mit dem ORIGINAL-Key
Zusätzlich: v token lookup | grep display_name → root (Original-Token gilt wieder).

Aufräumen: kubectl delete ns k10-vault-test; kubectl delete -f 04-policy.yaml -f 03-blueprint.yaml
-->
