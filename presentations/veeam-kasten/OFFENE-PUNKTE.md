# Offene Punkte (⚠️ prüfen)

Alle Snippets im Deck sind gegen die Doku zu Veeam Kasten 9.0.12 geprüft. Manche Punkte lassen sich aber nur im Kunden- oder Testcluster klären.

Die Liste sammelt alle Stellen, die in den Speaker Notes mit „⚠️ prüfen“ bzw. „⚠️ verify“ markiert sind. Sie steht in beiden Sprachen in den Notes. Folie = Nummer im gerenderten Deck, Datei liegt unter `slides/de|en/`.

## A. Beim Kunden klären (Umgebung / Versionen)

| Folie | Datei | Punkt | Wie prüfen |
|---|---|---|---|
| — | — | Versionen von Kasten, OpenShift, Argo CD und Flux sind unbekannt | `helm list -n kasten-io`, `oc version`, `flux version`, `argocd version` |
| 9 | `13_install-operator.md` | catalogSource des Operator-Pakets (certified-operators oder redhat-marketplace) | `oc get packagemanifests -n openshift-marketplace \| grep k10` |
| 11 | `15_csi-snapshots.md` | Namen der VolumeSnapshotClasses von ODF | `oc get volumesnapshotclass` |
| 17 | `22_object-lock.md` | Unterstützt die ODF-Version des Kunden S3 Object Lock (Ceph RGW ja, MCG/NooBaa nur eingeschränkt)? | ODF-Version und Backend des Buckets ermitteln |
| 17, 18 | `22_object-lock.md`, `23_immutability-grenzen.md` | Retention-Mode GOVERNANCE oder COMPLIANCE | Stichprobe mit `aws s3api get-object-retention` (Folie 15) |
| 25 | `33_ceph.md` | Unterstützt die ODF-Version `backingSnapshot` (CephFS, read-only, ohne Kopie)? | ODF-Release-Notes, Test-PVC |
| 34 | `45_gitops-flux.md` | Flux ≥ 2.5 für `healthCheckExprs` | `flux version` |
| 37 | `52_logische-backups.md` | Passender kanister-tools-Tag zur Kasten-Version | Kasten-Version, Tag im Kanister-Repo |
| 60 | `102_ocp-alerts.md` | Ist ACM/MCO im Einsatz? Ohne ACM reicht nach eigener Ableitung `alertmanager.enabled: true` im UWM | `oc get multiclusterobservability -A` |
| 70, 72 | `125_s3-postgres-ablauf.md`, `127_s4-vault-warum.md` | Wie betreibt der Kunde PostgreSQL und Vault (Image, Operator, Helm-Chart, Auto-Unseal)? Secret-Keys und Service-Namen im Blueprint hängen davon ab | `oc get pods -A -o jsonpath='{..image}' \| tr ' ' '\n' \| grep -E 'postgres\|vault' \| sort -u` |
| 5 | `10b_snapshot-kein-backup.md` | Wird überhaupt exportiert, oder entstehen nur lokale Snapshots (BackupActions)? | `kubectl get exportactions.actions.kio.kasten.io -A`, `kubectl get policies.config.kio.kasten.io -n kasten-io -o yaml \| grep -c 'action: export'` |
| 13 | `16b_nfs-ohne-snapshots.md` | Welcher Storage / CSI-Treiber, gibt es VolumeSnapshotClasses mit Kasten-Annotation, ist NFS im Einsatz (welcher Provisioner)? | `kubectl get sc,volumesnapshotclass -o wide`, `k10tools primer` |
| 19 | `23b_ransomware.md` | Welcher S3 steht zur Verfügung, kann er Object Lock im Compliance-Modus, wo läuft er, wer administriert ihn? | Rückfrage Storage-Team, `aws s3api get-object-lock-configuration` |
| 20 | `23c_veeam-repository.md` | Sind vSphere und Veeam Backup & Replication im Haus (Version, Hardened Repository)? | Rückfrage Backup-Team |
| 54 | `93b_gitops-dr-grundsatz.md` | GitOps im Einsatz (Flux oder Argo CD)? Wie werden Apps mit Datenbanken deployt (Helm, Operator)? | `flux version`, `kubectl get applications -A` |
| 63 | `104b_restore-tests.md` | Gibt es Monitoring/Alerting für Kasten und mindestens einen dokumentierten, getesteten Restore? | Rückfrage Betrieb |

## B. Im Test-/Kundencluster verifizieren (Kasten-Verhalten)

