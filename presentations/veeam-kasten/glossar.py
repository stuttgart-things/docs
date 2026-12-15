"""Erzeugt die Glossar-Folien (Anhang) für DE und EN aus einer Quelle.

    python3 glossar.py          # schreibt slides/de/13x_glossar-*.md und slides/en/13x_glossar-*.md

Begriffe, Beispiele und Notes hier pflegen, nicht in den erzeugten Dateien.
Stand: Veeam Kasten 9.0.12 – Kinds und Scope aus `kubectl api-resources` eines 9.0.12-Clusters,
Felder aus `kubectl explain`, Beschreibungen aus docs.kasten.io/latest/api (9.0.12).
"""
import html
import pathlib

BASE = pathlib.Path(__file__).parent / "slides"

L = {
    "de": dict(meta="Anhang · Glossar", term="Begriff", what="Bedeutung", ex="Beispiel", topic="Thema"),
    "en": dict(meta="Appendix · Glossary", term="Term", what="Meaning", ex="Example", topic="Topic"),
}


def row(term, small, de, en, ex, ref=""):
    return dict(term=term, small=small, de=de, en=en, ex=ex, ref=ref)


SLIDES = [
    # ------------------------------------------------------------------ Überblick
    dict(
        file="131_glossar-api-gruppen.md",
        label=("Glossar · API-Gruppen", "Glossary · API groups"),
        ex_head=("Kinds", "Kinds"),
        h1=("Elf API-Gruppen, <span class=\"accent\">44</span> Kinds", "Eleven API groups, <span class=\"accent\">44</span> kinds"),
        rows=[
            row("config.kio", "", "Was man selbst schreibt und ins Git legt: Policies, Profiles, Bindings, Transforms",
                "What you write yourself and keep in git: policies, profiles, bindings, transforms",
                "Policy · PolicyPreset · Profile · BlueprintBinding · TransformSet · AuditConfig · StorageSecurityContext(Binding) · ActionPodSpec(Binding)"),
            row("actions.kio", "", "Einmalige Vorgänge – der <code>status</code> ist das Ergebnis, nicht ins Git",
                "One-off operations – the <code>status</code> is the result, not for git",
                "Run · Backup · Export · Import · Restore · BatchRestore · Cancel · Retire · Validate · Report · Upgrade · Stage · Backup-/RestoreCluster"),
            row("apps.kio", "", "Was K10 gesehen und gesichert hat", "What K10 has seen and backed up",
                "Application · RestorePoint · RestorePointContent · ClusterRestorePoint"),
            row("repositories · datamover", "", "Wo die Daten liegen und wer sie bewegt", "Where the data lives and what moves it",
                "StorageRepository · FileRecoverySession · RepositoryServer(Request)"),
            row("dr · reporting · vault", "", "K10 selbst wiederherstellen, berichten, Schlüssel schützen",
                "Recover K10 itself, report, protect the keys", "KastenDRReview · KastenDRRestore · Report · Passkey"),
            row("dist · auth", "", "Multi-Cluster: verteilen und berechtigen (Namespace <code>kasten-io-mc</code>)",
                "Multi-cluster: distribute and authorize (namespace <code>kasten-io-mc</code>)",
                "Distribution · Cluster · Bootstrap · K10ClusterRole · K10ClusterRoleBinding"),
            row("cr.kanister.io", "", "Kanister: anwendungskonsistente Aktionen", "Kanister: application-consistent actions",
                "Blueprint · ActionSet · Profile"),
        ],
        notes=(
            """Alle Gruppen enden auf .kasten.io (außer cr.kanister.io) und laufen als v1alpha1.
Liste live aus `kubectl api-resources` eines K10-9.0.12-Clusters (Helm-Installation).
Volle Ressourcennamen verwenden, z. B. `kubectl get profiles.config.kio.kasten.io` –
`profiles` allein ist mehrdeutig (auch cr.kanister.io).
Faustregel GitOps: config.kio ins Git; actions.kio / apps.kio nie (Laufzeitobjekte).""",
            """All groups end in .kasten.io (except cr.kanister.io) and are served as v1alpha1.
List taken live from `kubectl api-resources` on a K10 9.0.12 cluster (Helm install).
Use full resource names, e.g. `kubectl get profiles.config.kio.kasten.io` –
`profiles` alone is ambiguous (also cr.kanister.io).
GitOps rule of thumb: config.kio into git; actions.kio / apps.kio never (runtime objects)."""),
    ),
    # ------------------------------------------------------------------ Begriffe I
    dict(
        file="132_glossar-begriffe-1.md",
        label=("Glossar · Begriffe I", "Glossary · Terms I"),
        h1=("Sichern &amp; <span class=\"accent\">aufbewahren</span>", "Back up &amp; <span class=\"accent\">retain</span>"),
        rows=[
            row("Application", "", "Eine App = ein Namespace; K10 erkennt Namespaces automatisch",
                "One app = one namespace; K10 discovers namespaces automatically",
                "key: k10.kasten.io/appNamespace", "04"),
            row("Backup / Snapshot", "", "Lokaler Restore Point: Manifeste + CSI-Snapshots, bleibt im Cluster-Storage",
                "Local restore point: manifests + CSI snapshots, stays on the cluster's storage",
                "- action: backup", "01 · 04"),
            row("Export", "", "Kopie eines Restore Points in ein Location Profile – erst das schützt vor Storage-/Cluster-Verlust",
                "Copy of a restore point to a Location Profile – only this protects against losing storage or cluster",
                "- action: export", "03"),
            row("Import", "", "Exportierte Restore Points in einem anderen Cluster bekannt machen",
                "Make exported restore points known in another cluster",
                "- action: import", "09"),
            row("Retention", "", "Wie viele Restore Points je Stufe bleiben (GFS); Exporte optional eigene Retention",
                "How many restore points to keep per tier (GFS); exports optionally with their own retention",
                "retention: { daily: 7, weekly: 4, monthly: 12 }", "04"),
            row("Immutability", "", "S3 Object Lock + <code>protectionPeriod</code> im Profile; retain-until = Periode + bis zu 20 Tage Puffer",
                "S3 Object Lock + <code>protectionPeriod</code> in the profile; retain-until = period + up to 20 days buffer",
                "protectionPeriod: 240h", "02"),
            row("Transform", "", "JSON-Patch-Operation auf Objekte beim Restore: add · remove · replace · copy · move · test",
                "JSON patch operation on objects during restore: add · remove · replace · copy · move · test",
                "{ op: replace, path: /spec/storageClassName, value: fast }", "08"),
        ],
        notes=(
            """Begriffe, keine eigenen Kinds (Application gibt es zusätzlich als read-only Kind, siehe apps.kio).
Backup vs. Export: Ein Restore Point ohne Export liegt auf demselben Storage wie die App – Storage-Ausfall = beides weg.
Immutability: protectionPeriod 1–90 Tage; K10 setzt retain-until = protectionPeriod + Puffer (bis 20 Tage) – im Lab ~21 Tage bei 24h.
Transform-Ops nach RFC 6902; wiederverwendbar als TransformSet.
Doku: docs.kasten.io/latest/api/policies, /api/profiles, /api/transformsets.""",
            """Terms, not kinds of their own (Application also exists as a read-only kind, see apps.kio).
Backup vs. export: a restore point without an export sits on the same storage as the app – lose the storage = lose both.
Immutability: protectionPeriod 1–90 days; K10 sets retain-until = protectionPeriod + buffer (up to 20 days) – ~21 days at 24h in the lab.
Transform ops per RFC 6902; reusable as a TransformSet.
Docs: docs.kasten.io/latest/api/policies, /api/profiles, /api/transformsets."""),
    ),
    # ------------------------------------------------------------------ Begriffe II
    dict(
        file="133_glossar-begriffe-2.md",
        label=("Glossar · Begriffe II", "Glossary · Terms II"),
        h1=("Unter der <span class=\"accent\">Haube</span>", "Under the <span class=\"accent\">hood</span>"),
        rows=[
            row("Location / Infra Profile", "", "<code>type: Location</code> = Ziel für Exporte (S3, NFS/SMB, Veeam) · <code>type: Infra</code> = Zugang zu vSphere, AWS …",
                "<code>type: Location</code> = target for exports (S3, NFS/SMB, Veeam) · <code>type: Infra</code> = access to vSphere, AWS …",
                "spec: { type: Location, locationSpec: … }", "02"),
            row("Kopia", "", "Engine des Repositorys: dedupliziert, komprimiert, verschlüsselt; K10 macht die Wartung",
                "Repository engine: deduplicates, compresses, encrypts; K10 runs the maintenance",
                "backendType: kopia", "03"),
            row("Datamover", "", "Kurzlebige Pods, die Volume-Daten per Kopia ins Repository schreiben und zurückholen",
                "Short-lived pods that write volume data into the repository via Kopia and read it back",
                "kubectl get pods -n kasten-io -w", "03"),
            row("Block-Mode-Export", "", "Export auf Blockebene, mit Change Tracking nur geänderte Blöcke",
                "Block-level export; with change tracking only changed blocks",
                "blockModeProfile: { name: veeam-repo, … }", "03"),
            row("kando", "", "CLI im Kanister-Container: Daten ins Profile schieben/holen, Outputs melden",
                "CLI in the Kanister container: push/pull data to the profile, report outputs",
                "kando location push --profile '…' --path backup.sql -", "05"),
            row("receiveString", "", "Schlüssel aus der Export-Policy, den die Import-Seite braucht",
                "Key from the export policy that the import side needs",
                "importParameters: { receiveString: … }", "09"),
            row("migrationToken", "", "Von K10 gesetzter Verweis auf das Secret <code>&lt;policy&gt;-&lt;hash&gt;-migration-token</code> – nicht ins Git",
                "Reference set by K10 to the Secret <code>&lt;policy&gt;-&lt;hash&gt;-migration-token</code> – keep out of git",
                "migrationToken: { name: …-migration-token }", "04 · 09"),
            row("Primer", "", "Pre-Flight-Check vor der Installation: Cluster, StorageClass, CSI-Snapshot",
                "Pre-flight check before installing: cluster, StorageClass, CSI snapshot",
                "curl -s …/9.0.12/tools/k10_primer.sh | bash", "01"),
        ],
        notes=(
            """Block-Mode: exportParameters.blockModeProfile zeigt auf ein Profile vom Typ Veeam Repository (Thema 03).
Datamover: Begriff aus der Architektur; die API-Gruppe datamover.kio.kasten.io enthält FileRecoverySession und RepositoryServer.
migrationToken: im Lab in jeder Export-Policy als exportParameters.migrationToken {name: <policy>-<hash>-migration-token,
namespace: kasten-io} beobachtet; in der API-Doku nicht beschrieben. Wie receiveString von K10 eingetragen –
in GitOps-Repos weglassen bzw. ignoreDifferences/Drift beachten (Thema 04).
kando: Teil der kanister-tools; `kando output <key> <value>` meldet Outputs an den Blueprint.
Primer vollständig: curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash (Thema 01).""",
            """Block mode: exportParameters.blockModeProfile points to a profile of type Veeam Repository (topic 03).
Datamover: an architecture term; the API group datamover.kio.kasten.io holds FileRecoverySession and RepositoryServer.
migrationToken: observed in the lab in every export policy as exportParameters.migrationToken {name: <policy>-<hash>-migration-token,
namespace: kasten-io}; not described in the API docs. Like receiveString it is added by K10 –
leave it out of GitOps repos or mind ignoreDifferences/drift (topic 04).
kando: part of kanister-tools; `kando output <key> <value>` reports outputs to the Blueprint.
Primer in full: curl -s https://docs.kasten.io/downloads/9.0.12/tools/k10_primer.sh | bash (topic 01)."""),
    ),
    # ------------------------------------------------------------------ config.kio
    dict(
        file="134_glossar-config.md",
        label=("Glossar · config.kio", "Glossary · config.kio"),
        h1=("Konfiguration – gehört ins <span class=\"accent\">Git</span>", "Configuration – belongs in <span class=\"accent\">git</span>"),
        rows=[
            row("Policy", "ns kasten-io", "Was, wann, wie lange: Selector, Frequenz, Retention, Actions (backup, export, import, report)",
                "What, when, how long: selector, frequency, retention, actions (backup, export, import, report)",
                "frequency: '@daily'\nactions: [{ action: backup }]", "04"),
            row("PolicyPreset", "ns kasten-io", "Vom Admin vorgegebene Frequenz, Retention, Export-Ziel – Teams referenzieren nur",
                "Frequency, retention, export target set by the admin – teams only reference it",
                "presetRef: { name: gold, namespace: kasten-io }", "04"),
            row("Profile", "ns kasten-io", "Location Profile (Exportziel) oder Infrastructure Profile (Provider-Zugang)",
                "Location Profile (export target) or Infrastructure Profile (provider access)",
                "kubectl get profiles.config.kio.kasten.io -n kasten-io", "02"),
            row("BlueprintBinding", "ns kasten-io", "Weist einen Blueprint automatisch allen passenden Workloads zu – statt Annotation",
                "Assigns a Blueprint to all matching workloads automatically – instead of an annotation",
                "blueprintRef: { name: mongo-hooks, namespace: kasten-io }", "06"),
            row("TransformSet", "ns kasten-io", "Benannte, wiederverwendbare Liste von Transforms für Restores",
                "Named, reusable list of transforms for restores",
                "transforms:\n- transformSetRef: { name: migrate-to-dr, … }", "08"),
        ],
        notes=(
            """Alle in kasten-io (Namespace der Installation). PolicyPreset: mit presetRef sind frequency, retention, backupWindow
und Export-profile in der Policy verboten (Thema 04). Profile: kubectl-Kurzform `profiles` ist mehrdeutig
(cr.kanister.io hat ebenfalls `profiles`) – volle Namen verwenden.
Doku: docs.kasten.io/latest/api/policies, /api/policypresets, /api/profiles, /api/blueprintbindings, /api/transformsets.""",
            """All in kasten-io (the install namespace). PolicyPreset: with presetRef, frequency, retention, backupWindow
and the export profile are forbidden in the policy (topic 04). Profile: the kubectl short form `profiles` is ambiguous
(cr.kanister.io has `profiles` too) – use full names.
Docs: docs.kasten.io/latest/api/policies, /api/policypresets, /api/profiles, /api/blueprintbindings, /api/transformsets."""),
    ),
    dict(
        file="135_glossar-config-sicherheit.md",
        label=("Glossar · Sicherheit & Pods", "Glossary · Security & pods"),
        h1=("Wer darf was, als <span class=\"accent\">wer</span>", "Who may do what, as <span class=\"accent\">whom</span>"),
        rows=[
            row("StorageSecurityContext", "config.kio · ns kasten-io", "UID/GID, mit denen K10-Pods auf Storage zugreifen (z. B. NFS mit festen Rechten)",
                "UID/GID that K10 pods use to access storage (e.g. NFS with fixed ownership)",
                "security: { userId: 1000, groupId: 1000 }"),
            row("StorageSecurityContextBinding", "config.kio · ns kasten-io", "Bindet einen StorageSecurityContext an Volume, StorageClass oder Provisioner",
                "Binds a StorageSecurityContext to a volume, StorageClass or provisioner",
                "subjects: [{ kind: StorageClass, name: nfs-csi }]"),
            row("ActionPodSpec", "config.kio · ns kasten-io", "Ressourcen und Env-Variablen für die kurzlebigen Pods einer Action – <i>nicht in der API-Doku</i>",
                "Resources and env vars for an action's short-lived pods – <i>not in the API docs</i>",
                "options: [{ podType: …, resources: … }]"),
            row("ActionPodSpecBinding", "config.kio · ns kasten-io", "Bindet eine ActionPodSpec – <i>nicht in der API-Doku</i>",
                "Binds an ActionPodSpec – <i>not in the API docs</i>",
                "actionPodSpecRef: { name: big-exports, … }"),
            row("AuditConfig", "config.kio · ns kasten-io", "Schreibt K10-Audit-Logs zusätzlich in ein Location Profile",
                "Also writes K10 audit logs to a Location Profile",
                "spec: { profile: { name: s3, namespace: kasten-io } }"),
            row("Passkey", "vault.kio · cluster", "Schützt den Master-Key von K10: Passphrase-Secret, AWS KMS, Vault Transit oder Azure Key Vault",
                "Protects K10's master key: passphrase Secret, AWS KMS, Vault transit or Azure Key Vault",
                "kubectl get passkeys.vault.kio.kasten.io"),
        ],
        notes=(
            """StorageSecurityContext(Binding): docs.kasten.io/latest/api/storagesecuritycontexts – pro Storage nur ein Binding je Typ.
Felder per `kubectl explain`: security.userId/groupId/supplementalGroups; subjects[].kind/name/namespace.
ActionPodSpec(Binding): in 9.0.12 im Cluster vorhanden (Schema: "ephemeral pod specs"; options[].podType/resources/envVars,
actionPodSpecRef), aber nicht in der API-Doku – nur mit Support-Rückfrage einsetzen. Namen im Beispiel sind Platzhalter.
podType ist ein freier String (CRD: minLength 1, keine Enum) – gültige Werte nicht dokumentiert, Support fragen.
Passkey: docs.kasten.io/latest/operating/passkey – cluster-scoped, der letzte gültige Passkey lässt sich nicht löschen.
Im Lab: ein Passkey k10MasterKey (VALID true). Für KDR-Recovery wird die Passphrase/der KMS-Zugang gebraucht – getrennt aufbewahren.""",
            """StorageSecurityContext(Binding): docs.kasten.io/latest/api/storagesecuritycontexts – only one binding per type per storage.
Fields via `kubectl explain`: security.userId/groupId/supplementalGroups; subjects[].kind/name/namespace.
ActionPodSpec(Binding): present in the cluster in 9.0.12 (schema: "ephemeral pod specs"; options[].podType/resources/envVars,
actionPodSpecRef), but not in the API docs – use only after checking with support. Names in the example are placeholders.
podType is a free string (CRD: minLength 1, no enum) – valid values not documented, ask support.
Passkey: docs.kasten.io/latest/operating/passkey – cluster-scoped, the last valid passkey cannot be deleted.
In the lab: one passkey k10MasterKey (VALID true). KDR recovery needs the passphrase/KMS access – keep it separate."""),
    ),
    # ------------------------------------------------------------------ actions.kio
    dict(
        file="136_glossar-actions-1.md",
        label=("Glossar · actions.kio I", "Glossary · actions.kio I"),
        h1=("Actions: <span class=\"accent\">einmal</span> ausführen", "Actions: run <span class=\"accent\">once</span>"),
        rows=[
            row("RunAction", "ns der Policy", "Führt eine Policy sofort aus („Run Once“); manuelle Läufe fallen nicht unter die Retention",
                "Runs a policy now (\"Run Once\"); manual runs are not subject to retention",
                "subject: { kind: Policy, name: k10-test-backup, … }", "S1"),
            row("BackupAction", "ns der App", "Einzelnes Backup einer App ohne Policy",
                "One-off backup of an app without a policy",
                "kubectl get backupactions.actions.kio.kasten.io -n shop"),
            row("ExportAction", "ns kasten-io", "Exportiert einen vorhandenen Restore Point in ein Location Profile",
                "Exports an existing restore point to a Location Profile",
                "subject: { kind: RestorePoint, … }\nprofile: { name: s3, … }", "03"),
            row("ImportAction", "ns kasten-io", "Liest Exporte per <code>receiveString</code> ein – in der Praxis über eine Import-Policy",
                "Reads exports via <code>receiveString</code> – in practice through an import policy",
                "- action: import", "09"),
            row("RestoreAction", "ns des Ziels", "Stellt einen Restore Point wieder her – ganz, gefiltert, data-only, als Clone",
                "Restores a restore point – whole, filtered, data-only, as a clone",
                "targetNamespace: shop\noverwriteExisting: true", "07 · S2"),
            row("BatchRestoreAction", "ns kasten-io", "Stellt mehrere Namespaces auf einmal wieder her (je eine RestoreAction)",
                "Restores several namespaces at once (one RestoreAction each)",
                "subjects: [{ namespace: shop }, { namespace: crm }]"),
            row("CancelAction", "ns der Action", "Bricht eine laufende Action ab; wird nicht gespeichert – Status am Ziel prüfen",
                "Cancels a running action; not persisted – check the target's status",
                "subject: { kind: ExportAction, name: … }"),
        ],
        notes=(
            """Alle actions.kio.kasten.io/v1alpha1, mit generateName → `kubectl create -f`. Scope laut api-resources: namespaced.
RunAction: im Namespace der Policy (kasten-io). RestoreAction: im Ziel-Namespace (Thema 07, S1–S4).
BatchRestoreAction: muss im Kasten-Namespace liegen; erzeugt RestoreActions mit Label k10.kasten.io/batchRestoreActionName.
ImportAction: im Lab nur über Import-Policies genutzt (Thema 09). Kommentar im Beispiel ist Erklärung, kein Feld.
ImportAction/ExportAction/CancelAction-Details aus docs.kasten.io/latest/api/actions (lange Seite, teilweise zusammengefasst gelesen).
⚠️ prüfen: ImportAction direkt (ohne Policy) anlegbar?""",
            """All actions.kio.kasten.io/v1alpha1, with generateName → `kubectl create -f`. Scope per api-resources: namespaced.
RunAction: in the policy's namespace (kasten-io). RestoreAction: in the target namespace (topic 07, S1–S4).
BatchRestoreAction: must live in the Kasten namespace; creates RestoreActions labelled k10.kasten.io/batchRestoreActionName.
ImportAction: used only through import policies in the lab (topic 09). The comment in the example is explanation, not a field.
ImportAction/ExportAction/CancelAction details from docs.kasten.io/latest/api/actions (long page, partly read as a summary).
⚠️ verify: can an ImportAction be created directly (without a policy)?"""),
    ),
    dict(
        file="137_glossar-actions-2.md",
        label=("Glossar · actions.kio II", "Glossary · actions.kio II"),
        h1=("Actions: <span class=\"accent\">aufräumen</span> &amp; prüfen", "Actions: <span class=\"accent\">clean up</span> &amp; check"),
        rows=[
            row("RetireAction", "cluster", "Löscht Restore-Point-Daten, wenn keine Policy sie mehr hält – legt K10 selbst an",
                "Deletes restore point data once no policy keeps it – created by K10 itself",
                "kubectl get retireactions.actions.kio.kasten.io"),
            row("ValidateAction", "ns der App", "Prüft einen Restore Point; optional einen Anteil der Dateien lesen",
                "Checks a restore point; optionally reads a share of the files",
                "volumeDataCheckOptions: { verifyFilesPercent: 10 }"),
            row("ReportAction", "ns kasten-io", "Erzeugt einen Report über ein Zeitfenster",
                "Creates a report over a time window",
                "statsIntervalDays: 1", "10"),
            row("UpgradeAction", "ns kasten-io", "Hebt Backup-Daten/Metadaten eines Repositorys auf ein neues Format",
                "Upgrades the backup data/metadata of a repository to a new format",
                "subject: { kind: StorageRepository, … }"),
            row("BackupClusterAction", "cluster", "Sichert cluster-scoped Ressourcen (CRDs, ClusterRoles …) → ClusterRestorePoint",
                "Backs up cluster-scoped resources (CRDs, ClusterRoles …) → ClusterRestorePoint",
                "kubectl get backupclusteractions.actions.kio.kasten.io"),
            row("RestoreClusterAction", "cluster", "Stellt cluster-scoped Ressourcen aus einem ClusterRestorePoint wieder her",
                "Restores cluster-scoped resources from a ClusterRestorePoint",
                "subject: { kind: ClusterRestorePoint, … }"),
            row("StageAction", "ns", "Im Cluster vorhanden, <i>nicht in der Doku 9.0.12</i> – nicht verwenden",
                "Present in the cluster, <i>not in the 9.0.12 docs</i> – do not use",
                "—"),
        ],
        notes=(
            """Scope laut api-resources: RetireAction, BackupClusterAction, RestoreClusterAction cluster-scoped; Rest namespaced.
RetireAction: entsteht, wenn eine RestorePointContent über die API gelöscht wird oder kein Policy-Lauf den Restore Point mehr hält.
ValidateAction: subject kind RestorePoint; verifyFilesPercent 0 = nur Metadaten (docs.kasten.io/latest/api/restorepoints).
ReportAction: statsIntervalDays/-Hours; Report-Policy legt das Dashboard an (Thema 10).
UpgradeAction: subject Export-Policy oder StorageRepository (docs api/actions, zusammengefasst gelesen).
BackupClusterAction-Beispiel: Filter-Matcher wie in Policies; Feldnamen per kubectl explain (filters, subject, scheduledTime).
StageAction: Schema enthält subject, filters, transformations, scheduledTime, actionPodSpec – keine Doku, kein Support-Pfad bekannt.""",
            """Scope per api-resources: RetireAction, BackupClusterAction, RestoreClusterAction cluster-scoped; the rest namespaced.
RetireAction: created when a RestorePointContent is deleted via the API or no policy run keeps the restore point any more.
ValidateAction: subject kind RestorePoint; verifyFilesPercent 0 = metadata only (docs.kasten.io/latest/api/restorepoints).
ReportAction: statsIntervalDays/-Hours; the dashboard creates the report policy (topic 10).
UpgradeAction: subject export policy or StorageRepository (docs api/actions, read as a summary).
BackupClusterAction example: filter matchers as in policies; field names via kubectl explain (filters, subject, scheduledTime).
StageAction: schema has subject, filters, transformations, scheduledTime, actionPodSpec – no docs, no known support path."""),
    ),
    # ------------------------------------------------------------------ apps / repos / datamover
    dict(
        file="138_glossar-apps-daten.md",
        label=("Glossar · Restore Points & Daten", "Glossary · Restore points & data"),
        h1=("Was gesichert wurde – und <span class=\"accent\">wo</span>", "What was backed up – and <span class=\"accent\">where</span>"),
        rows=[
            row("Application", "apps.kio · ns", "Read-only Sicht auf eine erkannte App; gelöschte Apps mit Daten bleiben als <i>Deleted</i>",
                "Read-only view of a discovered app; deleted apps with data stay as <i>Deleted</i>",
                "kubectl get applications.apps.kio.kasten.io -n kasten-io"),
            row("RestorePoint", "apps.kio · ns der App", "Ein Zeitpunkt einer App – stirbt mit dem Namespace",
                "One point in time of an app – dies with the namespace",
                "kubectl get restorepoints -n shop --show-labels", "S1"),
            row("RestorePointContent", "apps.kio · cluster", "Hält die eigentlichen Artefakte; überlebt den Namespace, daraus lässt sich ein RestorePoint neu anlegen",
                "Holds the actual artifacts; survives the namespace, a RestorePoint can be re-created from it",
                "restorePointContentRef: { name: … }", "S2"),
            row("ClusterRestorePoint", "apps.kio · cluster", "Zeitpunkt der cluster-scoped Ressourcen (aus BackupClusterAction)",
                "Point in time of cluster-scoped resources (from BackupClusterAction)",
                "kubectl get clusterrestorepoints.apps.kio.kasten.io"),
            row("StorageRepository", "repositories.kio · ns kasten-io", "Kopia-Repository je Profile und App; legt K10 beim ersten Export an",
                "Kopia repository per profile and app; K10 creates it on the first export",
                "kubectl get storagerepositories -n kasten-io", "S1"),
            row("FileRecoverySession", "datamover.kio · ns der App", "Einzelne Dateien aus exportierten Restore Points per SFTP holen",
                "Fetch single files from exported restore points via SFTP",
                "volumes: [{ restorePointName: …, pvcName: data }]", "07"),
            row("RepositoryServer (Request)", "datamover.kio · ns", "Interner Repository-Server je App + Profile; Requests binden sich daran – nicht selbst anlegen",
                "Internal repository server per app + profile; requests bind to it – do not create yourself",
                "—"),
        ],
        notes=(
            """Application: developer preview, read-only, im Namespace der App; gelöschte Apps mit RestorePointContent stehen in kasten-io mit state Deleted.
RestorePoint vs. RestorePointContent: Löschen der Content-Ressource entfernt die Artefakte und die gebundenen RestorePoints.
RestorePoint aus Content neu anlegen = Weg nach `kubectl delete ns` (S2–S4).
StorageRepository: backendType kopia; spec.disableMaintenance / backgroundProcessTimeout (docs api/repositories).
RepositoryServer: laut Schema "per-backend CR (one per (appNamespace, profileName) pair)" mit Server-Pod, Service, NetworkPolicy;
RepositoryServerRequest "set by the workflow at creation time". Nicht in der API-Doku – reine Interna.""",
            """Application: developer preview, read-only, in the app's namespace; deleted apps with RestorePointContent show up in kasten-io with state Deleted.
RestorePoint vs. RestorePointContent: deleting the content resource removes the artifacts and the bound RestorePoints.
Re-creating a RestorePoint from its content = the route after `kubectl delete ns` (S2–S4).
StorageRepository: backendType kopia; spec.disableMaintenance / backgroundProcessTimeout (docs api/repositories).
RepositoryServer: per schema "per-backend CR (one per (appNamespace, profileName) pair)" with server pod, Service, NetworkPolicy;
RepositoryServerRequest "set by the workflow at creation time". Not in the API docs – internals only."""),
    ),
    # ------------------------------------------------------------------ DR / Report / Kanister
    dict(
        file="139_glossar-dr-kanister.md",
        label=("Glossar · DR, Reports, Kanister", "Glossary · DR, reports, Kanister"),
        h1=("K10 retten, berichten, <span class=\"accent\">erweitern</span>", "Rescue K10, report, <span class=\"accent\">extend</span>"),
        rows=[
            row("KastenDRReview", "dr.kio · ns kasten-io", "Listet die KDR-Restore-Points eines Quell-Clusters aus einem Profile; nur eine Instanz",
                "Lists the KDR restore points of a source cluster from a profile; one instance only",
                "sourceClusterInfo: { profileName: …, sourceClusterID: … }", "09"),
            row("KastenDRRestore", "dr.kio · ns kasten-io", "Stellt K10 selbst wieder her (Katalog, Policies, Profiles); ohne <code>pointInTime</code> den neuesten Stand",
                "Restores K10 itself (catalog, policies, profiles); without <code>pointInTime</code> the latest state",
                "skipResources: \"secrets\"", "09"),
            row("Report", "reporting.kio · ns kasten-io", "Momentaufnahme von Zustand und Metriken über ein Zeitfenster",
                "Snapshot of state and metrics over a time window",
                "kubectl get reports.reporting.kio.kasten.io -n kasten-io", "10"),
            row("Blueprint", "cr.kanister.io · ns kasten-io", "Kanister-Rezept: Aktionen <code>backup</code> · <code>restore</code> · <code>delete</code> oder Hooks",
                "Kanister recipe: actions <code>backup</code> · <code>restore</code> · <code>delete</code> or hooks",
                "kanister.kasten.io/blueprint: postgres-logical-bp", "05 · S3"),
            row("ActionSet", "cr.kanister.io · ns", "Auftrag an Kanister standalone; K10 steuert Blueprints selbst – nicht anlegen",
                "Job for standalone Kanister; K10 drives Blueprints itself – do not create",
                "—"),
            row("Profile (Kanister)", "cr.kanister.io · ns", "Kanister-eigenes Speicherziel; in K10 gilt das config.kio-Profile",
                "Kanister's own storage target; in K10 the config.kio Profile applies",
                "—"),
        ],
        notes=(
            """KastenDRReview/-Restore: docs.kasten.io/latest/api/dr; je nur eine Instanz; nach Abschluss löschen (Thema 09).
sourceClusterInfo-Felder wie auf Folie Thema 09 (KDR-Restore). pointInTime nur bei immutable Profiles.
Report: developer preview (docs api/reports).
Blueprint: muss im Kasten-Namespace liegen; Zuweisung per Annotation (Beispiel) oder BlueprintBinding.
ActionSet und Kanister-Profile: Kanister-CRDs, die mit K10 installiert werden; im Lab 0 Instanzen. In der K10-Doku nur am Rande erwähnt
(ActionSets entstehen ggf. kurzlebig intern).""",
            """KastenDRReview/-Restore: docs.kasten.io/latest/api/dr; one instance each; delete after completion (topic 09).
sourceClusterInfo fields as on the topic 09 slide (KDR restore). pointInTime only with immutable profiles.
Report: developer preview (docs api/reports).
Blueprint: must live in the Kasten namespace; assigned via annotation (example) or BlueprintBinding.
ActionSet and Kanister profile: Kanister CRDs installed with K10; 0 instances in the lab. Mentioned only in passing in the K10 docs
(ActionSets may be created briefly internally)."""),
    ),
    # ------------------------------------------------------------------ Multi-Cluster
    dict(
        file="140_glossar-multicluster.md",
        label=("Glossar · Multi-Cluster", "Glossary · Multi-cluster"),
        h1=("Ein Primary, viele <span class=\"accent\">Secondaries</span>", "One primary, many <span class=\"accent\">secondaries</span>"),
        rows=[
            row("Cluster", "dist.kio · ns kasten-io-mc", "Ein Cluster im Verbund: Primary oder Secondary, API-Server und K10-Endpunkt",
                "A cluster in the group: primary or secondary, API server and K10 endpoint",
                "spec: { primary: false, secret: … }"),
            row("Bootstrap", "dist.kio · ns kasten-io-mc", "Richtet Primary und Secondaries ein (Join) – wird beim Setup erzeugt",
                "Sets up primary and secondaries (join) – created during setup",
                "spec: { clusters: { … } }"),
            row("Distribution", "dist.kio · ns kasten-io-mc", "Verteilt Policies, Profiles &amp; Co. vom Primary auf ausgewählte Cluster",
                "Distributes policies, profiles etc. from the primary to selected clusters",
                "sources: [{ kind: Policy, … }]\nclusters: [{ name: … }]"),
            row("K10ClusterRole", "auth.kio · ns kasten-io-mc", "Rolle über alle Cluster: vordefiniert <code>k10-multi-cluster-admin</code> · <code>-basic</code> · <code>-config-view</code>",
                "Role across clusters: predefined <code>k10-multi-cluster-admin</code> · <code>-basic</code> · <code>-config-view</code>",
                "kubectl get k10clusterroles.auth.kio.kasten.io -n kasten-io-mc"),
            row("K10ClusterRoleBinding", "auth.kio · ns kasten-io-mc", "Bindet Benutzer/Gruppen an eine K10ClusterRole für benannte Cluster oder per Selector",
                "Binds users/groups to a K10ClusterRole for named clusters or by selector",
                "k10ClusterRole: k10-multi-cluster-admin"),
        ],
        notes=(
            """Multi-Cluster-Manager: eigener Namespace kasten-io-mc auf dem Primary.
Distribution: docs.kasten.io/latest/multicluster/reference/api_distribution (sources, clusters).
K10ClusterRoleBinding: docs.kasten.io/latest/multicluster/reference/rbac (k10ClusterRole, subjects, clusters).
Cluster, Bootstrap, K10ClusterRole als CRD: Felder nur per kubectl explain (Cluster: apiserver, k10, primary, secret;
Bootstrap: clusters; K10ClusterRole: clusterRole, group, rules) – in der API-Doku nicht einzeln beschrieben.
Normale (Single-Cluster) RBAC: ClusterRoles k10-admin, k10-basic, k10-config-view – keine CRDs (docs access/rbac).
Namen im Beispiel sind Platzhalter.""",
            """Multi-cluster manager: its own namespace kasten-io-mc on the primary.
Distribution: docs.kasten.io/latest/multicluster/reference/api_distribution (sources, clusters).
K10ClusterRoleBinding: docs.kasten.io/latest/multicluster/reference/rbac (k10ClusterRole, subjects, clusters).
Cluster, Bootstrap, K10ClusterRole as CRDs: fields only via kubectl explain (Cluster: apiserver, k10, primary, secret;
Bootstrap: clusters; K10ClusterRole: clusterRole, group, rules) – not described individually in the API docs.
Regular (single-cluster) RBAC: ClusterRoles k10-admin, k10-basic, k10-config-view – not CRDs (docs access/rbac).
Names in the examples are placeholders."""),
    ),
]

