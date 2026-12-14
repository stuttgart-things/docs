# Offene Punkte (⚠️ prüfen)

Alle Snippets im Deck sind gegen die Doku zu Veeam Kasten 9.0.12 geprüft. Manche Punkte lassen sich aber nur im Kunden- oder Testcluster klären.

Die Liste sammelt alle Stellen, die in den Speaker Notes mit „⚠️ prüfen“ bzw. „⚠️ verify“ markiert sind. Sie steht in beiden Sprachen in den Notes. Folie = Nummer im gerenderten Deck, Datei liegt unter `slides/de|en/`.

## A. Beim Kunden klären (Umgebung / Versionen)

| Folie | Datei | Punkt | Wie prüfen |
|---|---|---|---|
| — | — | Versionen von Kasten, OpenShift, Argo CD und Flux sind unbekannt | `helm list -n kasten-io`, `oc version`, `flux version`, `argocd version` |
| 7 | `13_install-operator.md` | catalogSource des Operator-Pakets (certified-operators oder redhat-marketplace) | `oc get packagemanifests -n openshift-marketplace \| grep k10` |
| 9 | `15_csi-snapshots.md` | Namen der VolumeSnapshotClasses von ODF | `oc get volumesnapshotclass` |
| 14 | `22_object-lock.md` | Unterstützt die ODF-Version des Kunden S3 Object Lock (Ceph RGW ja, MCG/NooBaa nur eingeschränkt)? | ODF-Version und Backend des Buckets ermitteln |
| 14, 15 | `22_object-lock.md`, `23_immutability-grenzen.md` | Retention-Mode GOVERNANCE oder COMPLIANCE | Stichprobe mit `aws s3api get-object-retention` (Folie 15) |
| 19 | `33_ceph.md` | Unterstützt die ODF-Version `backingSnapshot` (CephFS, read-only, ohne Kopie)? | ODF-Release-Notes, Test-PVC |
| 25 | `45_gitops-flux.md` | Flux ≥ 2.5 für `healthCheckExprs` | `flux version` |
| 28 | `52_logische-backups.md` | Passender kanister-tools-Tag zur Kasten-Version | Kasten-Version, Tag im Kanister-Repo |
| 46 | `102_ocp-alerts.md` | Ist ACM/MCO im Einsatz? Ohne ACM reicht nach eigener Ableitung `alertmanager.enabled: true` im UWM | `oc get multiclusterobservability -A` |
| 54, 56 | `125_s3-postgres-ablauf.md`, `127_s4-vault-warum.md` | Wie betreibt der Kunde PostgreSQL und Vault (Image, Operator, Helm-Chart, Auto-Unseal)? Secret-Keys und Service-Namen im Blueprint hängen davon ab | `oc get pods -A -o jsonpath='{..image}' \| tr ' ' '\n' \| grep -E 'postgres\|vault' \| sort -u` |

## B. Im Test-/Kundencluster verifizieren (Kasten-Verhalten)

| Folie | Datei | Punkt | Wie prüfen |
|---|---|---|---|
| 13 | `21_location-profile.md` | OBC-Secret-Keys `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` und ConfigMap-Keys `BUCKET_NAME` / `BUCKET_HOST` / `BUCKET_PORT` | `oc get secret,cm <obc> -o yaml` |
| 17 | `31_export-mechanik.md` | In welchem Namespace laufen die temporären Export-PVCs und -Pods? | `kubectl get pvc,pod -A -w` während eines Exports |
| 23 | `43_policy-as-code.md` | Policy-CRD-Schema (preserve-unknown-fields?). Fehlt `exportParameters`, schlägt der CEL-Ausdruck fehl | VAP erst mit `[Warn]` ausrollen |
| 24 | `44_gitops-argocd.md` | Erlaubt `spec.resourceHealthChecks` im argocd-operator Wildcards im `kind`? | Mit `kind: "*"` testen, sonst je Kind eintragen |
| 31 | `61_binding-selektoren.md` | BlueprintBinding auf DeploymentConfigs (`apps.openshift.io`); DCs sind deprecated | Nur falls der Kunde noch DCs nutzt |
| 32 | `62_binding-operator.md` | Blueprint-Name in der PGO-Datei aus dem Kanister-Repo (`crunchy-pgo` ist ein Platzhalter) | Datei im Kanister-Repo öffnen |
| 34 | `71_restoreaction.md` | Muss der Ziel-Namespace vor der RestoreAction existieren? Per kubectl ja, das Dashboard legt ihn selbst an | Test-Restore |
| 36 | `73_file-recovery.md` | SCC für den privilegierten FRS-Pod (vermutlich über `scc.create`) | FileRecoverySession anlegen, Pod-Events prüfen |
| 38 | `81_transformset.md` | `subject` nur mit `group: apps`, ohne `resource` zulässig? | „Test operation“ im Dashboard |
| 38 | `81_transformset.md` | `replace` mit Wildcard-Pfad auf Container ohne Treffer | „Test operation“ im Dashboard |
| 43 | `93_export-import.md` | Bleibt der `receiveString` pro Export-Policy konstant? | Zwei ExportActions derselben Policy vergleichen |
| 45 | `101_metriken.md` | Label-Name `state` bei `compliance_count` (dokumentiert nur für `mc_compliance_count`) | `compliance_count` im Kasten-Prometheus abfragen |
| 47 | `103_reports.md` | Name der Report-Policy, die das Dashboard anlegt, und Validierung ohne `selector` | „Enable Reports“, dann `kubectl get policy -n kasten-io` |
| 47 | `103_reports.md` | Heißt der KDR-Abschnitt im Report wirklich `polices` (sic)? | `kubectl get report … -o yaml` |
| 52 | `123_s2-granular-filter.md` | CephFS hat ein verstecktes `.snap`-Verzeichnis: nimmt K10 es beim Filesystem-Export mit (im Lab scheiterte ein NAS-`.snapshot` beim Restore)? | Szenario S2 auf einem CephFS-PVC durchspielen |
| 54 | `125_s3-postgres-ablauf.md` | Startet das offizielle `postgres`-Image unter der SCC `restricted-v2` (zufällige UID)? | Szenario S3 im Testcluster, `oc describe pod pg-demo-0` |
| 56 | `127_s4-vault-warum.md` | Vault unter `restricted-v2` (`IPC_LOCK` / `disable_mlock`); mit dem Helm-Chart `global.openshift=true` | Szenario S4 im Testcluster, `oc describe pod vault-0` |
| 65 | `135_glossar-config-sicherheit.md` | ActionPodSpec / ActionPodSpecBinding: gültige `podType`-Werte und Support-Status (nicht in der API-Doku 9.0.12) | `kubectl explain actionpodspecs.config.kio.kasten.io.spec.options`, Rückfrage beim Veeam-Support |
| 66 | `136_glossar-actions-1.md` | Lässt sich eine ImportAction direkt anlegen, ohne Import-Policy? | Test-Import mit `receiveString` und `profile` |
