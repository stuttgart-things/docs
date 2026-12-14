---
layout: default
num: '05 · Logische Backups'
meta: 'Thema 5 · Kanister & Blueprints'
---

<div class="page-label">05 · Logische Backups</div>

# Dump statt Snapshot – mit <span class="accent">kando</span><span class="dot">.</span>

````md magic-move
```yaml
actions:
  backup:                            # ersetzt den PVC-Snapshot dieses StatefulSets
    kind: StatefulSet
    outputArtifacts:
      pgBackup:
        kopiaSnapshot: "{{ .Phases.pgDump.Output.kopiaOutput }}"
    phases:
    - func: MultiContainerRun        # init: mkfifo · background: pg_dumpall > /tmp/data
      name: pgDump
      args:
        outputCommand:
        - bash
        - -c
        - |
          cat /tmp/data | kando location push --profile '{{ toJson .Profile }}' \
            --path backup.sql --output-name kopiaOutput -
```

```yaml
  restore:                           # Kasten legt nur den PVC an – Daten bringt der Blueprint
    kind: StatefulSet
    inputArtifactNames: [pgBackup]
    phases:
    - func: MultiContainerRun        # background: kando pull > /tmp/data · output: psql
      name: pgRestore
      args:
        backgroundCommand:
        - bash
        - -c
        - |
          kando location pull --profile '{{ toJson .Profile }}' --path backup.sql \
            --kopia-snapshot '{{ .ArtifactsIn.pgBackup.KopiaSnapshot }}' - > /tmp/data
```

```yaml
  delete:                            # beim Retire des Restore Points
    inputArtifactNames: [pgBackup]
    phases:
    - func: KubeTask
      name: deleteDump
      args:
        image: ghcr.io/kanisterio/kanister-tools:0.120.0
        namespace: "{{ .Namespace.Name }}"
        command:
        - bash
        - -c
        - |
          kando location delete --profile '{{ toJson .Profile }}' --path backup.sql \
            --kopia-snapshot '{{ .ArtifactsIn.pgBackup.KopiaSnapshot }}'
```
````

<v-clicks>
<ul class="tips">
  <li>Ohne <code>backupParameters.profile</code> in der Policy kein <code>.Profile</code> – logische Blueprints brauchen ein Location Profile</li>
  <li>Ohne <code>delete</code>-Action bleiben Dumps im Bucket liegen, wenn Restore Points auslaufen</li>
  <li><code>kanister-tools</code>-Tag passend zur Kasten-Version pinnen – Doku-Blueprints nutzen <code>.Options.kanisterImage</code></li>
</ul>
</v-clicks>

<!--
Auszug aus dem Doku-Blueprint postgres-bp (kanister/postgresql/install_logical, docs.kasten.io 9.0.12) –
vollständige Datei dort; ausgelassen: objects (pgSecret), initImage/initCommand (mkfifo), backgroundImage
postgres:17-bookworm + pg_dumpall, outputImage kanister-tools, Restore-outputCommand psql.
Die kando-Aufrufe und Artefakt-Templates sind wörtlich übernommen (nur Zeilenumbruch und bash-Flags gekürzt;
Doku nutzt bash -o errexit -o pipefail -c).
- outputArtifacts.<name>.kopiaSnapshot ← Output von kando --output-name; restore/delete lesen es über
  inputArtifactNames + .ArtifactsIn.<name>.KopiaSnapshot.
- Logische Blueprints (action-names): backup läuft statt PVC-Snapshots; restore statt PVC-Restore – Kasten
  stellt PVC-Manifeste wieder her, befüllt die Volumes aber nicht.
- delete läuft beim Retire (Helm timeout.retire, Default 45 min).
- api/policies: backupParameters.profile = "Profile used for Kanister-enabled operations and Generic Storage
  Backups" – nicht erlaubt mit PolicyPreset (dann aus dem Preset). VBR als Profile für Blueprint-Backups wird
  nicht unterstützt (kanister/hooks).
- Image: Doku-Template '{{if index .Options "kanisterImage" }}…{{else}}ghcr.io/kanisterio/kanister-tools:0.120.0{{end}}';
  für PostgreSQL ≤ 14 kanister-tools 0.85.0. ⚠️ prüfen: passender Tag zur Kasten-Version beim Kunden
  (Kasten-Version unbekannt).
- Air-gapped: kanister-tools + DB-Image in die interne Registry spiegeln.
Logisch vs. Snapshot: logisch = portabel (andere StorageClass/Cluster, Versionssprung), aber langsamer und ohne
Dedupe über Volumes; Snapshot + Hooks = schneller, gleicher Storage-Typ nötig.
-->
