# AI security on AWS: what to show and what to check

AI adds assets and attack paths that a normal security view does not cover: models, prompts, knowledge sources, the tools an agent can call, and decisions people take on a model's advice. This file covers generative AI and agents on AWS (Amazon Bedrock, AgentCore, SageMaker AI) and points to classical ML. **AWS AI features change faster than anything else on the platform**: verify every product feature named here with `scripts/aws_lookup.py` before relying on it. Facts below carry the date of the What's New post that supports them (read 9 December 2026).

## 1. Inventory first

| Asset | Examples | Record |
|---|---|---|
| Models | Bedrock models (Amazon Nova, Amazon Ergo, third-party), SageMaker AI endpoints, fine-tuned or customised models | Name, version, provider, Region(s) and **inference profile** (a profile can route across Regions), retirement date |
| Knowledge | S3 buckets, S3 Vectors indexes, OpenSearch, Bedrock Managed Knowledge Base, data-source connectors | Classification, owner, who may read, refresh method, document-level access control |
| Prompts and instructions | System prompts, templates, skills | Version control, who can change |
| Agents and tools | AgentCore Runtime agents, AgentCore Gateway tools, Lambda tools, MCP servers | Scope, identity, approval needed, registry entry (AWS Agent Registry, GA 31 Aug 2026) |
| Memory | AgentCore Memory (short and long term) | What is stored, retention, per-user isolation |
| Endpoints | Inference APIs, agent APIs | Network exposure, authentication, rate limits |
| Outputs | Answers, actions, payments | Who sees them, whether a person must approve |

## 2. Threats to map

Map each threat to its framework reference so a reviewer sees the list is systematic. Both lists below were read on https://genai.owasp.org on 9 December 2026.

**OWASP Top 10 for LLM Applications, 2026 edition:** LLM01 Prompt Injection; LLM02 Sensitive Information Disclosure; LLM03 Excessive Agency; LLM04 Supply Chain; LLM05 Data and Model Poisoning; LLM06 Unbounded Consumption; LLM07 Misinformation; LLM08 Hidden Context Exposure; LLM09 Vector and Embedding Weaknesses; LLM10 Improper Output Handling. (The 2025 edition numbered and named some of these differently, for example "System Prompt Leakage"; check which edition a customer cites.)

**OWASP Top 10 for Agentic Applications, 2026:** ASI01 Agent Goal Hijack; ASI02 Tool Misuse and Exploitation; ASI03 Identity and Privilege Abuse; ASI04 Agentic Supply Chain Vulnerabilities; ASI05 Unexpected Code Execution (RCE); ASI06 Memory and Context Poisoning; ASI07 Insecure Inter-Agent Communication; ASI08 Cascading Failures; ASI09 Human-Agent Trust Exploitation; ASI10 Rogue Agents.

**MITRE ATLAS** (https://atlas.mitre.org/) for adversary tactics against ML systems; for classical ML also consider evasion, poisoning, model inversion and theft, and drift.

## 3. AWS controls to show (each with its dated source)

| Layer | Controls and what AWS announced |
|---|---|
| Model input and output | **Amazon Bedrock Guardrails**: cross-account safeguards GA 3 Apr 2026; an API for agentic workflows 16 Jun 2026; stateful guardrails in gated preview 29 Nov 2026. AWS WAF can discover and protect LLM, MCP and A2A endpoints using Bedrock Guardrails (23 Nov 2026) |
| Agent actions | **AgentCore Policy** GA 3 Mar 2026; temporal policies and rate limiting 6 Aug 2026; third-party guardrails in AgentCore policy 1 Dec 2026. Least-privilege tools through AgentCore Gateway; human approval for consequential actions. Bedrock Managed Agents (Preview, 29 Sep 2026) states each agent has its own IAM role, supports human approval before consequential actions, and records supported API activity in CloudTrail |
| Identity | IAM roles per workload; **agent and workload identity** in IAM and EKS are **Preview** (1 Dec 2026): say so and give a fallback. IAM Identity Center for workforce users; Bedrock Gateway can connect an identity provider (Gated Preview) |
| Governance | AWS Agent Registry (GA 31 Aug 2026; fleet view with risk signals and quarantine, 1 Dec 2026); AWS Greenlight (Preview, 1 Dec 2026) aims to keep agents within bounds |
| Detection | Amazon GuardDuty AI Protection for AWS AI workloads (14 Jul 2026); CloudTrail for API activity; CloudWatch for traces, logs and (Omni) agent experiments and cost; AgentCore Evaluations GA 31 Mar 2026 |
| Data | KMS keys per knowledge store; S3 Vectors and S3 bucket policies; Macie for sensitive data discovery; document-level access control in Managed Knowledge Base (debugging support 9 Sep 2026); private connectivity with VPC endpoints |
| Cost and abuse | Quotas, rate limits, AgentCore cost visibility per agent (1 Dec 2026), AWS Budgets; Bedrock Gateway spending limits (Gated Preview) |
| Supply chain | Model provider terms; model and package provenance; AWS Continuum for software supply chain is Preview (1 Dec 2026) |

## 4. What a reviewer expects on the page

- Trust boundaries around the model, the agent runtime and each tool; which side of the boundary holds secrets and data.
- For every tool an agent can call: its identity, what it can read and write, whether a person approves.
- The inference path with Regions named (including any cross-Region inference profile) and the data-residency statement.
- Evaluation and red-team evidence, and the monitoring that detects drift and abuse.
- A rollback or kill-switch for each agent (registry quarantine, policy change, feature flag).
- A statement of which AI features are Preview or gated preview, with the fallback.

## 5. Questions that expose gaps

Which model version and Region does each request use, and what happens when the model is retired or the Region profile changes? What can the agent do if the prompt is hostile? Which data can it retrieve for user A that user B must not see? What stops a loop from spending the monthly budget in an hour? Who is told when a guardrail blocks something, and how fast?