| Folie | Datei | Punkt | Wie prüfen |
|---|---|---|---|
| 16 | `21_location-profile.md` | OBC-Secret-Keys `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` und ConfigMap-Keys `BUCKET_NAME` / `BUCKET_HOST` / `BUCKET_PORT` | `oc get secret,cm <obc> -o yaml` |
| 22 | `31_export-mechanik.md` | In welchem Namespace laufen die temporären Export-PVCs und -Pods? | `kubectl get pvc,pod -A -w` während eines Exports |
| 32 | `43_policy-as-code.md` | Policy-CRD-Schema (preserve-unknown-fields?). Fehlt `exportParameters`, schlägt der CEL-Ausdruck fehl | VAP erst mit `[Warn]` ausrollen |
| 33 | `44_gitops-argocd.md` | Erlaubt `spec.resourceHealthChecks` im argocd-operator Wildcards im `kind`? | Mit `kind: "*"` testen, sonst je Kind eintragen |
| 40 | `61_binding-selektoren.md` | BlueprintBinding auf DeploymentConfigs (`apps.openshift.io`); DCs sind deprecated | Nur falls der Kunde noch DCs nutzt |
| 41 | `62_binding-operator.md` | Blueprint-Name in der PGO-Datei aus dem Kanister-Repo (`crunchy-pgo` ist ein Platzhalter) | Datei im Kanister-Repo öffnen |
| 43 | `71_restoreaction.md` | Muss der Ziel-Namespace vor der RestoreAction existieren? Per kubectl ja, das Dashboard legt ihn selbst an | Test-Restore |
| 46 | `73_file-recovery.md` | SCC für den privilegierten FRS-Pod (vermutlich über `scc.create`) | FileRecoverySession anlegen, Pod-Events prüfen |
| 48 | `81_transformset.md` | `subject` nur mit `group: apps`, ohne `resource` zulässig? | „Test operation“ im Dashboard |
| 48 | `81_transformset.md` | `replace` mit Wildcard-Pfad auf Container ohne Treffer | „Test operation“ im Dashboard |
| 53 | `93_export-import.md` | Bleibt der `receiveString` pro Export-Policy konstant? | Zwei ExportActions derselben Policy vergleichen |
| 58 | `101_metriken.md` | Label-Name `state` bei `compliance_count` (dokumentiert nur für `mc_compliance_count`) | `compliance_count` im Kasten-Prometheus abfragen |
| 61 | `103_reports.md` | Name der Report-Policy, die das Dashboard anlegt, und Validierung ohne `selector` | „Enable Reports“, dann `kubectl get policy -n kasten-io` |
| 61 | `103_reports.md` | Heißt der KDR-Abschnitt im Report wirklich `polices` (sic)? | `kubectl get report … -o yaml` |
| 68 | `123_s2-granular-filter.md` | CephFS hat ein verstecktes `.snap`-Verzeichnis: nimmt K10 es beim Filesystem-Export mit (im Lab scheiterte ein NAS-`.snapshot` beim Restore)? | Szenario S2 auf einem CephFS-PVC durchspielen |
| 70 | `125_s3-postgres-ablauf.md` | Startet das offizielle `postgres`-Image unter der SCC `restricted-v2` (zufällige UID)? | Szenario S3 im Testcluster, `oc describe pod pg-demo-0` |
| 72 | `127_s4-vault-warum.md` | Vault unter `restricted-v2` (`IPC_LOCK` / `disable_mlock`); mit dem Helm-Chart `global.openshift=true` | Szenario S4 im Testcluster, `oc describe pod vault-0` |
| 83 | `135_glossar-config-sicherheit.md` | ActionPodSpec / ActionPodSpecBinding: gültige `podType`-Werte und Support-Status (nicht in der API-Doku 9.0.12) | `kubectl explain actionpodspecs.config.kio.kasten.io.spec.options`, Rückfrage beim Veeam-Support |
| 84 | `136_glossar-actions-1.md` | Lässt sich eine ImportAction direkt anlegen, ohne Import-Policy? | Test-Import mit `receiveString` und `profile` |
| 13 | `16b_nfs-ohne-snapshots.md` | Policy mit gemischten PVCs (eines ohne VolumeSnapshotClass): schlägt die ganze BackupAction fehl oder nur das Volume? | Test-Policy auf Namespace mit NFS-PVC, BackupAction-Status lesen |
| 19 | `23b_ransomware.md` | MinIO Community: seit 04/2026 archiviert, nur Quellcode – Lizenz-/Supportlage (AIStor) vor Empfehlung klären | github.com/minio/minio, Veeam-Kompatibilitätsliste |
| 20 | `23c_veeam-repository.md` | VBR-Profile allein oder immer mit zweitem Profile (Doku widersprüchlich)? Support-Matrix der Provisioner für Block-Mode | Doku api/profiles vs. usage/protect, Test-Policy |
| 31 | `42b_plattform-vs-team.md` | Policy-Selektor `matchLabels` auf selbst gesetztes Namespace-Label (`backup: hourly`) | Test-Namespace labeln, Policy anlegen, Applications im Dashboard prüfen |
| 54 | `93b_gitops-dr-grundsatz.md` | `dataOnly: true` bei reinem Blueprint-Backup (ohne PVC-Snapshot): läuft die Blueprint-Restore-Phase? | Szenario S3 mit `dataOnly: true` wiederholen |
| 55 | `93c_gitops-dr-flux.md` | Rechte von `k10-basic` für den Restore-Job; Labels importierter RestorePoints (`k10.kasten.io/exportProfile`) | `kubectl auth can-i --as=system:serviceaccount:shop:kasten-restore …`, `kubectl get restorepoints --show-labels` im DR-Cluster |
| 63 | `104b_restore-tests.md` | `validateParameters` im Policy-Schema: geplante Validate-Action unterstützt? (nicht in der API-Doku) | `kubectl explain policies.config.kio.kasten.io.spec.actions.validateParameters`, Veeam-Support |
| 64 | `104c_werkzeuge.md` | Flags von `k10tools primer storage check csi` / `debug backupactions` und `kanctl create actionset` in der eingesetzten Version | `k10tools <cmd> --help`, `kanctl --help` |
