---
theme: default
title: Veeam Kasten – Technical Deep Dive
info: Veeam Kasten (K10) · Technical Deep Dive · generic Kubernetes, OpenShift specifics highlighted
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

<h1>Kasten in <span class="accent">depth</span><span class="dot">.</span></h1>

<p class="sub">
  Architecture, policies, Kanister, restore &amp; DR —<br/>
  generic Kubernetes, OpenShift specifics <Ocp label="highlighted" />
</p>

<!--
Audience: colleagues at the customer who already use Kasten in parts → no basics.
The deck doubles as a reference: all snippets are meant to be copied.

Conventions:
- The baseline is generic Kubernetes (kubectl, Helm, Ingress).
- OpenShift-specific content carries the red OpenShift badge; whole OpenShift slides also get a red
  left border (class: is-ocp). Those use `oc` instead of `kubectl`.

Version baseline (verified against the certified OpenShift operator bundle,
github.com/redhat-openshift-ecosystem/certified-operators → operators/k10-kasten-operator-rhmp):
- latest bundle: 9.0.12, channel "stable"
- supported OCP versions per bundle: v4.14 – v5.0 (com.redhat.openshift.versions)

⚠️ verify: ask for the customer's versions (Kasten, Kubernetes/OCP) before the session.
Release notes: https://docs.kasten.io/latest/releasenotes/
-->

---
src: ./slides/en/00_agenda.md
---

---
src: ./slides/en/01_k8s-vs-openshift.md
---

---
src: ./slides/en/10_section-architektur.md
---

---
src: ./slides/en/10b_snapshot-kein-backup.md
---

---
src: ./slides/en/11_architektur.md
---

---
src: ./slides/en/11b_ressourcen-landkarte.md
---

---
src: ./slides/en/12_install-helm.md
---

---
src: ./slides/en/13_install-operator.md
---

---
src: ./slides/en/14_primer.md
---

---
src: ./slides/en/15_csi-snapshots.md
---

---
src: ./slides/en/16_storage-arten.md
---

---
src: ./slides/en/16b_nfs-ohne-snapshots.md
---

---
src: ./slides/en/17_lizenzierung.md
---

---
src: ./slides/en/20_section-profiles.md
---

---
src: ./slides/en/21_location-profile.md
---

---
src: ./slides/en/22_object-lock.md
---

---
src: ./slides/en/23_immutability-grenzen.md
---

---
src: ./slides/en/23b_ransomware.md
---

---
src: ./slides/en/23c_veeam-repository.md
---

---
src: ./slides/en/30_section-export.md
---

---
src: ./slides/en/31_export-mechanik.md
---

---
src: ./slides/en/31b_pvc-daten.md
---

---
src: ./slides/en/32_export-storageclass.md
---

---
src: ./slides/en/33_ceph.md
---

---
src: ./slides/en/40_section-policies.md
---

---
src: ./slides/en/41_policy-anatomie.md
---

---
src: ./slides/en/41b_retention.md
---

---
src: ./slides/en/41c_ad-hoc-backup.md
---

---
src: ./slides/en/42_policy-presets.md
---

---
src: ./slides/en/42b_plattform-vs-team.md
---

---
src: ./slides/en/43_policy-as-code.md
---

---
src: ./slides/en/44_gitops-argocd.md
---

---
src: ./slides/en/45_gitops-flux.md
---

---
src: ./slides/en/50_section-kanister.md
---

---
src: ./slides/en/51_hooks-app-konsistent.md
---

---
src: ./slides/en/52_logische-backups.md
---

---
src: ./slides/en/53_blueprint-lifecycle.md
---

---
src: ./slides/en/60_section-bindings.md
---

---
src: ./slides/en/61_binding-selektoren.md
---

---
src: ./slides/en/62_binding-operator.md
---

---
src: ./slides/en/70_section-restore.md
---

---
src: ./slides/en/71_restoreaction.md
---

---
src: ./slides/en/71b_restore-fallen.md
---

---
src: ./slides/en/72_restore-varianten.md
---

---
src: ./slides/en/73_file-recovery.md
---

---
src: ./slides/en/80_section-transforms.md
---

---
src: ./slides/en/81_transformset.md
---

---
src: ./slides/en/82_transforms-anwenden.md
---

---
src: ./slides/en/90_section-dr.md
---

---
src: ./slides/en/91_kdr-aktivieren.md
---

---
src: ./slides/en/92_kdr-restore.md
---

---
src: ./slides/en/93_export-import.md
---

---
src: ./slides/en/93b_gitops-dr-grundsatz.md
---

---
src: ./slides/en/93c_gitops-dr-flux.md
---

---
src: ./slides/en/93d_gitops-dr-argo.md
---

---
src: ./slides/en/100_section-betrieb.md
---

---
src: ./slides/en/101_metriken.md
---

---
src: ./slides/en/101b_export-alerts.md
---

---
src: ./slides/en/102_ocp-alerts.md
---

---
src: ./slides/en/103_reports.md
---

---
src: ./slides/en/104_troubleshooting.md
---

---
src: ./slides/en/104b_restore-tests.md
---

---
src: ./slides/en/104c_werkzeuge.md
---

---
src: ./slides/en/120_section-szenarien.md
---

---
src: ./slides/en/121_szenarien-uebersicht.md
---

---
src: ./slides/en/122_s1-ressourcen.md
---

---
src: ./slides/en/123_s2-granular-filter.md
---

---
src: ./slides/en/124_s2-granular-schritte.md
---

---
src: ./slides/en/125_s3-postgres-ablauf.md
---

---
src: ./slides/en/126_s3-postgres-schritte.md
---

---
src: ./slides/en/127_s4-vault-warum.md
---

---
src: ./slides/en/128_s4-vault-restore-logik.md
---

---
src: ./slides/en/129_s4-vault-schritte.md
---

---
src: ./slides/en/109_top-tipps-1.md
---

---
src: ./slides/en/109b_top-tipps-2.md
---

---
src: ./slides/en/110_abschluss.md
---

---
src: ./slides/en/130_section-glossar.md
---

---
src: ./slides/en/131_glossar-api-gruppen.md
---

---
src: ./slides/en/132_glossar-begriffe-1.md
---

---
src: ./slides/en/133_glossar-begriffe-2.md
---

---
src: ./slides/en/134_glossar-config.md
---

---
src: ./slides/en/135_glossar-config-sicherheit.md
---

---
src: ./slides/en/136_glossar-actions-1.md
---

---
src: ./slides/en/137_glossar-actions-2.md
---

---
src: ./slides/en/138_glossar-apps-daten.md
---

---
src: ./slides/en/139_glossar-dr-kanister.md
---

---
src: ./slides/en/140_glossar-multicluster.md
---