SECTION = {
    "de": """---
layout: section
num: 'A'
kicker: 'Anhang'
meta: 'Glossar'
---

<h1 style="font-size: 76px; line-height: 1.05;">Glossar: <span class="accent">Begriffe</span> &amp; CRs<span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
Alle 44 Kasten-Kinds aus elf API-Gruppen und die wichtigsten Begriffe – je mit Mini-Beispiel und Verweis aufs Thema.
</p>

<!--
Stand Veeam Kasten 9.0.12. Kinds und Scope live aus `kubectl api-resources` eines 9.0.12-Clusters,
Felder aus `kubectl explain`, Beschreibungen aus docs.kasten.io/latest/api.
Spalte rechts = Thema bzw. Szenario im Deck. Kinds ohne Doku sind kursiv markiert – nicht produktiv verwenden.
Erzeugt aus glossar.py (DE und EN aus einer Quelle) – dort pflegen.
-->
""",
    "en": """---
layout: section
num: 'A'
kicker: 'Appendix'
meta: 'Glossary'
---

<h1 style="font-size: 76px; line-height: 1.05;">Glossary: <span class="accent">terms</span> &amp; CRs<span class="dot">.</span></h1>

<p class="lede" style="font-size: 26px; color: var(--fg-muted); max-width: 70ch; margin-top: 8px;">
All 44 Kasten kinds from eleven API groups and the key terms – each with a mini example and a pointer to the topic.
</p>

<!--
Veeam Kasten 9.0.12. Kinds and scope live from `kubectl api-resources` on a 9.0.12 cluster,
fields from `kubectl explain`, descriptions from docs.kasten.io/latest/api.
Right-hand column = topic or scenario in the deck. Undocumented kinds are in italics – do not use in production.
Generated from glossar.py (DE and EN from one source) – edit there.
-->
""",
}


