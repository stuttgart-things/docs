---
layout: default
num: '01 · Resource map'
meta: 'Topic 1 · Architecture & Installation'
---

<div class="page-label">01 · Resource map</div>

# <span class="accent">Write</span> three objects, Kasten creates the rest<span class="dot">.</span>

```mermaid
flowchart LR
  subgraph own["Created by you · kasten-io · Git"]
    SEC["Secret<br/>S3 credentials"] --> PRO["Profile<br/>config.kio · endpoint, bucket"]
    PRO --> POL["Policy<br/>config.kio · selector, frequency,<br/>backup + export, retention"]
  end
  subgraph gen["Created by Kasten"]
    RUN["RunAction"] --> BA["BackupAction<br/>app namespace"]
    BA --> EA["ExportAction<br/>app namespace"]
    BA --> RP["RestorePoint<br/>app namespace · aggregated"]
    RP -.-> RPC["RestorePointContent<br/>cluster-scoped"]
  end
  POL -->|schedule / manual| RUN
  EA -->|Kopia repo| S3[("S3 bucket")]
```

<v-clicks>
<ul class="tips">
  <li>Everything under <code>actions.kio.kasten.io</code> and <code>apps.kio.kasten.io</code> is an aggregated API: visible via <code>kubectl get</code>, but not creatable via <code>apply</code> – exception: actions via <code>create</code></li>
  <li>RestorePoint = one backup state of the app, nothing is restored until a RestoreAction runs</li>
</ul>
</v-clicks>

<!--
Example for the slide (namespace with ConfigMaps, Deployment, Service, hourly + export):
selector only on the namespace, no further filters → all resources of the namespace are protected.
The full YAML (Secret → Profile → Policy → RunAction → RestoreAction) is in scenario S1 (Topic 11).

- Created by you: Secret (namespace kasten-io, keys aws_access_key_id / aws_secret_access_key),
  Profile (config.kio.kasten.io, Topic 2), Policy (config.kio.kasten.io, Topic 4).
- Created by Kasten: RunAction (per run, policy namespace), BackupAction and ExportAction in the app namespace,
  RestorePoint in the app namespace (apps.kio.kasten.io, aggregated from the catalog – not an etcd object),
  RestorePointContent cluster-scoped (stays even if the app namespace is deleted).
- Aggregated APIs (Topic 1, CRDs vs. aggregated APIs): actions can be created via kubectl create
  (generateName), RestorePoints only from a RestorePointContent (spec.restorePointContentRef), not freely via YAML.
- Glossary in the appendix: all 44 kinds with examples.
-->
