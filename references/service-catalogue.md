# Service catalogue: what could belong in the design

Use this as a completeness prompt: for each domain ask "do we need something here, and if not, why not?". It follows the AWS icon categories and the AWS products page (244 listings read on 9 December 2026). **It is not evidence of status**: every service you use goes into the service register with a dated check (see `currency-check.md`). Names are current as of 9 December 2026; `scripts/catalogue.json` holds aliases, old names, icon keys and lifecycle stage (319 entries). Items marked (M) are in AWS's maintenance table (closed to new customers), (S) sunset, (X) shut down: confirm with `scripts/aws_lifecycle.py status "<name>"`.

## Table of contents
1. Compute, containers and serverless
2. Storage
3. Databases
4. Analytics and data governance
5. AI and machine learning
6. Application integration
7. Networking and content delivery
8. Security, identity and compliance
9. Management, governance and cost
10. Developer tools and DevOps
11. Migration, hybrid and edge
12. Business applications, end-user computing, front end and others

## 1. Compute, containers and serverless
Amazon EC2 (instance families including Graviton-based; Auto Scaling; Spot; Capacity Blocks), AWS Lambda (Lambda Event Functions wording, 18 Nov 2026; durable functions; SnapStart), AWS Fargate, Amazon ECS (incl. ECS Gateway, 20 Oct 2026), Amazon EKS (incl. EKS Hybrid Nodes gateway, 21 Apr 2026; agent and workload identity, Preview), Amazon ECR, AWS Batch, AWS Elastic Beanstalk, Amazon Lightsail, AWS App Runner (M), AWS Outposts (racks, second-generation single rack, 10 Sep 2026), AWS Local Zones, AWS Wavelength, Amazon EVS (Amazon Elastic VMware Service), AWS Parallel Computing Service, Red Hat OpenShift Service on AWS, AWS Proton (X), AWS Copilot.
*Ask:* scaling model, Availability Zone spread, cold start, private networking, identity per workload, image source and scanning, patching ownership.

## 2. Storage
Amazon S3 (storage classes, Express One Zone, Object Lock, replication), **Amazon S3 Vectors**, **Amazon S3 Tables**, **Amazon S3 Files**, Amazon EBS (multi-AZ volumes, Adaptive Volumes, 30 Nov 2026), Amazon EFS, Amazon FSx (Windows File Server, NetApp ONTAP, Lustre, OpenZFS), Amazon File Cache, AWS Backup, AWS Elastic Disaster Recovery, AWS Storage Gateway, AWS Snow Family (Snowball Edge, X), Amazon S3 Glacier storage classes (S3 Glacier Direct, M).
*Ask:* system of record, durability and availability class, encryption keys, replication, retention and deletion, cost tier per access pattern.

## 3. Databases
Amazon Aurora (PostgreSQL, MySQL; Serverless; **Aurora DSQL**; branching, cluster groups and data groups in Preview, 2 Dec 2026), Amazon RDS (engines; Custom for Oracle, S), Amazon DynamoDB, Amazon ElastiCache (Valkey, Redis OSS), Amazon MemoryDB, Amazon DocumentDB, Amazon Neptune (incl. Neptune Analytics), Amazon Keyspaces, Amazon Timestream (LiveAnalytics, M; InfluxDB), AWS DMS, Oracle Database@AWS, Amazon QLDB (X).
*Ask:* consistency and failover model, Multi-AZ and multi-Region behaviour, backup and point-in-time restore, encryption keys, connection management, extension and engine-version support.

## 4. Analytics and data governance
Amazon Athena, AWS Glue (Data Catalog with built-in lineage, 29 Nov 2026), AWS Lake Formation, Amazon EMR, Amazon Redshift, Amazon OpenSearch Service (incl. OpenSearch Serverless), Amazon Kinesis Data Streams, Amazon Data Firehose, Amazon Managed Service for Apache Flink, Amazon MSK (Provisioned, Express, Serverless), Amazon DataZone, Amazon SageMaker Unified Studio (the "Amazon SageMaker" listing), AWS Clean Rooms, AWS Entity Resolution, AWS Data Exchange, AWS Quick Sight (inside AWS Quick), Amazon FinSpace (X), Amazon CloudSearch (M).
*Ask:* table format and catalogue, lineage, fine-grained access, cross-account sharing, cost of scans, streaming versus batch, data residency.

## 5. AI and machine learning
**Amazon Bedrock** (model catalogue including Amazon Nova, Amazon Ergo and third-party models; Guardrails; Managed Knowledge Base; Data Automation; Flows; Gateway and smart routing, Gated Preview; new console, 7 Dec 2026), **Amazon Bedrock AgentCore** (Runtime, Gateway, Memory, Identity, Policy, Evaluations, harness, payments), Bedrock Agents Classic (M), AWS Agent Registry, Amazon SageMaker AI (training, endpoints, HyperPod; several features in M), AWS Neuron, AWS Trainium and Inferentia, Amazon Rekognition, Textract, Comprehend, Transcribe, Translate, Polly, Lex, Personalize, Kendra (M), Fraud Detector (M), Forecast (M), AWS HealthOmics, AWS HealthLake, AWS HealthScribe, AWS Transform, AWS Quick, Kiro, Amazon Q (Q Business M; Developer in console is now the AWS assistant), AWS Context, AWS Greenlight (Preview), Strands Agents (open source), AWS AI Factories.
*Ask:* where inference runs and which Regions a profile may use, what data the model sees, grounding sources, evaluation and red-team evidence, human approval, model versioning and retirement. See `ai-security.md`.

