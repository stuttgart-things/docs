---
layout: default
num: '10 · Werkzeuge'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Werkzeuge</div>

# Keine Backup-CLI – <span class="accent">kubectl</span> und CRs<span class="dot">.</span>

```bash
# k10tools – Checks & Diagnose (Image passend zur Kasten-Version)
k10tools primer                                  # Cluster-Check: CSI, Snapshot-Klassen, RBAC
k10tools primer storage check csi -s <sc>        # Roundtrip PVC → Snapshot → Restore
k10tools debug backupactions -n shop             # Details fehlgeschlagener Backups
k10tools repository inventory                    # read-only: was liegt im Repository?
k10tools k10genericbackup inject -n shop         # Sidecar für Generic Storage Backup

# kanctl – Kanister: Blueprints testen, ohne Kasten-Policy
kanctl create actionset --action backup --namespace kasten-io \
  --blueprint postgres-bp --statefulset shop/postgres --profile kasten-io/kanister-s3
```

<v-clicks>
<ul class="tips">
  <li>Erster Check in einer bestehenden Umgebung: <code>k10tools primer</code> – findet fehlende Snapshot-Klassen und Annotationen</li>
  <li>Bedienung im Alltag: Policies, RunActions, RestoreActions per <code>kubectl</code> und Git – das Dashboard zeigt denselben Zustand</li>
</ul>
</v-clicks>

<!--
Docs 9.0.12 (operating/k10tools): primer (auth check oidc, gvs-cluster-check, storage connect {azure,gcs,pwx,s3,vbr,vsphere},
storage check {csi,awsebs,azure,gcepd,vsphere,blockmount}, vsphere-config, upgrade), debug (auth, catalog size,
backupactions, node, applications, ca-certificate), repository (inventory read-only; cleanup löscht Waisen, -d dry run),
k10genericbackup (inject, uninject), openshift (prepare-install, extract-certificates), provider-snapshots, frs.
Aufruf meist als Pod: kubectl run k10tools --image=gcr.io/kasten-images/k10tools:9.0.12 … bzw. k10_primer.sh (Thema 1).
⚠️ prüfen: genaue Flags von k10tools primer storage check csi (-s) und debug backupactions (-n) in der eingesetzten Version (k10tools <cmd> --help).

kanctl: CLI aus dem Kanister-Projekt (github.com/kanisterio/kanister) – ActionSets erzeugen und Blueprints validieren
(kanctl validate). In Kasten-Umgebungen nur zum Entwickeln/Debuggen von Blueprints; im Betrieb steuert Kasten die ActionSets.
Flag-Syntax: --statefulset <ns>/<name>, --profile <ns>/<name> (Kanister-Profile-CR, nicht das Kasten-Location-Profile)
→ ⚠️ prüfen gegen die kanctl-Version.
k10multicluster: Primary/Secondary-Setup (Thema 9 / Glossar).
-->
