"""Regenerates catalogue.json: canonical AWS service names, aliases, old names, icon keys and lifecycle stage.

Run after the icons are installed (needs assets/icons/index.json) and after 'aws_lifecycle.py refresh':
    python3 build_catalogue.py

Two sources are merged:
  1. every service icon in the installed package (official name = icon file name, category = icon folder);
  2. the curated table below (aliases, old names, label-only aliases, services with no service icon, notes).
Columns of the table: name | category (blank = taken from the icon) | aliases (;) | old names (;) | label-only aliases (;) | icon key | note
Aliases match anywhere in text (case-insensitive, whole words). Label-only aliases match a whole diagram label only, because short
words such as 'Storage' would give false hits in prose. Old names are reported as outdated wording.
An icon key is the file name between 'Arch_' and '_64' (service icon) or 'Service_Resource' (resource icon: 'Res_' and '_48').
Blank icon key + no icon = no official icon: the diagram builder draws a plain labelled tile and says so.
Notes marked [v] were verified against the AWS source named in references/research-log.md on the date given there; [u] means a
long-standing name or fact kept from memory and NOT re-verified in that research. Status is never stored here, except lifecycle
stage from AWS's own tables (see aws_lifecycle.py): status belongs in the service register, with a dated source."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.normpath(os.path.join(HERE, "..", "assets", "icons"))
LIFE = os.path.normpath(os.path.join(HERE, "..", "references", "lifecycle.json"))

T = r"""
Amazon Elastic Compute Cloud (Amazon EC2)||Amazon EC2;EC2;Elastic Compute Cloud;EC2 instance;EC2 instances|||Amazon-EC2|
Amazon EC2 Auto Scaling||EC2 Auto Scaling;Auto Scaling group;Auto Scaling groups;ASG|||Amazon-EC2-Auto-Scaling|
AWS Lambda||Lambda;Lambda function;Lambda functions;Lambda Event Functions|||AWS-Lambda|[v] 2026-11-18 What's New: 'Lambda Event Functions (formerly Lambda functions)' when customer-managed runtimes launched; 'custom runtimes' renamed 'bring your own language'. Check which name the audience uses.
AWS Fargate||Fargate|||AWS-Fargate|
AWS Batch||Batch|||AWS-Batch|
AWS App Runner||App Runner|||AWS-App-Runner|
AWS Elastic Beanstalk||Elastic Beanstalk;Beanstalk|||AWS-Elastic-Beanstalk|
Amazon Lightsail||Lightsail|||Amazon-Lightsail|
AWS Outposts rack||Outposts;Outposts rack;Outposts racks|||AWS-Outposts-rack|[v] 2026-09-10 What's New: second-generation single-rack Outposts announced.
AWS Local Zones||Local Zone;Local Zones|||AWS-Local-Zones|
AWS Wavelength||Wavelength|||AWS-Wavelength|
AWS Parallel Computing Service||PCS;AWS PCS|||AWS-Parallel-Computing-Service|
Amazon Elastic VMware Service (Amazon EVS)||Amazon EVS;EVS;Elastic VMware Service|||Amazon-Elastic-VMware-Service|
Amazon Elastic Container Service (Amazon ECS)||Amazon ECS;ECS;Elastic Container Service|||Amazon-Elastic-Container-Service|
Amazon ECS Gateway||ECS Gateway|||Amazon-Elastic-Container-Service|[v] 2026-10-20 What's New: managed ingress for ECS services (provisions and manages Application Load Balancers). No icon of its own: ECS icon plus label.
Amazon Elastic Kubernetes Service (Amazon EKS)||Amazon EKS;EKS;Elastic Kubernetes Service|||Amazon-Elastic-Kubernetes-Service|
Amazon Elastic Container Registry (Amazon ECR)||Amazon ECR;ECR;Elastic Container Registry|||Amazon-Elastic-Container-Registry|
Red Hat OpenShift Service on AWS (ROSA)||ROSA;Red Hat OpenShift Service on AWS|||Red-Hat-OpenShift-Service-on-AWS|
Amazon Simple Storage Service (Amazon S3)||Amazon S3;S3;Simple Storage Service;S3 bucket;S3 buckets|||Amazon-Simple-Storage-Service|
Amazon S3 Glacier||S3 Glacier;Glacier;S3 Glacier Deep Archive|Amazon Glacier||Amazon-Simple-Storage-Service-Glacier|[v] 'Amazon S3 Glacier Direct' (vault-based) is in maintenance since 2025-10-07 and S3 Glacier Select since 2024-07-25 (General Reference); data in S3 Glacier storage classes is a separate question: check the S3 documentation.
Amazon S3 Vectors||S3 Vectors;S3 vector bucket;vector bucket|||Amazon-Simple-Storage-Service_S3-Vectors|[v] Generally available 2025-12-02 (What's New); expanded to 17 more Regions 2026-03-31; hybrid search 2026-11-16. Resource icon only (Res_Amazon-Simple-Storage-Service_S3-Vectors).
Amazon S3 Tables||S3 Tables;table bucket;table buckets|||Amazon-Simple-Storage-Service_S3-Tables|[v] Up to 100,000 tables per table bucket (2026-12-08 What's New). Resource icon only.
Amazon S3 Files||S3 Files|||Amazon-Simple-Storage-Service_S3-Files|[v] Announced 2026-04-07 (What's New): S3 buckets accessible as file systems. Resource icon only.
Amazon S3 Express One Zone||S3 Express One Zone;directory bucket|||Amazon-Simple-Storage-Service_S3-Express-One-Zone|
Amazon Elastic Block Store (Amazon EBS)||Amazon EBS;EBS;Elastic Block Store|||Amazon-Elastic-Block-Store|[v] 2026-11-30 What's New: multi-Availability Zone volumes, Adaptive Volumes (pay for storage used), TRIM on all volume types.
Amazon Elastic File System (Amazon EFS)||Amazon EFS;EFS;Elastic File System|||Amazon-EFS|
Amazon FSx||FSx;FSx for Windows File Server|||Amazon-FSx|
Amazon FSx for NetApp ONTAP||FSx for ONTAP;FSxN|||Amazon-FSx-for-NetApp-ONTAP|
Amazon FSx for Lustre||FSx for Lustre|||Amazon-FSx-for-Lustre|
AWS Backup||Backup|||AWS-Backup|
AWS Elastic Disaster Recovery||Elastic Disaster Recovery;AWS DRS;DRS|||AWS-Elastic-Disaster-Recovery|
AWS Storage Gateway||Storage Gateway|||AWS-Storage-Gateway|
AWS Snow Family||Snowball Edge;Snow Family||AWS Snowball Edge|AWS-Snowball|[v] AWS Snowball Edge is in the shutdown table (end of support 2025-11-12); Snowball Edge Compute/Storage Optimized moved to maintenance 2025-11-07. Check the current Snow Family page.
Amazon Aurora||Aurora;Aurora PostgreSQL;Aurora MySQL;Aurora Serverless|||Amazon-Aurora|[v] Aurora PostgreSQL database branching, MySQL cluster groups and data groups announced as Preview 2026-12-02 (What's New).
Amazon Aurora DSQL||Aurora DSQL;DSQL|||Amazon-Aurora|[v] GA 2025-05-27; change data capture GA 2026-07-08; multi-Region peering across continents 2026-11-19; always-online major version upgrades in Preview 2026-12-08. Uses the Amazon Aurora icon (no DSQL icon in the package).
Amazon Relational Database Service (Amazon RDS)||Amazon RDS;RDS;Relational Database Service|||Amazon-RDS|
Amazon RDS Custom for Oracle||RDS Custom for Oracle|||Amazon-RDS|[v] Sunset: end of support 2027-03-31 (General Reference).
Amazon DynamoDB||DynamoDB;DynamoDB global tables|||Amazon-DynamoDB|
Amazon ElastiCache||ElastiCache;ElastiCache for Valkey;ElastiCache for Redis OSS|||Amazon-ElastiCache|
Amazon MemoryDB||MemoryDB|||Amazon-MemoryDB|
Amazon DocumentDB (with MongoDB compatibility)||DocumentDB;Amazon DocumentDB|||Amazon-DocumentDB|
Amazon Neptune||Neptune;Neptune Analytics|||Amazon-Neptune|
Amazon Keyspaces (for Apache Cassandra)||Keyspaces|||Amazon-Keyspaces|
Amazon Timestream||Timestream;Timestream for InfluxDB;Timestream for LiveAnalytics|||Amazon-Timestream|[v] Timestream for LiveAnalytics is in maintenance (2025-06-20 announcement); Timestream for InfluxDB is the named alternative.
AWS Database Migration Service (AWS DMS)||AWS DMS;DMS;Database Migration Service|||AWS-Database-Migration-Service|
Amazon Quantum Ledger Database (Amazon QLDB)|Databases|QLDB||||[v] Shutdown 2025-07-31 (General Reference). No QLDB icon in the package: do not draw it.
Amazon Redshift||Redshift;Redshift Serverless|||Amazon-Redshift|
Amazon Athena||Athena|||Amazon-Athena|[v] 'Amazon Athena powered by DuckDB' announced in Preview 2026-12-01 (What's New).
AWS Glue||Glue;Glue Data Catalog;Glue ETL|||AWS-Glue|
AWS Lake Formation||Lake Formation|||AWS-Lake-Formation|
Amazon EMR||EMR;EMR Serverless|Amazon Elastic MapReduce||Amazon-EMR|
Amazon OpenSearch Service||OpenSearch;OpenSearch Service;OpenSearch Serverless|Amazon Elasticsearch Service;Elasticsearch Service||Amazon-OpenSearch-Service|[v] 2026-11-29 What's New: trillion-scale vector search; 2026-10-28: time series collections for the next generation of OpenSearch Serverless. Old name Elasticsearch Service [u].
Amazon Kinesis Data Streams||Kinesis Data Streams;Kinesis|||Amazon-Kinesis-Data-Streams|
Amazon Data Firehose||Data Firehose;Firehose|Amazon Kinesis Data Firehose;Kinesis Data Firehose||Amazon-Data-Firehose|Old name [u].
Amazon Managed Service for Apache Flink||Managed Service for Apache Flink;Amazon MSF|Amazon Kinesis Data Analytics;Kinesis Data Analytics||Amazon-Managed-Service-for-Apache-Flink|[v] 'Amazon Kinesis Data Analytics for SQL' reached end of support 2026-01-27 (shutdown table).
Amazon Managed Streaming for Apache Kafka (Amazon MSK)||Amazon MSK;MSK;MSK Express brokers;MSK Serverless|||Amazon-Managed-Streaming-for-Apache-Kafka|
Amazon DataZone||DataZone|||Amazon-DataZone|
Amazon SageMaker||SageMaker Unified Studio;SageMaker Lakehouse|||Amazon-SageMaker|[v] aws.amazon.com/products (2026-12-09): 'Amazon SageMaker' = the data, analytics and AI centre (Unified Studio); 'Amazon SageMaker AI' = build, train and deploy models. Two listings, two icons.
Amazon SageMaker AI||SageMaker AI;SageMaker endpoint;SageMaker HyperPod|Amazon SageMaker (ML service)||Amazon-SageMaker-AI|[v] Features SageMaker AI A2I, Clarify, Debugger, GeoSpatial, Ground Truth, Model Monitor, Role Manager, Studio Lab entered maintenance 2026-06-30; Profiler is in sunset (end of support 2027-06-30).
AWS Clean Rooms||Clean Rooms|||AWS-Clean-Rooms|
AWS Entity Resolution||Entity Resolution|||AWS-Entity-Resolution|
AWS Data Exchange||Data Exchange|||AWS-Data-Exchange|
AWS Quick Sight||Quick Sight;QuickSight;Amazon Quick Sight;Amazon QuickSight|Amazon QuickSight;Amazon Quick Sight||Amazon-Quick|[v] 2026-11-09 What's New: 'Amazon Quick Sight, the business intelligence capability in Quick, is now AWS Quick Sight'. The package has no separate QuickSight icon: use the Quick icon.
Amazon Simple Queue Service (Amazon SQS)||Amazon SQS;SQS;Simple Queue Service|||Amazon-Simple-Queue-Service|
Amazon Simple Notification Service (Amazon SNS)||Amazon SNS;SNS;Simple Notification Service|||Amazon-Simple-Notification-Service|[v] SNS Message Data Protection moved to maintenance 2026-03-31.
Amazon EventBridge||EventBridge;EventBridge Scheduler;EventBridge Pipes;event bus|||Amazon-EventBridge|[v] 2026-09-24 What's New: event buses relaunched; the older bus is now called 'Custom event bus - classic'. 2026-01-29: 1 MB event payload.
AWS Step Functions||Step Functions|||AWS-Step-Functions|
Amazon MQ||MQ|||Amazon-MQ|
Amazon Managed Workflows for Apache Airflow (Amazon MWAA)||MWAA;Managed Workflows for Apache Airflow|||Amazon-Managed-Workflows-for-Apache-Airflow|
Amazon AppFlow||AppFlow|||Amazon-AppFlow|
AWS AppSync||AppSync|||AWS-AppSync|
AWS B2B Data Interchange||B2B Data Interchange|||AWS-B2B-Data-Interchange|
Amazon API Gateway||API Gateway;REST API;HTTP API|||Amazon-API-Gateway|
Amazon Virtual Private Cloud (Amazon VPC)||Amazon VPC;VPC;Virtual Private Cloud|||Amazon-Virtual-Private-Cloud|
Elastic Load Balancing||ELB;Application Load Balancer;ALB;Network Load Balancer;NLB;Gateway Load Balancer;GWLB|Classic Load Balancer||Elastic-Load-Balancing|
Amazon Route 53||Route 53;Route53;Route 53 Resolver|||Amazon-Route-53|
Amazon CloudFront||CloudFront|||Amazon-CloudFront|
AWS Global Accelerator||Global Accelerator|||AWS-Global-Accelerator|
AWS Transit Gateway||Transit Gateway;TGW|||AWS-Transit-Gateway|
AWS Cloud WAN||Cloud WAN|||AWS-Cloud-WAN|[v] 2026-12-02 What's New: Policy Dry Run.
AWS Direct Connect||Direct Connect;DX|||AWS-Direct-Connect|
AWS Interconnect||AWS Interconnect - last mile;Interconnect last mile;Interconnect multicloud|||AWS-Interconnect|[v] 'AWS Interconnect - last mile' GA with Megaport 2026-12-04 and with AT&T 2026-11-30 (What's New).
AWS Site-to-Site VPN||Site-to-Site VPN;site-to-site VPN|||AWS-Site-to-Site-VPN|
AWS Client VPN||Client VPN|||AWS-Client-VPN|
AWS PrivateLink||PrivateLink;interface endpoint;VPC endpoint;gateway endpoint|||AWS-PrivateLink|
Amazon VPC Lattice||VPC Lattice|||Amazon-VPC-Lattice|
AWS Cloud Map||Cloud Map|||AWS-Cloud-Map|
AWS App Mesh||App Mesh|||AWS-App-Mesh|[v] Full shutdown: end of support 2026-09-30 (General Reference). Do not draw it; take the alternative from the App Mesh documentation.
AWS Verified Access||Verified Access|||AWS-Verified-Access|
AWS Network Firewall||Network Firewall|||AWS-Network-Firewall|[v] 2026-06-22 What's New: new default stateful action for new firewall policies.
AWS WAF||WAF;web ACL|AWS WAF Classic||AWS-WAF|[v] AWS WAF Classic shutdown 2026-10-07. 2026-11-23: automated discovery and protection for LLM, MCP and A2A endpoints using Bedrock Guardrails.
AWS Shield||Shield;Shield Advanced|||AWS-Shield|
AWS Firewall Manager||Firewall Manager|||AWS-Firewall-Manager|
Amazon Application Recovery Controller (ARC)||ARC;Application Recovery Controller;routing controls|||Amazon-Application-Recovery-Controller|[v] The ARC Readiness Check feature moved to maintenance 2026-03-31 (the General Reference lists that feature only).
AWS Identity and Access Management (IAM)||IAM;IAM role;IAM roles;IAM policy|||AWS-Identity-and-Access-Management|[v] 2026-12-01 What's New: agent and workload identity support in Preview.
AWS IAM Identity Center||IAM Identity Center|AWS Single Sign-On;AWS SSO||AWS-IAM-Identity-Center|Old name [u].
Amazon Cognito||Cognito;Cognito user pool;Cognito identity pool|||Amazon-Cognito|[v] Cognito Sync is in maintenance (2026-06-30).
AWS Organizations||Organizations;service control policy;SCP|||AWS-Organizations|
AWS Control Tower||Control Tower;landing zone|||AWS-Control-Tower|
AWS Resource Access Manager||Resource Access Manager;RAM|||AWS-Resource-Access-Manager|
AWS Directory Service||AWS Managed Microsoft AD;Directory Service|AWS Simple AD||AWS-Directory-Service|[v] 'AWS Directory Service - Simple AD' is in maintenance (2026-06-30).
AWS Key Management Service (AWS KMS)||AWS KMS;KMS;KMS key;customer managed key|||AWS-Key-Management-Service|
AWS CloudHSM||CloudHSM|||AWS-CloudHSM|
AWS Secrets Manager||Secrets Manager|||AWS-Secrets-Manager|
AWS Certificate Manager (ACM)||ACM;Certificate Manager|||AWS-Certificate-Manager|[v] 2026-11-29 What's New: ACM plans, Essentials and Pro, generally available.
AWS Private Certificate Authority||Private CA;AWS Private CA|AWS Certificate Manager Private CA||AWS-Private-Certificate-Authority|
AWS Security Hub||Security Hub;Security Hub CSPM|||AWS-Security-Hub|
Amazon GuardDuty||GuardDuty;GuardDuty AI Protection|||Amazon-GuardDuty|[v] 'Amazon GuardDuty AI Protection for AWS AI workloads' introduced 2026-07-14 (What's New).
Amazon Inspector||Inspector|Amazon Inspector Classic||Amazon-Inspector|[v] Inspector Classic reached end of support 2026-05-20.
Amazon Macie||Macie|||Amazon-Macie|
Amazon Detective||Detective|||Amazon-Detective|
Amazon Security Lake||Security Lake|||Amazon-Security-Lake|
Amazon Verified Permissions||Verified Permissions|||Amazon-Verified-Permissions|
AWS Audit Manager||Audit Manager|||AWS-Audit-Manager|[v] Maintenance since 2026-03-31 (closed to new customers).
AWS Assurance|Security & Identity|Assurance||||[v] GA 2026-12-01 (What's New): AI-powered compliance service, 15+ frameworks, 4,000+ controls. No icon in the package: plain labelled tile (Audit Manager is a different, maintenance-stage service).
AWS Artifact||Artifact|||AWS-Artifact|
AWS Security Incident Response||Security Incident Response|||AWS-Security-Incident-Response|
AWS Payment Cryptography||Payment Cryptography|||AWS-Payment-Cryptography|
AWS Signer||Signer|||AWS-Signer|
AWS CloudTrail||CloudTrail;CloudTrail Lake|||AWS-CloudTrail|[v] CloudTrail Lake is in maintenance (2026-03-31).
Amazon CloudWatch||CloudWatch;CloudWatch Logs;CloudWatch alarms;Application Signals|||Amazon-CloudWatch|[v] 'Amazon CloudWatch Omni' appears in 2026-12-01 What's New (agent experiments, agent cost, SLOs); not verified further.
AWS Config||Config;Config rules|||AWS-Config|
AWS Systems Manager||Systems Manager;SSM;Session Manager;Parameter Store|||AWS-Systems-Manager|[v] Application Manager (2026-06-30), Change Manager and Incident Manager (2025-11-07) are in maintenance.
AWS CloudFormation||CloudFormation|||AWS-CloudFormation|
AWS Cloud Development Kit (AWS CDK)||AWS CDK;CDK|||AWS-Cloud-Development-Kit|
AWS Infrastructure Composer||Infrastructure Composer|AWS Application Composer||AWS-Infrastructure-Composer|[v] Standalone console end of support 2026-12-07 (sunset table); visual authoring stays in the AWS Toolkit for Visual Studio Code.
AWS Service Catalog||Service Catalog|||AWS-Service-Catalog|
AWS Trusted Advisor||Trusted Advisor|||AWS-Trusted-Advisor|
AWS Well-Architected Tool||Well-Architected Tool|||AWS-Well-Architected-Tool|[v] 2026-10-01 What's New: AWS Well-Architected Agent in Preview.
AWS Health||AWS Health Dashboard;Health Dashboard|AWS Personal Health Dashboard||AWS-Health-Dashboard|
AWS Resilience Hub||Resilience Hub|||AWS-Resilience-Hub|
AWS Fault Injection Service||Fault Injection Service;FIS|||AWS-Fault-Injection-Service|
AWS Resource Explorer||Resource Explorer|||AWS-Resource-Explorer|
AWS User Notifications||User Notifications|||AWS-User-Notifications|
AWS Chatbot||Amazon Q Developer in chat applications|AWS Chatbot||AWS-Chatbot|[v] 2025-02-26 What's New: 'AWS Chatbot is now named Amazon Q Developer'. The icon file is still AWS-Chatbot. Check the current console name.
Amazon Managed Grafana||Managed Grafana;Grafana|||Amazon-Managed-Grafana|
Amazon Managed Service for Prometheus||Managed Service for Prometheus;AMP|||Amazon-Managed-Service-for-Prometheus|
AWS X-Ray||X-Ray|||AWS-X-Ray|
AWS Distro for OpenTelemetry||ADOT|||AWS-Distro-for-OpenTelemetry|
AWS Compute Optimizer||Compute Optimizer|||AWS-Compute-Optimizer|
AWS Cost Explorer||Cost Explorer|||AWS-Cost-Explorer|
AWS Budgets||Budgets|||AWS-Budgets|
AWS Cost and Usage Report||Cost and Usage Report;CUR|||AWS-Cost-and-Usage-Report|
Savings Plans||Savings Plans|||Savings-Plans|
AWS Ops Agent||Ops Agent|AWS DevOps Agent;DevOps Agent||AWS-DevOps-Agent|[v] 2026-12-02 What's New: 'AWS Ops Agent (formerly AWS DevOps Agent)'. The icon file is still AWS-DevOps-Agent. Amazon DevOps Guru is in sunset (end of support 2027-09-29).
AWS Ops Agent for FinOps||Ops Agent for FinOps|AWS FinOps Agent;FinOps Agent||AWS-FinOps-Agent|[v] 2026-12-02 What's New: 'AWS Ops Agent for FinOps (Preview. Formerly known as AWS FinOps Agent)'. The icon file is still AWS-FinOps-Agent.
AWS Continuum||Continuum;AWS Continuum for penetration testing;AWS Continuum for security|AWS Security Agent||AWS-Security-Agent|[v] AWS Continuum announced 2026-06-17; 'AWS Continuum for penetration testing, formerly AWS Security Agent' GA 2026-12-01; other Continuum parts (agents, threats, software supply chain, web app) are Preview or Gated Preview. The icon file is still AWS-Security-Agent.
Amazon Bedrock||Bedrock;Amazon Bedrock Guardrails;Bedrock Guardrails;Bedrock Knowledge Bases;Knowledge Bases for Amazon Bedrock;Bedrock Managed Knowledge Base;Managed Knowledge Base;Bedrock Managed Agents;Bedrock Data Automation;Bedrock Flows;Bedrock Prompt Management;Bedrock cross-Region inference|||Amazon-Bedrock|[v] New Bedrock console 2026-12-07; Bedrock Gateway and smart routing in Gated Preview 2026-12-01; Guardrails cross-account safeguards GA 2026-04-03, stateful guardrails Gated Preview 2026-11-29; 'Amazon Bedrock Managed Knowledge Base' GA 2026-06-17 (managed RAG); 'Bedrock Managed Agents, powered by OpenAI' Preview 2026-09-29. Guardrails, Knowledge Bases, Data Automation and Flows have no icon of their own: Bedrock icon plus label.
Amazon Bedrock Agents Classic||Bedrock Agents;Agents for Amazon Bedrock|Amazon Bedrock Agents||Amazon-Bedrock|[v] 'Amazon Bedrock Agents (launched November 2023) is now Amazon Bedrock Agents Classic' and in maintenance from 2026-06-30 (closed to new customers).
Amazon Bedrock AgentCore||AgentCore;AgentCore Runtime;AgentCore Gateway;AgentCore Memory;AgentCore Identity;AgentCore Policy;AgentCore harness;AgentCore Evaluations|||Amazon-Bedrock-AgentCore|[v] GA 2025-10-13; Policy GA 2026-03-03; Evaluations GA 2026-03-31; harness GA 2026-06-17; payments GA 2026-08-18; CLI 1.0 2026-10-28.
AWS Agent Registry|Artificial Intelligence|Agent Registry||||[v] GA 2026-08-31 (What's New: private governed catalogue for agents, tools, skills and MCP servers); fleet view added 2026-12-01. No icon in the package: plain labelled tile.
Amazon Nova||Nova;Nova 2;Nova 2 Lite;Nova 2 Pro;Nova 2 Sonic;Nova 2.5 Sonic;Nova Act;Nova Forge|||Amazon-Nova|[v] Nova 2 models announced 2025-12-02 (Lite available, Pro Preview); Nova Forge announced 2025-12-02; Nova Act GA 2025-12-02; Nova 2.5 Sonic 2026-10-05. Check the Bedrock model catalogue for current model status per Region.
Amazon Ergo|Artificial Intelligence|Ergo||||[v] 'Amazon Ergo' open weight foundation model available on Bedrock 2026-12-01 (What's New). No icon of its own: plain labelled tile.
Amazon Q||Amazon Q Developer;Amazon Q Business;AWS assistant|Amazon CodeWhisperer||Amazon-Q|[v] 'Amazon Q Developer in the AWS Management Console ... is now called the AWS assistant' 2026-11-05; Amazon Q Developer IDE plugins in sunset (end of support 2027-04-30; alternative Kiro); Amazon Q Business in maintenance (2026-06-30).
Kiro|Artificial Intelligence|Kiro IDE||||[v] The agentic IDE named as alternative to Amazon Q Developer IDE plugins (General Reference). No Kiro icon in the package: plain labelled tile.
AWS Quick||Quick;Quick Suite;AWS Quick Max|Amazon Quick;Amazon Quick Suite||Amazon-Quick|[v] 2026-11-09 What's New: 'Amazon Quick is now AWS Quick'. Icon file is still Amazon-Quick. 'Quick Suite' [u].
AWS Context|Artificial Intelligence|||||[v] GA 2026-12-01 (What's New): shared business context for agents. No icon in the package: plain labelled tile.
AWS Greenlight|Artificial Intelligence|Greenlight||||[v] Preview 2026-12-01 (What's New); automated reasoning service that keeps agents within bounds. No icon of its own: plain labelled tile.
AWS Transform||Transform|||AWS-Transform|
Amazon Rekognition||Rekognition|||Amazon-Rekognition|[v] Streaming Events and Batch Image Content Moderation moved to maintenance 2026-03-31.
Amazon Textract||Textract|||Amazon-Textract|
Amazon Comprehend||Comprehend|||Amazon-Comprehend|[v] Topic Modeling, Event Detection and Prompt Safety Classification features moved to maintenance 2026-03-31.
Amazon Transcribe||Transcribe|||Amazon-Transcribe|
Amazon Translate||Translate|||Amazon-Translate|
Amazon Polly||Polly|||Amazon-Polly|
Amazon Lex||Lex|||Amazon-Lex|
Amazon Kendra||Kendra|||Amazon-Kendra|[v] Maintenance since 2026-06-30 (closed to new customers).
Amazon Personalize||Personalize|||Amazon-Personalize|
Amazon Forecast||Forecast|||Amazon-Forecast|[v] Maintenance since 2024-07-29; alternative named by AWS: Amazon SageMaker Canvas.
Amazon Fraud Detector||Fraud Detector|||Amazon-Fraud-Detector|[v] Maintenance since 2025-10-07.
Amazon CodeGuru||CodeGuru;CodeGuru Reviewer|||Amazon-CodeGuru|[v] CodeGuru Reviewer maintenance since 2025-10-07.
Amazon DevOps Guru||DevOps Guru|||Amazon-DevOps-Guru|[v] Sunset: end of support 2027-09-29.
Amazon Connect||Connect;Amazon Connect Customer|||Amazon-Connect|[v] Product listing now shows 'Amazon Connect Customer' and further Connect products (Health, Talent, Decisions).
AWS End User Messaging||End User Messaging|AWS End User Messaging SMS||AWS-End-User-Messaging|Takes over SMS, voice, push and OTP APIs from Pinpoint [v: Pinpoint docs].
Amazon Pinpoint||Pinpoint|||Amazon-Pinpoint|[v] End of support 2026-10-30 (General Reference shutdown table; Pinpoint docs banner). Do not draw it.
Amazon Simple Email Service (Amazon SES)||Amazon SES;SES|||Amazon-Simple-Email-Service|
Amazon WorkSpaces||WorkSpaces;WorkSpaces Personal;WorkSpaces Applications|||Amazon-WorkSpaces|[v] WorkSpaces PCoIP and Pool in sunset (2027-06-30), Thin Client in sunset (2027-03-31), Secure Browser in maintenance (2026-09-29).
Amazon WorkMail||WorkMail|||Amazon-WorkMail|[v] Sunset: end of support 2027-03-31.
Amazon Chime||Chime|||Amazon-Chime|[v] Amazon Chime shutdown 2026-02-20. Chime SDK is separate (SIP Media Application in maintenance).
Amazon Location Service||Location Service|||Amazon-Location-Service|
AWS Amplify||Amplify|||AWS-Amplify|[v] 2026-11-30 What's New: 'Reintroducing AWS Amplify' with hosting, PostgreSQL database, auth and Data API in one service; existing apps continue unchanged.
AWS AppConfig||AppConfig|||AWS-AppConfig|
AWS CodeBuild||CodeBuild|||AWS-CodeBuild|
AWS CodePipeline||CodePipeline|||AWS-CodePipeline|
AWS CodeDeploy||CodeDeploy|||AWS-CodeDeploy|
AWS CodeCommit||CodeCommit|||AWS-CodeCommit|
AWS CodeArtifact||CodeArtifact|||AWS-CodeArtifact|
Amazon CodeCatalyst||CodeCatalyst|||Amazon-CodeCatalyst|[v] Maintenance since 2025-11-07.
AWS Cloud9||Cloud9|||AWS-Cloud9|[v] Maintenance since 2024-07-25.
AWS CloudShell||CloudShell|||AWS-CloudShell|
AWS Proton||Proton|||AWS-Proton|[v] Shutdown 2026-10-07 (General Reference).
AWS Application Migration Service (AWS MGN)||MGN;Application Migration Service|||AWS-Application-Migration-Service|
AWS Application Discovery Service||Application Discovery Service|||AWS-Application-Discovery-Service|[v] Maintenance since 2025-10-07.
AWS Migration Hub|Migration & Modernization|Migration Hub||||[v] Maintenance since 2025-11-07. No icon in the package.
AWS Mainframe Modernization||Mainframe Modernization|||AWS-Mainframe-Modernization|[v] Managed Runtime and Self-Managed experiences are in maintenance.
AWS DataSync||DataSync|||AWS-DataSync|
AWS Transfer Family||Transfer Family|||AWS-Transfer-Family|
AWS IoT Core||IoT Core|||AWS-IoT-Core|
AWS IoT Greengrass||Greengrass|||AWS-IoT-Greengrass|[v] IoT Greengrass V1 shutdown 2026-10-07; V2 is current.
AWS IoT SiteWise||IoT SiteWise|||AWS-IoT-SiteWise|
AWS IoT FleetWise||FleetWise|||AWS-IoT-FleetWise|[v] Maintenance since 2026-03-31.
AWS IoT Events||IoT Events|||AWS-IoT-Events|[v] Shutdown 2026-05-20: do not draw it.
AWS Supply Chain||Supply Chain|||AWS-Supply-Chain|
AWS Marketplace||Marketplace|||AWS-Marketplace|
"""


def human(s):
    return s.replace("-", " ").strip()


def load_index():
    p = os.path.join(ICONS, "index.json")
    if not os.path.exists(p):
        sys.exit("No icon index: run fetch_icons.py download --yes (after asking) or reindex first.")
    return json.load(open(p))


def sp(s):
    return [x.strip() for x in s.split(";") if x.strip()]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main():
    idx = load_index()
    svc_icons = {}
    for e in idx["entries"]:
        if e["kind"] == "service" and (e["key"] not in svc_icons or e["variant"] in (None, "light")):
            svc_icons[e["key"]] = e
    res_icons = {e["key"]: e for e in idx["entries"] if e["kind"] == "resource" and e["variant"] in (None, "light")}
    out, used = [], set()
    for line in T.strip().splitlines():
        cells = (line.split("|") + [""] * 7)[:7]
        name, cat, al, old, lab, icon, note = [c.strip() for c in cells]
        ent = svc_icons.get(icon) or res_icons.get(icon)
        if icon and not ent:
            print(f"WARNING: icon key '{icon}' for '{name}' is not in the installed package", file=sys.stderr)
        if icon:
            used.add(icon)
        out.append({"name": name, "category": cat or (ent["category"] if ent else ""), "aliases": sp(al), "old_names": sp(old),
                    "label_aliases": sp(lab), "icon": icon if ent else "", "icon_kind": ent["kind"] if ent else "", "note": note, "curated": True})
    # every other service icon in the package becomes a plain entry so that nothing in the library is unnamed
    have = {norm(o["name"]) for o in out} | {norm(a) for o in out for a in o["aliases"]}
    for key, e in sorted(svc_icons.items()):
        if key in used or norm(e["name"]) in have or e["variant"]:
            continue
        out.append({"name": e["name"], "category": e["category"], "aliases": [], "old_names": [], "label_aliases": [], "icon": key,
                    "icon_kind": "service", "note": "", "curated": False})
    # lifecycle stage from AWS's own tables, matched by exact base name only
    life = []
    if os.path.exists(LIFE):
        life = json.load(open(LIFE))["services"]
    for o in out:
        names = {norm(o["name"]), norm(re.sub(r"\s*\(.*?\)", "", o["name"]))} | {norm(a) for a in o["aliases"]} | {norm(a) for a in o["old_names"]}
        for x in life:
            base = re.split(r"\s+[–-]\s+", x["service"])[0]
            if x["service"] != base:
                continue  # sub-features such as 'Amazon Kendra - GenAI index' are not whole-service entries
            if norm(base) in names or norm(re.sub(r"\s*\(.*?\)", "", base)) in names:
                o["lifecycle"] = {"stage": x["stage"], "announced": x["announced"], "end_of_support": x["end_of_support"]}
    p = os.path.join(HERE, "catalogue.json")
    with open(p, "w") as f:
        json.dump({"note": "Canonical AWS service names with aliases and icon keys. Names follow the icon package and AWS's own pages as of the dates in "
                           "references/research-log.md. Status is NOT recorded here, except the lifecycle stage copied from AWS's tables: see the service register.",
                   "icon_release": idx["release_date"], "services": out}, f, indent=1)
    n_life = sum(1 for o in out if o.get("lifecycle"))
    print(f"wrote {p}: {len(out)} services ({sum(1 for o in out if o['curated'])} curated, {n_life} with a lifecycle stage)")


main()
