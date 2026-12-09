# Review checklists: completeness, correctness, depth

Use these after drawing, and before any document leaves the team. Record every "no" in the gap register with a severity and a fix.

## Table of contents
1. Completeness
2. Correctness
3. Technical depth (what "enough" means per level)
4. Readability
5. Severity guide

## 1. Completeness

### 1.1 AWS Well-Architected Framework (https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)
The Framework was **restructured on 16 November 2026** (release notes, read 9 December 2026): the six pillar whitepapers were consolidated into one Framework document; almost all best practices were rewritten to a standard template; **Cloud Foundations** was added (foundational capabilities before pillar-specific practices); workload-specific content moved under **Cloud Workloads**; a concepts section was added. Earlier versions are dated 2024-11-06 (v13) and before. Cite the version you used. AWS also offers the AWS Well-Architected Tool (manual reviews) and the AWS Well-Architected Agent (automatic reviews; Preview since 1 Oct 2026).

Pillars (pages exist at `.../framework/<name>.html`, checked 9 December 2026): operational-excellence, security, reliability, performance-efficiency, cost-optimization, sustainability. For each, ask:
- **Operational excellence:** infrastructure as code; deployment safety (stages, approvals, rollback); monitoring tied to objectives; runbooks and on-call; learning from incidents.
- **Security:** identity for every caller; network isolation; data protection in transit and at rest; key management; detection and response; supply chain.
- **Reliability:** Availability Zone spread per component; Region strategy; RTO and RPO per component and end to end; health checks; retries with back-off; dependency failure modes; tested failover; quotas.
- **Performance efficiency:** throughput and latency targets with the sizing that meets them; right resource type (for example Graviton, serverless); load-test plan.
- **Cost optimization:** sizing basis; Savings Plans, Spot, storage classes; scale-to-zero where possible; budgets and alerts; cost of the second Region and of data transfer.
- **Sustainability:** utilisation targets, right-sizing, data retention, managed services, Region choice.

The Framework's own design principles (stop guessing capacity; test at production scale; automate with experimentation; evolutionary architectures; drive architectures using data; improve through game days) are a good closing check.

### 1.2 Landing zone and account structure
Organizations and accounts (management, security, log archive, network, shared services, workloads); service control policies; identity source and permission sets; central logging (CloudTrail organization trail, Security Lake); network design (Transit Gateway or Cloud WAN, egress and inspection); Control Tower guardrails; tagging and cost allocation; baseline security services in every account. Reference: AWS "Organizing Your AWS Environment Using Multiple Accounts" and the AWS Security Reference Architecture (both in `patterns.md`).

### 1.3 The views
Each view in `views-catalogue.md` is present, or left out with a reason.

### 1.4 Requirements trace
Every non-functional requirement (latency, availability, recovery, retention, security, accessibility, residency) maps to a component and a measure. Every functional capability on the requirement list maps to a component. Anything not covered is in the gap register.

### 1.5 Lifecycle
Build, migration or onboarding, run, change, exit (data export, handover, deletion) are all addressed.

## 2. Correctness

- **Currency:** every service, feature and Region has a dated row in the service register; no "Unknown" left unflagged; nothing in **maintenance, sunset or shutdown** without a decision (`aws_lifecycle.py check`); current names only (`consistency_check.py` reports old names).
- **Regions:** every service and feature is available in the target Regions, and in the second Region if a DR claim depends on it. New services such as S3 Vectors, Aurora DSQL and AgentCore are rolled out Region by Region (see `regions.md`).
- **Limits and quotas:** the design respects documented limits and quotas (default account quotas are Region specific).
- **Network logic:** every interface endpoint has private DNS or a resolution path; nothing is reachable that the text says is private; the egress path covers every external dependency; hybrid routing is symmetric; subnets are sized for the tier and for growth; NAT gateways are per Availability Zone when "one zone fails" is claimed.
- **Identity logic:** each service-to-service call names its role; no long-lived access keys where roles work; cross-account trust is explicit; service control policies do not block what the design needs.
- **Resilience logic:** the claimed Availability Zone and Region failure behaviour matches the components (a single-AZ database or a single NAT gateway breaks a multi-AZ claim); regional versus global dependencies are named.
- **Numbers add up:** latency budget below the target; RTO and RPO per component support the end-to-end claim; storage and retention match volumes; the cost estimate includes every drawn component and the second Region.
- **Words match pictures:** `consistency_check.py` reports no unexplained component and no undrawn service.
- **Claims have evidence:** SLAs, certifications, "generally available" and Region statements each have a source in the register.

## 3. Technical depth: what "enough" means

| Level | Enough detail means |
|---|---|
| L0 / L1 | Names, owners, directions, business events |
| L2 | Every building block with its role; ownership; Region and account; flow numbers; cross-cutting services |
| Networking | CIDR ranges and subnet sizes; route tables; endpoints and DNS; ingress and egress with ports; hybrid link type, bandwidth and resilience |
| Identity | Identity source; sign-in path per user group; roles per workload; permission boundaries and SCPs; cross-account trust |
| Security | Control per layer; benchmark mapping; central logging; detection; incident path with notification time |
| Data | System of record per domain; classification; storage class; retention; KMS keys; lineage; deletion |
| Deployment | Instance family or capacity, engine and runtime versions, Availability Zone spread, scaling rule, Region per resource |
| Resilience | Per-component RTO and RPO and replication method; failover steps; test schedule |
| AI | Asset inventory; threats with framework IDs; controls; evaluation; human oversight; monitoring; inference Regions |

A design is too shallow when a reviewer must ask "which instance family?", "how does it authenticate?", "what happens if this Availability Zone is down?" or "where is that number from?" and the pages cannot answer.

## 4. Readability (see `diagram-standards.md`)
- Title states the answer; subtitle gives scope.
- No more than about 30 icons; text at 12 pt or larger; key and footer present.
- Trust boundaries drawn and labelled; one name per component across pages.
- `drawio_lint.py` reports no high findings.

## 5. Severity guide

| Severity | Meaning | Examples |
|---|---|---|
| High | Could cost marks, fail a pass/fail test, or make the design not work | A service in maintenance or shut down in a new design; claiming GA for a preview feature; a "private" path that cannot be private; an RTO the design cannot meet; a component in the words but not in the pictures for a scored answer |
| Medium | A knowledgeable reviewer will ask about it; weakens confidence | Missing instance family or Availability Zone spread; no DNS path for hybrid private endpoints; no supply-chain controls shown; Region availability not confirmed |
| Low | Polish | Inconsistent label wording; icon release not in the footer |
