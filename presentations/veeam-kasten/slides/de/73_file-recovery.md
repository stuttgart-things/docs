---
layout: default
num: '07 · Einzelne Dateien'
meta: 'Thema 7 · Restore'
---

<div class="page-label">07 · Einzelne Dateien</div>

# Eine Datei, kein <span class="accent">Full Restore</span><span class="dot">.</span>

````md magic-move
```yaml
apiVersion: datamover.kio.kasten.io/v1alpha1
kind: FileRecoverySession
metadata: { name: frs-shop, namespace: shop }
spec:
  volumes:                           # nur exportierte Restore Points
  - { restorePointName: scheduled-qtkpwv58rd, pvcName: data-db-0 }
  - { restorePointName: scheduled-7xk2mfp9ab, pvcName: data-db-0 }   # 2. Stand zum Vergleichen
  transports:
    sftp:
      userPublicKey: "ssh-ed25519 AAAA… admin@laptop"
```

```bash
kubectl create -f frs-shop.yaml
kubectl get frs -n shop -w                              # Starting → Processing → Ready

SVC=$(kubectl get frs frs-shop -n shop -o jsonpath='{.status.transports.sftp.serviceName}')
kubectl port-forward -n kasten-io svc/$SVC 8222:2222 &

sftp -P 8222 root@localhost                             # read-only: /<restorepoint>/<pvc>/…
# sftp> get /scheduled-qtkpwv58rd/data-db-0/conf/app.yaml ./app.yaml

kubectl cp ./app.yaml shop/db-0:/data/conf/app.yaml     # zurück in den Pod (braucht tar)
kubectl delete frs frs-shop -n shop                     # wird nie automatisch gelöscht
```
````

<v-clicks>
<ul class="tips">
  <li>Nur Exporte: Filesystem-Mode oder Block-Mode mit ext4/xfs/ntfs, unverschlüsselt – alle RPs am selben Ziel</li>
  <li>Daten werden on-demand per FUSE geladen, nicht das ganze Volume – Session läuft nach <code>expiryTime</code> ab</li>
  <li>Der FRS-Pod in <code>kasten-io</code> läuft privilegiert (root, <code>SYS_ADMIN</code>, Host-<code>/dev</code>)</li>
</ul>
</v-clicks>

<!--
Verifiziert gegen docs.kasten.io 9.0.12 (api/filerecoverysessions, usage/restorefiles):
- FileRecoverySession datamover.kio.kasten.io/v1alpha1 im App-Namespace; spec.volumes[] {restorePointName, pvcName};
  mehrere RPs für dasselbe PVC = Änderungen vergleichen; spec.transports.sftp.userPublicKey (Pflicht, mind. ein Transport).
- Status: state Starting/Processing/Ready/Failed/Resetting; expiryTime; transports.sftp: endpoints, hostKeyFingerprint,
  hostKeySignature (known_hosts-Format), portNumber 2222, serviceName, serviceNamespace (kasten-io).
- Kurzname `frs` aus der Doku (`kubectl get frs -n app2 -w`).
- Staging-Host-Variante laut Doku: `kubectl port-forward -n kasten-io svc/FRS_SVC_NAME 8222:2222`, `sftp -P 8222 root@localhost`,
  `kubectl cp` (tar im Container nötig). Alternativen: SFTP-Client in einem App-Pod oder Sidecar-Pod (k10tools-Image hat
  einen eingebauten SFTP-Client; k10tools frs-Subcommand). Temporäre Pods sonst beim nächsten Backup mitgesichert.
- Baum: /<restorepoint>/<pvc>/ (bzw. /pN je Partition), read-only.
- Anforderungen: gleiche Location für alle RPs; Filesystem-Mode-Export oder Block-Mode mit unpartitioniertem ext4/xfs/ntfs
  oder GPT/MBR mit solchen Partitionen; Gast-Dateisystem nicht verschlüsselt.
- Pod: privileged (root) für FUSE/Loop-Devices, Host-/dev, SYS_ADMIN; Service + NetworkPolicy schützen SFTP.
- Limits per Helm: frs.maxMountsPerSession, frs.maxMountsPerNamespace, frs.maxSystemMounts, frs.sessionExpiryTimeInMinutes.
- RBAC: get/create/delete auf FileRecoverySession (datamover.kio.kasten.io) – in k10-admin und k10-basic enthalten.
  Port-Forward in kasten-io braucht zusätzlich pods/portforward-Rechte dort.
- Wichtig: App vor dem Ersetzen von Dateien quiescen – app-spezifisch.
- <Ocp /> ⚠️ prüfen: SCC für den privilegierten FRS-Pod – vermutlich von Kasten mitgebracht (scc.create), im Cluster testen.
- Restore-Point-Namen sind Beispiele.
-->
