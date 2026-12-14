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
src: ./slides/de/11_architektur.md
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
src: ./slides/de/30_section-export.md
---

---
src: ./slides/de/31_export-mechanik.md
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
src: ./slides/de/42_policy-presets.md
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
src: ./slides/de/100_section-betrieb.md
---

---
src: ./slides/de/101_metriken.md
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
src: ./slides/de/110_abschluss.md
---
