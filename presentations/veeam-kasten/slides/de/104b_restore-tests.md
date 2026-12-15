---
layout: default
num: '10 · Restore-Tests'
meta: 'Thema 10 · Betrieb'
---

<div class="page-label">10 · Restore-Tests</div>

# Ein Backup ohne Restore ist eine <span class="accent">Hoffnung</span><span class="dot">.</span>

```mermaid
flowchart LR
  T["Zeitplan<br/>nachts / wöchentlich"] --> R["Restore neuester<br/>Export → Test-Namespace<br/>oder Test-Cluster"]
  R --> H{"Workloads<br/>healthy?"}
  H -->|ja| V["Verifikations-Job<br/>Tabellen · Zeilen ·<br/>neuester Eintrag"]
  V -->|ok| C["aufräumen"]
  H -->|nein| A["Alert"]
  V -->|Abweichung| A
```

<v-clicks>
<ul class="tips">
  <li>Kasten meldet nur „Restore durchgelaufen“ – ob die <b>Daten</b> stimmen, prüft ein eigener Job (DB abfragen, Datei-Stichproben)</li>
  <li>Eingebaut und planbar: Import-Policy mit <code>restore</code>-Action auf einem Test-Cluster · <code>ValidateAction</code> prüft das Repository</li>
  <li>1–2× im Jahr echte DR-Übung mit Menschen, Zeitmessung und Protokoll – Nachweis fürs Audit</li>
</ul>
</v-clicks>

<!--
Größte Lücke in vielen Umgebungen: es wurde nie zurückgespielt.

Docs 9.0.12: Eine eingebaute „Restore-Test-Policy“ für denselben Cluster gibt es nicht.
Bausteine:
1. Test-Cluster (oder zweiter Cluster): Import-Policy mit importParameters + restore-Action (restoreParameters.targetNamespace)
   – stündlich/täglich, holt die neuesten Exporte und stellt sie wieder her (Thema 9, Export/Import). Echter Test des Exports
   inkl. Passkey/receiveString.
2. Gleicher Cluster: CronJob (Muster wie restore-latest.sh, Thema 9) → RestoreAction in shop-restoretest; Fallen beachten
   (Ingress-Hostnamen, externe Verbindungen, Jobs → Transforms/Filter, Thema 7/8). Danach Namespace löschen.
3. ValidateAction auf einen exportierten RestorePoint: Metadata Only (verifyFilesPercent: 0) oder Full Data Scan (100) –
   prüft die Lesbarkeit im Repository, keinen App-Start. Manuell anlegbar.
   Im Testcluster geprüft (K10 9.0.12, 2026-12-15): manuelle ValidateAction auf exportierten RestorePoint mit volumeDataCheckOptions.verifyFilesPercent: "100"
   (String!) → Complete, Ergebnis je Volume in status.actionDetails.volumeDataCheckResult (errCount, readFileCount).
   Eine Policy mit `- action: validate` wird angenommen (validation Success), Kasten sortiert sie vor den Export – es entsteht
   aber keine ValidateAction. Nicht dokumentiert → für Restore-Tests nicht darauf bauen; ggf. Veeam-Support fragen.
Verifikation (Beispiele): psql -c "select count(*) from orders" gegen Erwartungswert; max(created_at) >= gestern;
sha256sum-Stichproben bei Dateien. Fehlschlag → Exit-Code ≠ 0 → kube_job_status_failed → Alert.
DR-Übung: Szenario (Cluster weg), Rollen, Zeitmessung RTO/RPO, Protokoll, Lessons learned – für Behörden-Audits (BSI-Grundschutz CON.3) relevant.
-->
