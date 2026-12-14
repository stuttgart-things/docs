---
layout: default
num: '05 · Logical backups'
meta: 'Topic 5 · Kanister & Blueprints'
---

<div class="page-label">05 · Logical backups</div>

# Dump instead of snapshot – with <span class="accent">kando</span><span class="dot">.</span>

````md magic-move
```yaml
actions:
  backup:                            # replaces the PVC snapshot of this StatefulSet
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
  restore:                           # Kasten only creates the PVC – the blueprint brings the data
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
  delete:                            # when the restore point is retired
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
  <li>No <code>backupParameters.profile</code> in the policy, no <code>.Profile</code> – logical blueprints need a location profile</li>
  <li>Without a <code>delete</code> action, dumps stay in the bucket when restore points expire</li>
  <li>Pin the <code>kanister-tools</code> tag to match the Kasten version – docs blueprints use <code>.Options.kanisterImage</code></li>
</ul>
</v-clicks>

<!--
Excerpt from the docs blueprint postgres-bp (kanister/postgresql/install_logical, docs.kasten.io 9.0.12) –
full file there; omitted: objects (pgSecret), initImage/initCommand (mkfifo), backgroundImage
postgres:17-bookworm + pg_dumpall, outputImage kanister-tools, restore outputCommand psql.
The kando calls and artifact templates are taken verbatim (only line breaks and bash flags shortened;
the docs use bash -o errexit -o pipefail -c).
- outputArtifacts.<name>.kopiaSnapshot ← output of kando --output-name; restore/delete read it via
  inputArtifactNames + .ArtifactsIn.<name>.KopiaSnapshot.
- Logical blueprints (action-names): backup runs instead of PVC snapshots; restore instead of PVC restore – Kasten
  restores PVC manifests but does not seed the volumes.
- delete runs on retire (Helm timeout.retire, default 45 min).
- api/policies: backupParameters.profile = "Profile used for Kanister-enabled operations and Generic Storage
  Backups" – not allowed with a PolicyPreset (then from the preset). VBR as profile for blueprint backups is
  not supported (kanister/hooks).
- Image: docs template '{{if index .Options "kanisterImage" }}…{{else}}ghcr.io/kanisterio/kanister-tools:0.120.0{{end}}';
  for PostgreSQL ≤ 14 kanister-tools 0.85.0. ⚠️ verify: matching tag for the customer's Kasten version
  (Kasten version unknown).
- Air-gapped: mirror kanister-tools + DB image into the internal registry.
Logical vs. snapshot: logical = portable (other StorageClass/cluster, version jump), but slower and without
dedupe across volumes; snapshot + hooks = faster, needs the same storage type.
-->
