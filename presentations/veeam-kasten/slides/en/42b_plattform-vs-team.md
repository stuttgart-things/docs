---
layout: default
num: '04 · Responsibilities'
meta: 'Topic 4 · Policies & Policy-as-Code'
---

<div class="page-label">04 · Platform vs. app team</div>

# The platform provides, the team <span class="accent">labels</span><span class="dot">.</span>

<div style="display: grid; grid-template-columns: 1fr 230px; gap: 28px; align-items: center; margin-top: 14px;">
<div>
<div class="surface" style="padding: 16px 22px;">
<div class="eyebrow" style="font-size: 15px; margin-bottom: 10px;">App teams · only set the label</div>
<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;"><code>ns shop</code><br/><code>backup: hourly</code></div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;"><code>ns crm</code><br/><code>backup: daily</code></div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;"><code>ns db-team</code><br/><code>backup: hourly</code><br/>+ own Blueprint</div>
</div>
</div>
<div style="text-align: center; font-size: 17px; color: var(--fg-faint); margin: 6px 0;">↓ label on the namespace ↓</div>
<div class="surface" style="padding: 16px 22px;">
<div class="eyebrow" style="font-size: 15px; margin-bottom: 10px;">Platform · provides</div>
<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;">StorageClass +<br/>VolumeSnapshotClass</div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;">Kasten +<br/>snapshot controller</div>
<div class="surface-accent" style="padding: 14px 18px; text-align: center; font-size: 19px; line-height: 1.35;">Profile + Secret ·<br/>policies per service class</div>
</div>
</div>
</div>
<div style="text-align: center;">
<div style="font-size: 17px; color: var(--fg-faint); margin-bottom: 8px;">→ export · immutable →</div>
<div class="surface-accent" style="padding: 26px 14px; font-size: 19px; line-height: 1.4;"><b>S3</b><br/>separate administration</div>
</div>
</div>

<v-clicks>
<ul class="tips">
  <li>Platform: Kasten, snapshot CRDs/controller, VolumeSnapshotClass with annotation, S3 secret + profile, standard policies as service classes incl. export &amp; retention</li>
  <li>App team: sets the label – and owns everything that needs app knowledge: databases, Blueprints, restore verification</li>
</ul>
</v-clicks>

<!--
Service classes = one policy per label value (or PolicyPreset + Policy, previous slide), selector on a namespace label:
  selector:
    matchLabels: { backup: hourly }
Namespace labels can be used in policy selectors (Kasten matches labels of the app's namespace).
Verified in the test cluster (K10 9.0.12, 2026-12-15): matchLabels on a self-set namespace label selects the namespace. Caution: a restored clone
inherits the source namespace's labels and therefore also falls under the policy.

Split:
- Platform: operating Kasten, storage, snapshot classes, Location Profiles, standard policies, monitoring/alerting,
  Kasten DR, import preparation (receiveString, passkey in the vault).
- App team: set the label, application-consistent protection (Blueprint/BlueprintBinding, Topic 5/6), restore tests with
  data verification (Topic 10), restores in their own namespace (RBAC: k10-basic / k10-ns-admin).
-->
