# Views catalogue: which diagrams to draw and what each must show

Each view answers one question for one audience. A view is **complete** when every item in its "must show" list is present or explicitly marked "not applicable, because ...". Depth expectations per level are in `review-checklists.md`; reference patterns are in `patterns.md`.

## Table of contents
1. Context (L0)
2. Business-technology (L1)
3. Solution / logical (L2)
4. Integration and event flow
5. Data architecture and lifecycle
6. Deployment / physical
7. Networking
8. Identity and access
9. Security (defence in depth)
10. AI security
11. Governance and account structure
12. Resilience and disaster recovery
13. Operations and DevSecOps
14. Cost and FinOps (optional)
15. Choosing the set

## 1. Context (L0)
Question: what is inside the boundary and what crosses it? Audience: everyone.
Must show: the system as one box; every external system, organisation and user group; each crossing labelled with what flows and in which direction; trust and ownership boundaries (customer AWS accounts, supplier accounts, third parties, on premises); read-only versus read-write.

## 2. Business-technology (L1)
Question: which outcomes does each capability serve? Audience: business reviewers.
Must show: outcomes and measures, the value stream, per stage the capability, who uses it, the business events, the technology, and one worked example.

## 3. Solution / logical (L2)
Question: which building blocks exist and how do they talk? Audience: technical reviewers.
Must show: sources, ingestion, processing, stores, serving, user experience, partners, cross-cutting services; flow numbers with a short data-flow key; ownership colour or group (customer, supplier, AWS-managed, third party); which Region and which account.
Keep to about 30 icons; push detail to L3 pages.

## 4. Integration and event flow
Question: how does one real event move end to end, and how long does each step take?
Must show: a named scenario; each hop with protocol, format, schema and timing budget; ordering keys and idempotency; retries, dead-letter queues and replay; where a human decides; total latency against the requirement.

## 5. Data architecture and lifecycle
Question: where is data stored, classified, retained, governed and deleted?
Must show: data domains and the system of record for each; classification; hot, warm and cold stores and storage classes; retention and deletion; catalogue, lineage and access control (Glue Data Catalog, Lake Formation); encryption (AWS-owned, AWS-managed or customer-managed KMS keys); cross-account and cross-Region sharing; residency; export at contract end.

## 6. Deployment / physical
Question: which resources run it, at which size, where?
Must show: accounts and Regions; each resource with instance family or capacity unit, Availability Zone spread, scaling rule, version of the engine or runtime; identities (roles) per workload; the infrastructure-as-code that builds it.

## 7. Networking
Question: how does traffic get in, move around and get out, privately?
Must show: VPCs and address ranges; subnets by tier and Availability Zone; route tables; Internet gateway, NAT gateways, VPC endpoints (gateway and interface) and the DNS for them; ingress path (CloudFront, WAF, load balancer) with ports and TLS; egress path and inspection (Network Firewall, proxy) with destinations; hybrid links (Direct Connect, Site-to-Site VPN, AWS Interconnect) with resilience and routing; Transit Gateway or Cloud WAN for many VPCs; services that cannot be private and how they are protected; the second Region's network.

## 8. Identity and access
Question: who and what signs in, where, and with what rights?
Must show: the identity source and how workforce users sign in (IAM Identity Center, external IdP); customer sign-in (Cognito or other); roles per workload and service-to-service calls (no long-lived access keys); permission boundaries and service control policies; cross-account roles; break-glass access; for agents, the identity each agent and tool runs with (agent and workload identity features are in Preview, December 2026: say so); a role matrix (persona x capability x account).

## 9. Security (defence in depth)
Question: what protects each layer, and how is an attack detected and answered?
Must show: controls per layer (identity, network, compute, application, data, monitoring); key management (KMS key policies, who owns the keys); posture and vulnerability management (Security Hub, Inspector, Config); threat detection (GuardDuty, Macie, Detective); logging to a central account and a SIEM; the incident path with notification times; mapping to a benchmark (CIS AWS Foundations, NCSC Cloud Security Principles, the customer's policy).

## 10. AI security
Question: what AI assets exist, what can go wrong, and what stops it?
Must show: AI asset inventory (models and inference profiles, prompts, agents, tools, knowledge sources, endpoints); trust boundaries; threat list mapped to OWASP Top 10 for LLM Applications and MITRE ATLAS; controls (Bedrock Guardrails, least-privilege tool access, human approval, rate limits, logging); evaluation and red-team evidence; monitoring; which Regions inference may use. See `ai-security.md`.

## 11. Governance and account structure
Question: how is the estate kept compliant, affordable and well run?
Must show: AWS Organizations structure (organizational units, accounts: management, security, logging, network, shared services, workloads); service control policies and guardrails (Control Tower); tagging; budgets and alerts; data governance; AI governance (model and agent registry, approvals); change and release governance; who approves what. In a Well-Architected sense this is the "Cloud Foundations" material (see `review-checklists.md`).

## 12. Resilience and disaster recovery
Question: what happens when an Availability Zone or a Region fails, and how fast do we recover?
Must show: Availability Zone and Region placement per component; RTO and RPO per component and end to end; the DR strategy per workload (backup and restore, pilot light, warm standby, multi-site active-active); replication method per store; what is **not** replicated and the workaround; failover sequence and who triggers it; DNS and certificate handling; backup and restore; test frequency and last test; the dependencies that are regional or global.

## 13. Operations and DevSecOps
Question: how is it run, changed and kept healthy?
Must show: monitoring signals and objectives; alarm routing and on-call; runbooks; release path (accounts, approvals, tests); supply chain (repository, build, scan, sign, deploy with workload identity federation); infrastructure as code and drift detection; capacity and cost reviews.

## 14. Cost and FinOps (optional)
Question: what does it cost, and what moves the cost?
Must show: the cost drivers per component; the AWS Pricing Calculator estimate and its assumptions; savings mechanisms (Savings Plans, Spot, storage classes, scale to zero); budgets, anomaly alerts and tagging for allocation.

## 15. Choosing the set

| Situation | Minimum views |
|---|---|
| Bid with a page limit | L2 (or a one-page summary), networking, security, AI security if AI is used, resilience; others as appendices if allowed |
| Design authority review | All views |
| Security review | Context, networking, identity, security, AI security, governance |
| Data platform | L2, integration, data lifecycle, governance, resilience |
| Landing zone | Governance and account structure, networking, identity, security, operations |

Record which views were left out and why, so a reviewer does not assume they were forgotten.
