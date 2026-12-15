---
layout: default
num: 'S2 · Granular Restore'
meta: 'Thema 11 · Praxis-Szenarien'
---

<div class="page-label">S2 · Granular Restore</div>

# Nur zurückholen, was <span class="accent">kaputt</span> ist<span class="dot">.</span>

<table class="mapping" style="margin-bottom: 18px;">
  <thead><tr><th style="width: 22%">Demo</th><th style="width: 38%">Vorfall</th><th style="width: 40%">Ergebnis</th></tr></thead>
  <tbody>
    <tr><td class="col-aspect">1 · Nur ConfigMap</td><td>Config überschrieben, danach neue Datei ins Volume</td><td>Config wieder original · neue Datei bleibt · kein Pod-Neustart</td></tr>
    <tr><td class="col-aspect">2 · Nur PVC</td><td><code>customers.db</code> gelöscht, gewollte Config-Änderung danach</td><td>Daten mit gleicher <code>sha256</code> · Config-Änderung bleibt</td></tr>
    <tr><td class="col-aspect">3 · Namespace</td><td><code>kubectl delete ns</code> – Restore Points mit weg</td><td>alles zurück aus dem Export, Daten identisch</td></tr>
  </tbody>
</table>

```yaml
spec:
  overwriteExisting: true        # ohne: vorhandenes Objekt wird NICHT ersetzt
  filters:
    includeResources:            # dieselben Matcher wie in der Policy
    - { version: v1, resource: configmaps, name: app-config }      # Demo 1
  # - { version: v1, resource: persistentvolumeclaims, name: data } # Demo 2
```

<v-clicks>
<ul class="tips">
  <li>Granular heißt <b>pro Ressource</b>, nicht pro Datei: ein PVC kommt als Ganzes zurück</li>
  <li>PVC im Filter: K10 skaliert die Workloads, die ihn mounten, herunter und wieder hoch</li>
</ul>
</v-clicks>

<!--
Im Lab getestet (K10 9.0.12), alle drei Demos Complete.
Manifeste: showcase-Repo kasten/granular-restore (05-restore-configmap-only, 06-restore-pvc-only,
07-restorepoint-from-content, 08-restore-namespace).

Filter-Regeln (aus dem Test):
- Matcher: group / version / resource / name oder matchLabels; leere Felder matchen alles. excludeResources = Gegenteil.
- Ohne overwriteExisting: true wird ein existierendes Objekt nicht ersetzt – der Restore ist dann "Complete", ändert aber nichts.
- PVC-Filter stellt keine Deployments wieder her, Deployment-Filter keine PVCs (siehe auch Thema 07 Restore-Varianten).
- Für einzelne Dateien: daneben restoren und kopieren oder FileRecoverySession (Thema 07).

Testanwendung: ConfigMap app-config (Marker als env in Deployment web), Secret, PVC data + Deployment writer,
der einmalig 10 MiB customers.db + sha256 schreibt.

Lab-Hinweis Storage: Im Lab lief das auf einem NFS-CSI-Export ohne .snapshot-Verzeichnis. Ein NAS-Share, das ein
read-only .snapshot-Verzeichnis in jedes Volume legt, lässt den Restore der Volume-Daten scheitern
(chtimes .snapshot: read-only file system). Block-CSI (z. B. Ceph RBD aus ODF) hat kein solches Verzeichnis.
<Ocp label="ODF" /> ⚠️ prüfen: CephFS hat ein verstecktes .snap-Verzeichnis – ob K10 es beim Filesystem-Export mitnimmt, im Cluster testen.
-->
