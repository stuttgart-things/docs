---
theme: default
title: Veeam Kasten – Technical Deep Dive
info: Veeam Kasten (K10) · Technical Deep Dive · Kubernetes generisch, OpenShift-Besonderheiten markiert
highlighter: shiki
lineNumbers: false
drawings:
  persist: false
transition: slide-left
mdc: true
download: false
record: false
contextMenu: false
toc: false
canvasWidth: 1920
aspectRatio: '16/9'
defaults:
  hideInToc: true
fonts:
  sans: Inter
  serif: Inter
  mono: JetBrains Mono
colorSchema: light
layout: cover
class: 'slide-cover'
num: 'Cover'
meta: 'Veeam Kasten 9.0.x'
---

<div class="topline">Technical Deep Dive · Kubernetes Data Protection</div>

<div class="kicker">Veeam Kasten (K10)</div>

<h1>Kasten in der <span class="accent">Tiefe</span><span class="dot">.</span></h1>

<p class="sub">
  Architektur, Policies, Kanister, Restore &amp; DR —<br/>
  generisch für Kubernetes, OpenShift-Besonderheiten <Ocp label="markiert" />
</p>

<!--
Zielgruppe: Kollegen beim Kunden, Kasten ist teilweise schon im Einsatz → keine Grundlagen.
Das Deck ist gleichzeitig Nachschlagewerk: alle Snippets sind zum Kopieren gedacht.

Konvention:
- Basis ist generisches Kubernetes (kubectl, Helm, Ingress).
- OpenShift-spezifische Inhalte tragen das rote OpenShift-Badge; ganze OpenShift-Folien
  zusätzlich einen roten Rand links (class: is-ocp). Dort wird `oc` statt `kubectl` verwendet.

Versionsstand (verifiziert gegen das zertifizierte OpenShift-Operator-Bundle,
github.com/redhat-openshift-ecosystem/certified-operators → operators/k10-kasten-operator-rhmp):
- neuestes Bundle: 9.0.12, Channel "stable"
- unterstützte OCP-Versionen laut Bundle: v4.14 – v5.0 (com.redhat.openshift.versions)

⚠️ prüfen: Stand beim Kunden (Kasten-Version, K8s-/OCP-Version) vor dem Termin abfragen.
Release Notes: https://docs.kasten.io/latest/releasenotes.html
-->

---
src: ./slides/de/00_agenda.md
---

---
src: ./slides/de/01_k8s-vs-openshift.md
---

---
src: ./slides/de/10_section-architektur.md
---

---
src: ./slides/de/10b_snapshot-kein-backup.md
---

---
src: ./slides/de/11_architektur.md
---

---
src: ./slides/de/11b_ressourcen-landkarte.md
---

---
src: ./slides/de/12_install-helm.md
---

---
src: ./slides/de/13_install-operator.md
---

---
src: ./slides/de/14_primer.md
---

---
src: ./slides/de/15_csi-snapshots.md
---

---
src: ./slides/de/16_storage-arten.md
---

---
src: ./slides/de/16b_nfs-ohne-snapshots.md
---

---
src: ./slides/de/17_lizenzierung.md
---

---
src: ./slides/de/20_section-profiles.md
---

---
src: ./slides/de/21_location-profile.md
---

---
src: ./slides/de/22_object-lock.md
---

---
src: ./slides/de/23_immutability-grenzen.md
---

---
src: ./slides/de/23b_ransomware.md
---

---
src: ./slides/de/23c_veeam-repository.md
---

---
src: ./slides/de/30_section-export.md
---

---
src: ./slides/de/31_export-mechanik.md
---

---
src: ./slides/de/31b_pvc-daten.md
---

---
src: ./slides/de/32_export-storageclass.md
---

---
src: ./slides/de/33_ceph.md
---

---
src: ./slides/de/40_section-policies.md
---

---
src: ./slides/de/41_policy-anatomie.md
---