## 6. Application integration
Amazon SQS, Amazon SNS (Message Data Protection, M), Amazon EventBridge (new enhanced Custom event bus; classic bus; Scheduler; Pipes; 1 MB events), AWS Step Functions, Amazon MQ, Amazon MWAA, Amazon AppFlow, AWS AppSync, Amazon API Gateway, AWS B2B Data Interchange.
*Ask:* ordering and idempotency, dead-letter queues, replay, schema evolution, back-pressure, at-least-once versus exactly-once, cross-account access.

## 7. Networking and content delivery
Amazon VPC (subnets, route tables, NAT gateways, Internet gateway, endpoints), Elastic Load Balancing (ALB, NLB, GWLB), Amazon Route 53 (incl. Resolver), Amazon CloudFront, AWS Global Accelerator, AWS Transit Gateway, AWS Cloud WAN (Policy Dry Run, 2 Dec 2026), AWS Direct Connect, **AWS Interconnect** (last mile GA, 30 Nov and 4 Dec 2026), AWS Site-to-Site VPN, AWS Client VPN, AWS PrivateLink, Amazon VPC Lattice, AWS Cloud Map, AWS Verified Access, AWS Network Firewall, AWS App Mesh (X), Amazon Application Recovery Controller (Readiness Check, M), AWS RTB Fabric.
*Ask:* address plan, private versus public paths, DNS for private endpoints and hybrid, egress control, ingress inspection, bandwidth and resilience of hybrid links.

## 8. Security, identity and compliance
AWS IAM (roles, policies; agent and workload identity, Preview), AWS IAM Identity Center, Amazon Cognito, AWS Organizations (SCPs), AWS Control Tower, AWS Resource Access Manager, AWS Directory Service (Simple AD, M), AWS KMS, AWS CloudHSM, AWS Secrets Manager, AWS Certificate Manager (Essentials and Pro plans, 29 Nov 2026), AWS Private CA, AWS Security Hub, Amazon GuardDuty (incl. AI Protection), Amazon Inspector, Amazon Macie, Amazon Detective, Amazon Security Lake, AWS WAF (LLM, MCP and A2A endpoint protection, 23 Nov 2026), AWS Shield, AWS Firewall Manager, AWS Network Firewall, Amazon Verified Permissions, AWS Audit Manager (M), AWS Assurance, AWS Artifact, AWS Security Incident Response, AWS Continuum (security), AWS Signer, AWS Payment Cryptography.
*Ask:* identity for every caller (no long-lived keys), permission boundaries, key policy and ownership, logging destination, detection coverage, incident path, benchmark mapping.

## 9. Management, governance and cost
Amazon CloudWatch (Logs, Alarms, Application Signals, Database Insights, Omni), AWS CloudTrail (Lake, M), AWS Config, AWS Systems Manager (Application Manager, Change Manager, Incident Manager: M), AWS CloudFormation and CDK, AWS Service Catalog, AWS Trusted Advisor, AWS Well-Architected Tool and Well-Architected Agent (Preview), AWS Health, AWS Resilience Hub, AWS Fault Injection Service, AWS Resource Explorer, AWS User Notifications, Amazon Managed Grafana, Amazon Managed Service for Prometheus, AWS Distro for OpenTelemetry, AWS Ops Agent, AWS Compute Optimizer, AWS Cost Explorer, AWS Budgets, Cost and Usage Report, Savings Plans, AI cost governance in Billing and Cost Management (1 Dec 2026).
*Ask:* log retention and tamper-evidence, alarm routing, drift detection, tagging, budgets and anomaly alerts, runbooks.

## 10. Developer tools and DevOps
AWS CodeBuild, CodePipeline, CodeDeploy, CodeArtifact, CodeCommit, Amazon CodeCatalyst (M), AWS CDK, CloudFormation, AWS CLI and SDKs, AWS Infrastructure Composer (S: standalone console ended 7 Dec 2026), AWS Cloud9 (M), AWS CloudShell, AWS X-Ray, Kiro, AWS Amplify (reintroduced 30 Nov 2026), AWS App Studio, AWS Device Farm.
*Ask:* release path, approvals, signing, supply-chain scanning, workload identity federation for pipelines, drift detection.

## 11. Migration, hybrid and edge
AWS Application Migration Service, AWS DMS, AWS DataSync, AWS Transfer Family, AWS Transform, AWS Mainframe Modernization (parts M), AWS Application Discovery Service (M), AWS Migration Hub (M), Migration Evaluator, AWS Outposts, Local Zones, Wavelength, AWS Snow Family, AWS IoT Core and related IoT services (several in M or X), AWS Ground Station, Amazon Braket.

## 12. Business applications, end-user computing, front end and others
Amazon Connect (Connect Customer, Health, Talent, Decisions), Amazon SES, AWS End User Messaging (successor path for Pinpoint's SMS, voice and push APIs), Amazon Pinpoint (X), Amazon WorkSpaces (several parts S or M), Amazon WorkMail (S), Amazon Chime SDK, AWS Supply Chain, AWS AppFabric, AWS Wickr, Amazon Location Service, Amazon GameLift, AWS Elemental Media Services, Amazon IVS, AWS Deadline Cloud.