SMALL_EN = [("ns der App", "app ns"), ("ns der Policy", "policy ns"), ("ns des Ziels", "target ns"), ("ns der Action", "action ns")]


def render(slide, lang):
    t = L[lang]
    i = 0 if lang == "de" else 1
    label = slide["label"][i]
    has_ref = any(r["ref"] for r in slide["rows"])
    w = ("24%", "42%", "28%", "6%") if has_ref else ("24%", "44%", "32%", "")
    head = (f'<th style="width: {w[0]}">{t["term"]}</th><th style="width: {w[1]}">{t["what"]}</th>'
            f'<th style="width: {w[2]}">{slide.get("ex_head", (t["ex"], t["ex"]))[i]}</th>')
    if has_ref:
        head += f'<th style="width: {w[3]}; text-align: right">{t["topic"]}</th>'
    rows = []
    for r in slide["rows"]:
        sm = r["small"]
        if lang == "en":
            for de_, en_ in SMALL_EN:
                sm = sm.replace(de_, en_)
        small = f'<small>{sm}</small>' if sm else ""
        ex = r["ex"]
        ex_html = "—" if ex == "—" else f'<code v-pre>{html.escape(ex, quote=False).replace(chr(10), "<br/>")}</code>'
        cells = (f'<td class="g-term">{r["term"]}{small}</td><td>{r[lang]}</td>'
                 f'<td class="g-ex">{ex_html}</td>')
        if has_ref:
            cells += f'<td class="ref" style="text-align: right">{r["ref"]}</td>'
        rows.append(f"    <tr>{cells}</tr>")
    return f"""---
layout: default
num: '{label}'
meta: '{t["meta"]}'
---

<div class="page-label">{html.escape(label)}</div>

# {slide["h1"][i]}<span class="dot">.</span>

<table class="mapping glossary">
  <thead><tr>{head}</tr></thead>
  <tbody>
{chr(10).join(rows)}
  </tbody>
</table>

<!--
{slide["notes"][i]}
-->
"""


def main():
    for lang in ("de", "en"):
        (BASE / lang / "130_section-glossar.md").write_text(SECTION[lang])
        for s in SLIDES:
            (BASE / lang / s["file"]).write_text(render(s, lang))
    files = ["130_section-glossar.md"] + [s["file"] for s in SLIDES]
    print("\n".join(files))


if __name__ == "__main__":
    main()