---
src: ./slides/de/41b_retention.md
---

---
src: ./slides/de/41c_ad-hoc-backup.md
---

---
src: ./slides/de/42_policy-presets.md
---

---
src: ./slides/de/42b_plattform-vs-team.md
---

---
src: ./slides/de/43_policy-as-code.md
---

---
src: ./slides/de/44_gitops-argocd.md
---

---
src: ./slides/de/45_gitops-flux.md
---

---
src: ./slides/de/50_section-kanister.md
---

---
src: ./slides/de/51_hooks-app-konsistent.md
---

---
src: ./slides/de/52_logische-backups.md
---

---
src: ./slides/de/53_blueprint-lifecycle.md
---

---
src: ./slides/de/60_section-bindings.md
---

---
src: ./slides/de/61_binding-selektoren.md
---

---
src: ./slides/de/62_binding-operator.md
---

---
src: ./slides/de/70_section-restore.md
---

---
src: ./slides/de/71_restoreaction.md
---

---
src: ./slides/de/71b_restore-fallen.md
---

---
src: ./slides/de/72_restore-varianten.md
---

---
src: ./slides/de/73_file-recovery.md
---

---
src: ./slides/de/80_section-transforms.md
---

---
src: ./slides/de/81_transformset.md
---

---
src: ./slides/de/82_transforms-anwenden.md
---

---
src: ./slides/de/90_section-dr.md
---

---
src: ./slides/de/91_kdr-aktivieren.md
---

---
src: ./slides/de/92_kdr-restore.md
---

---
src: ./slides/de/93_export-import.md
---

---
src: ./slides/de/93b_gitops-dr-grundsatz.md
---

---
src: ./slides/de/93c_gitops-dr-flux.md
---

---
src: ./slides/de/93d_gitops-dr-argo.md
---

---
src: ./slides/de/100_section-betrieb.md
---

---
src: ./slides/de/101_metriken.md
---

---
src: ./slides/de/101b_export-alerts.md
---

---
src: ./slides/de/102_ocp-alerts.md
---

---
src: ./slides/de/103_reports.md
---

---
src: ./slides/de/104_troubleshooting.md
---

---
src: ./slides/de/104b_restore-tests.md
---

---
src: ./slides/de/104c_werkzeuge.md
---

---
src: ./slides/de/120_section-szenarien.md
---

---
src: ./slides/de/121_szenarien-uebersicht.md
---

---
src: ./slides/de/122_s1-ressourcen.md
---

---
src: ./slides/de/123_s2-granular-filter.md
---

---
src: ./slides/de/124_s2-granular-schritte.md
---

---
src: ./slides/de/125_s3-postgres-ablauf.md
---

---
src: ./slides/de/126_s3-postgres-schritte.md
---

---
src: ./slides/de/127_s4-vault-warum.md
---

---
src: ./slides/de/128_s4-vault-restore-logik.md
---

---
src: ./slides/de/129_s4-vault-schritte.md
---

---
src: ./slides/de/109_top-tipps-1.md
---

---
src: ./slides/de/109b_top-tipps-2.md
---

---
src: ./slides/de/110_abschluss.md
---

---
src: ./slides/de/130_section-glossar.md
---

---
src: ./slides/de/131_glossar-api-gruppen.md
---

---
src: ./slides/de/132_glossar-begriffe-1.md
---

---
src: ./slides/de/133_glossar-begriffe-2.md
---

---
src: ./slides/de/134_glossar-config.md
---

---
src: ./slides/de/135_glossar-config-sicherheit.md
---

---
src: ./slides/de/136_glossar-actions-1.md
---

---
src: ./slides/de/137_glossar-actions-2.md
---

---
src: ./slides/de/138_glossar-apps-daten.md
---

---
src: ./slides/de/139_glossar-dr-kanister.md
---

---
src: ./slides/de/140_glossar-multicluster.md
---
