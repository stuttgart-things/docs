---
layout: default
num: '01 · Lizenzierung'
meta: 'Thema 1 · Architektur & Installation'
---

<div class="page-label">01 · Lizenzierung</div>

# Lizenz = <span class="accent">Secret</span><span class="dot">.</span>

````md magic-move
```bash
# Bei der Installation: Lizenzdatei als Helm-Value (Klartext oder base64)
helm upgrade --install k10 kasten/k10 --namespace kasten-io --version 9.0.12 \
  -f values.yaml \
  --set-file license=./kasten-enterprise.lic
```

```bash
# Nachträglich / Verlängerung / Node-Erweiterung: weiteres Secret mit Key "license"
kubectl create secret generic k10-license-2027 -n kasten-io \
  --from-file=license=./kasten-enterprise.lic

# Alte Lizenz entfernen = Secret löschen – kein Pod-Restart nötig
kubectl delete secret k10-license-2026 -n kasten-io
```

```bash
# Status: Spalte LICENSE im Report (Reports müssen aktiviert sein)
kubectl get reports.reporting.kio.kasten.io -n kasten-io
kubectl get reports.reporting.kio.kasten.io <report> -n kasten-io \
  -o jsonpath='{.results.licensing}{"\n"}'   # type, expiry, nodeCount, nodeLimit, status

# Alerting (Prometheus): 1 = compliant, 0 = nicht compliant
metering_license_compliance_status
```
````

<v-clicks>
<ul class="tips">
  <li>Free Edition ist eingebaut: 50 Worker-Nodes für 30 Tage, danach 5 – Lizenz-Secrets stapeln sich, K10 prüft alle periodisch</li>
  <li>Ungültig (z. B. Node-Limit überschritten): manuelle Actions + neue Policies gesperrt, geplante laufen 30 Tage Grace weiter</li>
  <li>Air-Gapped: <code>metering.mode=airgap</code>, sonst „Unable to validate license“ – Multi-Cluster: Lizenz am Primary, Pool für alle</li>
  <li><Ocp /> Operator bringt die Free-Lizenz mit; RHMP-Listings (PAYGO/Term) sind seit 8.0.11 entfernt → Lizenz wie oben als Secret</li>
</ul>
</v-clicks>

<!--
Frage "Gibt es eine eigene CLI?" → Nein. Lizenzen sind Kubernetes-Secrets im K10-Namespace mit dem Key "license";
Verwaltung per Helm-Value, kubectl oder Dashboard (Settings → Licenses: Text einfügen oder .lic hochladen).
Die Kasten-CLIs k10tools (Debug/Primer) und k10multicluster (Multi-Cluster-Bootstrap) haben keine Lizenz-Kommandos
(k10tools-Doku 9.0.12 durchsucht). Status: Report-CR, Prometheus-Metrik, Dashboard.

Verifiziert gegen docs.kasten.io 9.0.12 (install/advanced, operating/reporting, api/reports, operating/monitoring,
install/offline, multicluster/concepts/license, releasenotes) und Chart 9.0.12:
- Helm: --set license=<text> bzw. --set-file license=<datei>. Chart (_helpers.tpl k10.getlicense): ist der Wert
  nicht base64, kodiert das Chart ihn selbst; landet im Secret k10-license (data.license).
  Ohne license-Value legt das Chart die eingebettete Free-Lizenz in k10-license an (+ ggf. k10-trial-license).
- Weitere Lizenzen: beliebiger Secret-Name im K10-Namespace, Feld "license". Mehrere Secrets gleichzeitig erlaubt,
  K10 prüft periodisch, ob eine gültig ist; "Enterprise license node limits now stack". Kein Restart nötig.
- Free Edition: max. 50 Worker-Nodes in den ersten 30 Tagen, danach 5; für die Free-Lizenz ggf. regelmäßige Updates
  nötig, um im 6-Monats-Supportfenster zu bleiben.
- Grace Period: Enterprise 30 Tage (seit 8.0.x, vorher 50), Trial ohne Grace. Bei ungültiger Lizenz: manuelle Actions
  und neue Policies gesperrt, geplante Policies laufen weiter; nach Ablauf keine neuen Jobs mehr. Zeiten im
  ungültigen Zustand werden von späteren Grace Periods abgezogen. Trial-Evaluierung: 60 Tage.
- Node-Usage der letzten zwei Monate: Settings → Licenses; Prometheus node_usage_history{timePeriod="YYYYMM"}.
- Report (reporting.kio.kasten.io/v1alpha1, Developer Preview!): results.licensing.{type, expiry, nodeCount,
  nodeLimit, status}; kubectl get reports zeigt Spalte LICENSE. Reports: Usage & Reports → Enable Reports
  (legt eine Report-Policy an).
- Air-Gapped: --set metering.mode=airgap; ohne: "Unable to validate license", Logs "License check failed",
  Metering-Service startet nach 24 h ohne Internet neu.
- Multi-Cluster: Lizenz am Primary, Leases (1 h gültig) an Secondaries; überschüssige Kapazität der Secondaries
  geht in den Pool. Primary braucht eine Ingress, die die Secondaries erreichen.
- OpenShift: Operator "bundled with the Kasten free license" (5 Nodes), Enterprise-Lizenz darüber.
  Release Notes 8.0.11: nach Schließung des Red Hat Marketplace (April 2025) keine Lizenzkäufe dort mehr;
  Enterprise Term/PAYGO-Listings aus dem OperatorHub entfernt (kasten-k10-operator-paygo-rhmp-bundle /
  -term-rhmp-bundle) → KB4774. Der Hinweis zur Fehlermeldung "Unable to validate Red Hat Marketplace license"
  auf der Operator-Seite betrifft nur Alt-Installationen der PAYGO-Edition.

Idee Alerting: PrometheusRule auf metering_license_compliance_status == 0 (→ Thema 10).
-->
