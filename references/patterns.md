# Common architecture patterns on AWS

Starting points, not designs: each pattern names the building blocks, the view it belongs on, and what to check before it goes on a page. Service names are current as of 9 December 2026; **every service and feature still needs a dated status and Region check** (`currency-check.md`). Where a sample diagram exists it is in `assets/samples/`.

## 1. Multi-AZ web application
Building blocks: Amazon Route 53, Amazon CloudFront with AWS WAF, internet gateway, Application Load Balancer, Amazon EC2 in an Auto Scaling group or containers on Amazon ECS or EKS with AWS Fargate, NAT gateways (one per Availability Zone), Amazon Aurora or RDS Multi-AZ, Amazon ElastiCache, Amazon S3.
Diagram: sample 1 (`assets/samples/sample-1-web-multi-az.*`). Views: networking, deployment, resilience.
Check: subnets in at least two Availability Zones per tier; one NAT gateway per zone if "survives a zone failure" is claimed; database failover time against the RTO; ECS Gateway (20 Oct 2026) as an option for ECS ingress; Region availability of every component.

## 2. Serverless API
Building blocks: Amazon API Gateway (or Lambda function URLs), AWS Lambda, Amazon DynamoDB or Aurora, Amazon SQS or EventBridge for decoupling, Amazon Cognito for customer sign-in, AWS WAF.
Check: concurrency limits and quotas per Region; cold-start effect on latency targets; IAM role per function; idempotency for retries; dead-letter queues; the "Lambda Event Functions" wording if the audience has seen the November 2026 documentation.

## 3. Event-driven integration
Building blocks: Amazon EventBridge (the new enhanced Custom event bus, 24 Sep 2026, versus the classic bus), Amazon SNS, Amazon SQS, AWS Step Functions, Amazon MSK or Kinesis for streams, AWS Lambda consumers.
Diagram: integration and event-flow view with a named scenario and timing budget.
Check: ordering and partition keys; at-least-once delivery and idempotent consumers; dead-letter queues and replay; schema evolution; payload size limits (EventBridge accepts 1 MB events since 29 Jan 2026); cross-account event bus access; which bus type is drawn.

## 4. Data lake and lakehouse
Building blocks: Amazon S3 (with S3 Tables for Apache Iceberg tables), AWS Glue (jobs, Data Catalog with lineage), AWS Lake Formation, Amazon Athena, Amazon Redshift, Amazon EMR, Amazon SageMaker Unified Studio, AWS Quick Sight (the BI capability inside AWS Quick), Amazon DataZone for catalogue and sharing.
Check: one catalogue and one permission model; table format; lineage; cross-account sharing; cost of scans; what moved on 29 Nov and 1 Dec 2026 (Glue 6.1, Athena powered by DuckDB in Preview, Redshift Serverless changes) before quoting a feature.

## 5. Agentic retrieval-augmented generation (RAG)
Building blocks: Amazon Bedrock (model inference, Guardrails), Amazon Bedrock AgentCore (Runtime, Gateway, Memory, Identity, Policy, Evaluations), Amazon Bedrock Managed Knowledge Base or a custom retrieval path with Amazon S3 Vectors, Amazon OpenSearch Service or Aurora, AWS Lambda tools, Amazon Cognito or IAM Identity Center for callers, CloudWatch, CloudTrail, KMS.
Diagram: sample 2 (`assets/samples/sample-2-genai-agent.*`). Views: solution, AI security, networking.
Check: Region availability of each AI feature (rolled out Region by Region); inference profile and data residency; Preview or gated-preview features marked; tool identities; evaluation evidence; cost controls. See `ai-security.md`.

## 6. Hybrid connectivity
Building blocks: AWS Direct Connect (two locations at least for resilience), AWS Site-to-Site VPN as backup, AWS Transit Gateway or Cloud WAN, Amazon Route 53 Resolver endpoints for DNS, **AWS Interconnect - last mile** (GA 30 Nov 2026 with AT&T and 4 Dec 2026 with Megaport: managed, private, resilient connections that by default use two physically diverse locations), AWS Network Firewall for inspection.
Reference: https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/welcome.html
Check: bandwidth, link and device redundancy, routing symmetry, BGP design, DNS in both directions, MTU, who owns the cross-connect or last-mile provider contract.

## 7. Multi-account landing zone
Building blocks: AWS Organizations (organizational units, service control policies), AWS Control Tower, AWS IAM Identity Center, a log-archive account (CloudTrail organization trail, AWS Config, Amazon Security Lake), a security account (Security Hub, GuardDuty, Inspector, Macie), a network account (Transit Gateway or Cloud WAN, egress inspection), shared services, workload accounts.
References: https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html · https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html · https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html
Check: account vending; baseline in every account; Region deny list; break-glass access; the same Region set in SCPs and in Control Tower.

## 8. Resilience and disaster recovery
Four strategies named in the AWS whitepaper "Disaster Recovery of Workloads on AWS": backup and restore, pilot light, warm standby, and multi-site active/active (https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html). Pick one per workload and state RTO and RPO.
Building blocks: AWS Backup (cross-Region and cross-account copies), AWS Elastic Disaster Recovery (it supports Amazon EBS multi-AZ volumes since 30 Nov 2026), Amazon Aurora Global Database or **Aurora DSQL multi-Region clusters** (multi-Region peering across continents added 19 Nov 2026), DynamoDB global tables, S3 replication, Route 53 health checks and routing controls, AWS Resilience Hub, AWS Fault Injection Service for game days.
Check: what is global versus regional (IAM, Route 53, CloudFront control planes); data that is not replicated; second-Region quotas and capacity; failover runbook and last test date; the Region availability of every service in the second Region.

## 9. Container platform
Building blocks: Amazon EKS or Amazon ECS with AWS Fargate or EC2 capacity, Amazon ECR, Application Load Balancer or ECS Gateway, VPC Lattice or service discovery, AWS Secrets Manager, CloudWatch Container Insights, GitOps or AWS CodePipeline.
Check: identity per pod or task (EKS agent and workload identity is Preview, 1 Dec 2026); image scanning and signing; node patching ownership; AWS App Mesh is shut down (30 Sep 2026), so do not draw it.
