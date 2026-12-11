# Platform offering maturity

How mature is a **single orderable offering** of an internal developer platform (a namespace, a bucket, a VM, a database)? This page proposes a maturity model for that question: six levels, seven axes, observable criteria per cell, a classification of the provisioning mode that caps how far an offering can go, how golden and silver paths fit in, and a short example of how an assessment reads.

It complements the platform-wide models (see [Prior art](#prior-art)). Those rate the platform organisation; this one rates what a user can order and what they can rely on afterwards.

## Why another model

Most platform reports stop at "self-service provisioning": a catalog, a form, a pull request. What happens after the order is rarely described: how the user gets access, how long the thing lives, whether it is backed up, what it may cost, what the platform promises. Scout24, introducing SLOs for its internal compute platform, wrote that they found no outside guidance for it.

The CNCF Platform Engineering Maturity Model rates *interfaces* up to "self-service" and "integrated services", but not the **offer itself**. The model below fills that gap.

## The six levels

```mermaid
flowchart LR
    L0["0 · Ad hoc<br/>ticket or mail,<br/>result depends on who does it"]
    L1["1 · Gatekept<br/>IaC and templates,<br/>run by the platform team"]
    L2["2 · Self-service<br/>catalog, form, validation,<br/>traceable path (PR / GitOps)"]
    L3["3 · Operated<br/>status, usage, notifications,<br/>teardown, access bound to the owner"]
    L4["4 · Contracted<br/>stated promise per offer,<br/>measured against it"]
    L5["5 · Product<br/>showback then chargeback,<br/>versioned offers, demand-driven"]
    L0 --> L1 --> L2 --> L3 --> L4 --> L5
```

The levels are cumulative. Each one answers a new question for the user:

| Level | Name | The user can … | Typical evidence |
| :---- | :--- | :------------- | :--------------- |
| 0 | Ad hoc | ask someone | tickets, chat threads, wiki pages that differ per person |
| 1 | Gatekept | get a reproducible result, after waiting | IaC modules, a request form that creates a ticket for the platform team |
| 2 | Self-service | order it themselves, within their rights | catalog, form with validation, order as a PR, role checks before ordering |
| 3 | Operated | follow, use and remove it without help | status and usage text after the order, notifications, self-service teardown, access and secrets for the owner |
| 4 | Contracted | know beforehand what is promised, and see it measured | stated lifetime, backup, sizes, rights, cluster binding per offer; SLOs per offer |
| 5 | Product | see what it costs and plan with it | cost per owner shown, later charged; offers versioned and deprecated; capacity and placement follow demand |

## The seven axes

A single level per offering hides too much. Rate each **axis** on its own: an organisation rarely moves through all of them at the same pace, and it does not need level 5 everywhere.

| Axis | 1 · Gatekept | 2 · Self-service | 3 · Operated | 4 · Contracted | 5 · Product |
| :--- | :----------- | :--------------- | :----------- | :------------- | :---------- |
| **Ordering channel** | request to the platform team | catalog, form or CLI, validated before ordering | one API for every client (portal, CLI, UI); the platform places the order | drafts from free text; agents order through MCP with the user's rights | ordering paths measured and improved by demand |
| **Lifecycle** | changes and removal by request | removal through the same path as the order | status after the order; teardown by the user; recovery of lost state | lifetime with warning and extension; notice before a cluster is retired | offers versioned; deprecation with a migration path |
| **Access and secrets** | platform team hands out access | access through a role on the target | secrets never in the order or in git; ask-the-platform-team as fallback | identity login (OIDC) per owner; otherwise a secret-store path readable by the owner (user or group) | access reviewed and expired automatically |
| **Contract** | implicit, in people's heads | prose in a README | usage text says how to use it | each offer states lifetime, backup, sizes, rights, cluster binding before ordering, kept with the order | contract includes cost and service levels; changes are versioned |
| **Approval and governance** | every request approved by hand | role-based: who may order what, where | rules: what merges automatically, what needs a human | approval through the API with rules per target | policies tuned by measured outcomes |
| **Measurement** | none | the order path is observable (PRs, logs) | health of targets and of each ordered thing is visible | SLOs per offer, reported to the owner | SLOs and cost drive the roadmap of offers |
| **Cost** | unknown | known to the platform team | owner label on every resource | cost shown per owner (showback) | cost charged per owner (chargeback), price per size tier |

Level 0 is "nothing of this exists" on every axis and is left out of the table.

## Provisioning mode

The levels and axes rate what a user experiences. They do not show **who does the work after the order**, and that decides how far an offering can go. Many organisations call "platform engineering" what is in fact a generated repository with Terraform code that the team runs on its own: self-service on the way in, and the team alone afterwards.

Classify the provisioning mode of each offering first:

| Mode | Example | Who runs it | Who holds state and credentials | Link to the platform afterwards |
| :--- | :------ | :---------- | :------------------------------ | :------------------------------ |
| **A · Guidance** | wiki page, module registry | the team | the team | none |
| **B · Scaffold and hand over** | portal template creates a repository with IaC code | the team | the team | none; each copy is a fork and drifts |
| **C · Maintained inheritance** | versioned modules referenced, not copied; update PRs sent to every repository | the team | the team | the platform proposes updates, the team applies them |
| **D · Ordered, team executes** | an order opens a PR in the team's repository, the team's pipeline applies it | the team's pipeline | the team | the platform knows the order, not the running state |
| **E · Ordered, platform executes** | an order is reconciled by the platform's control plane (GitOps, Crossplane, Kratix, a cloud API) | the platform | the platform | continuous: status, drift, upgrade, teardown |

A–C are often a good choice: for code the team owns anyway, for rare or very team-specific resources, or as the first step. D and E are a different offer: the platform takes the operating responsibility. Seen as a split of work, A–C shift the work left onto the team, E shifts it down into the platform.

**The test that separates E from the rest:** can the platform update or remove every instance of an offering without any team acting? If not, the platform does not own the running thing.

**The mode caps the levels.** In modes A–C the platform owns nothing once the order is done, so it can neither show a status nor promise a lifetime or a backup:

| Mode | Reachable on lifecycle, access and secrets, contract, measurement | Why |
| :--- | :---------------------------------------------------------------- | :-- |
| A | 1 | the result depends on the team that follows the guidance |
| B | 2 | self-service on the way in; afterwards the copy is the team's |
| C | 2, partly 3 | updates reach the team, but applying them and the running state stay with the team |
| D | 3 | the platform can follow the order; what runs is still applied by the team |
| E | 5 | the platform runs it, so it can operate, promise and measure it |

Ordering channel, approval and cost are not capped this way: a scaffold can be ordered through a good catalog with role checks. That is exactly why mode B looks mature in a demo and an assessment that does not state the mode overrates it.

**Moving between modes.** From B, the usual path is C (stop copying, start referencing; fleet-wide update PRs) and then E for the offerings where operating them centrally pays off. Stating the mode per offering in the catalog makes the difference visible to users: "you get a repository and run it" and "we run it for you" are both legitimate offers, but not the same one.

## Golden and silver paths

"Golden path" (Spotify; Netflix says "paved road") names the opinionated, supported way to do something. It is a recommendation, not a rule: leaving it is allowed, and whoever leaves it carries the extra work. "Silver path" has no fixed meaning; it is used for a supported route with less comfort or a smaller promise, or as a tier in a gold/silver/bronze scheme.

**The path tier and the provisioning mode answer different questions.** The tier says how strongly a route is recommended and supported; the mode says who does the work after the order. They combine freely, and that is the source of confusion: Spotify's own golden paths are documentation and portal templates, that is mode B, and fleet-wide update PRs came later to reach mode C. An organisation that calls a generated Terraform repository its golden path is right that it is the recommended route, and it is still mode B.

**A tier becomes checkable once it is tied to the contract.** Then "golden" stops being a label and states how much the platform promises:

| Path | Means | Typical mode | Contract |
| :--- | :---- | :----------- | :------- |
| **Golden** | recommended, fully supported, the platform carries updates | E; for code the team owns, B or C | the full promise of the offer (for example stage `team`) |
| **Silver** | supported, with a reduced promise or more work for the team | C, D, or E run once | reduced, and stated as such |
| **Off-path** | allowed, at the team's own risk | A, or the team's own | none |

Two consequences:

- **State the tier with the offer, next to the mode and the contract.** A catalog that shows "golden, we run it, lifetime as long as the cluster" says more than a gold badge.
- **Silver is a phase, not a home.** A silver route is either on its way to golden or on its way out. Name which, and by when; otherwise the platform supports two routes for the same need indefinitely.

## Example assessment

A fictional platform team offers namespaces, buckets and VMs through a portal, all in mode E (ordered, the platform executes). Rated per axis:

| Axis | Today | Evidence | Next target | What gets there |
| :--- | :---: | :------- | :---------: | :-------------- |
| Ordering channel | 3 | catalog in the portal, a CLI and an API on the same backend | 4 | ordering from chat or an assistant on the same API |
| Lifecycle | 3 | status per order, teardown as a reviewed change | 4 | per-order lifetime with warning and extension |
| Access and secrets | 2 | credentials sit where only the platform team can read them | 4 | a secret path per order, readable by the owner user or group |
| Contract | 1 | usage hints, no stated promise | 3 | stage, lifetime, backup and sizes declared per offer and shown before ordering |
| Approval and governance | 3 | roles per offer, routine changes merged automatically | 4 | approvals through the API, visible to the orderer |
| Measurement | 2 | health of the target clusters, live status per order | 3 | SLOs per offer, shown in the order view |
| Cost | 0 | not tracked | 1 | an owner label on every ordered resource |

The biggest gaps are **contract** and **access and secrets**: ordering is easy, but what the user may rely on, and how they reach their own secrets, is not stated. That is the typical shape of a platform that built level 2 first.

## Using the model

**As an assessment.** State the provisioning mode of the offering first, then rate each axis against the criteria, not against the self-image: "do we have it" means someone can show it. Plot or tabulate the result per axis, today and target side by side; a single number per organisation hides the gaps.

**As a roadmap.** Pick a target per axis, not one global level.

- Level 3 on every axis is a realistic and valuable target for most organisations: after the order, users are not on their own.
- Level 4 pays off with several teams and offers that matter (data, long-lived environments).
- Level 5 is for large organisations with a funding model that needs it. Do not aim for it everywhere; the CNCF model warns the same.

**Triggers to move up.** Name the signal that justifies the next step, for example:

| Signal | Axis to raise |
| :----- | :------------ |
| tickets to the platform team keep rising after self-service | lifecycle, access and secrets (level 3) |
| a cluster rebuild loses something a team relied on | contract (level 4) |
| teams argue about who uses what | cost (showback, level 4–5) |
| orders wait for the same approver | approval and governance (level 4) |

**The common mistake.** Building level 2 (a good-looking portal form) and skipping level 3. The order is fast, and afterwards the user is on their own: no usage text, no access to the secrets, no idea how long it lives.

## The contract behind level 4

A contract does not need to be elaborate to count. One way to write it down, as drafted in [ADR 0006](https://github.com/stuttgart-things/machinery-order-service/pull/85) of machinery-order-service: every template states `stage`, `lifetime` (with `boundTo: cluster`), `backup`, `sizes`, `access` and `teardown`; the target cluster adds its own `lifecycle` and `retiresAt`; the effective contract is shown before ordering and stored with the order. `none` is a valid answer, silence is not.

Stages give the fields a shared meaning:

| Stage | Means |
| :---- | :---- |
| experimental | may disappear without notice, no backup, no support |
| dev | for development; ends with its cluster, small sizes, limited lifetime |
| team | for a team's ongoing work; the owner group gets rights, backup as stated, no default end |

## Prior art

- **CNCF Platform Engineering Maturity Model**: five aspects (investment, adoption, interfaces, operations, measurement), four levels (provisional, operational, scalable, optimizing), each aspect rated on its own. <https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/>, <https://maturitymodel.cncf.io/>
- **Kratix Promises** (Syntasso): a Promise is the API contract between the platform and its users, with validation, policy and day-2 lifecycle in one object. <https://github.com/syntasso/kratix>
- **Open Service Broker API**: services with plans carrying cost metadata, a `free` flag and `maintenance_info`; the ancestor of stages and size tiers. <https://github.com/openservicebrokerapi/servicebroker>
- **Open Data Contract Standard** (Linux Foundation, Bitol): data contracts with SLA and pricing sections; a vocabulary worth borrowing. <https://bitol-io.github.io/open-data-contract-standard/latest/standard>
- **Network automation maturity** (Itential): service catalog, self-service and usage metering with chargeback together at level 4. <https://www.itential.com/resource/guide/network-automation-orchestration-maturity-model/>
- **Internal SLOs**: Scout24 on SLIs and SLOs for an internal compute platform, <https://medium.com/scout24-engineering/adopting-slis-and-slos-for-internal-cloud-platform-46f613515b13>; Google SRE workbook case studies, <https://sre.google/workbook/slo-engineering-case-studies/>
- **FinOps**: show costs first, charge them only once the numbers are undisputed; owner labels set by the template as the base. <https://finopsschool.com/blog/chargeback/>
- ITIL service catalogue and service level management, and the "X-as-a-Service" interaction mode of Team Topologies, as the older framing of "orderable, with a stated service level".

- **Shift down** (Google): move operational work from developers into the platform instead of shifting it left onto them; the terms used for modes A–C vs. E. <https://cloud.google.com/blog/products/application-development/richard-seroter-on-shifting-down-vs-shifting-left>
- **AWS Proton provisioning methods**: AWS-managed (the service runs CloudFormation) vs. self-managed (the service opens a PR with Terraform in the customer's repository and the customer's pipeline applies it); modes E and D side by side in one product. <https://docs.aws.amazon.com/proton/latest/userguide/ag-works-prov-methods.html>
- **Template drift**: scaffolder templates are a day-0 tool, each generated repository becomes a fork; remedies are versioned templates and update channels. <https://appscale.blog/en/blog/golden-path-template-drift-lifecycle-scaffolded-services-update-propagation-2026>, <https://dev.to/roadie/backstage-adoption-the-day-2-problem-1gfo>
- **Fleet management at Spotify**: golden paths plus fleet-wide automated PRs (Fleetshift) to keep copies current; mode C at scale. <https://engineering.atspotify.com/2023/4/spotifys-shift-to-a-fleet-first-mindset-part-1>
- **Golden paths** (Spotify): the "opinionated and supported" path to build something, optional, hosted in Backstage. <https://engineering.atspotify.com/2020/8/how-we-use-golden-paths-to-solve-fragmentation-in-our-software-ecosystem>; on designing them: <https://www.redhat.com/en/blog/designing-golden-paths>
- **Team Topologies** interaction modes: X-as-a-Service (mode E) vs. facilitating (closer to A–C).

## Applying it in stuttgart-things

stuttgart-things provides its offerings in mode E: an order becomes a PR in the platform's fleet repository, and Flux and Crossplane reconcile it. It keeps its own self-assessment against this model with the machinery documentation, next to the internal evidence and issues it cites. The product contract that level 4 of the contract axis asks for is drafted in [ADR 0006](https://github.com/stuttgart-things/machinery-order-service/pull/85) (tracking: [machinery-order-service#84](https://github.com/stuttgart-things/machinery-order-service/issues/84)).
