# Currency check: is each service current, open to new customers, available in-Region and named correctly today?

AWS status is per **feature, per Region and per customer type**, and it changes every week (the What's New feed carried about 2,600 posts between 1 January and 8 December 2026). AWS also retires services on a quarterly cycle. This file says where to look, how to record what you find, and which known changes to re-check every time.

## 1. Procedure

1. Get today's date: `python3 scripts/asof.py`. Write it on everything as the as-of date.
2. Refresh the lifecycle snapshot: `python3 scripts/aws_lifecycle.py refresh` (reads AWS's own maintenance, sunset and shutdown tables).
3. List every service, feature and Region in the design (`service_register.py init`). Split products into the features you actually rely on, for example "Amazon Aurora DSQL multi-Region cluster" separately from "Amazon Aurora DSQL", "Amazon Bedrock Guardrails" separately from "Amazon Bedrock", "AgentCore Runtime" separately from "AgentCore Memory".
4. For each row run `python3 scripts/aws_lookup.py "<service or feature>"` (add `--since YYYY-MM-DD`, or `--region "Europe (London)"`). It reads the What's New feed and the lifecycle tables. Then open the documentation page for the feature and the **Region table** for the target Region; the posts alone are not proof of Region availability.
5. Record status (GA, Preview, Gated preview, Maintenance, Sunset, Shutdown, Unknown), the exact feature checked, Region availability, end-of-support dates, renames, the source URL, the page date and the date checked.
6. Run `python3 scripts/service_register.py check <register.csv> --contract-end <date>` and resolve every flag, or record the decision.

Statuses (AWS wording where AWS has one):
- **GA**: generally available, with an SLA where the service has one.
- **Preview**: public preview; no SLA; may change or be withdrawn. **Gated preview**: you must be accepted by AWS first.
- **Maintenance**: *closed to new customers*; existing customers keep it; AWS keeps operating it but adds nothing. A new design must not depend on it.
- **Sunset**: an end-of-support date is announced (typically 12 months).
- **Shutdown**: end of support reached; gone.
- **Unknown**: could not confirm. Say so in the deliverable.

## 2. Sources, in order of trust

| Source | Use it for | URL |
|---|---|---|
| AWS General Reference, lifecycle tables | Which services are in maintenance, sunset or shutdown, with dates and alternatives | https://docs.aws.amazon.com/general/latest/gr/maintenance_services.html · https://docs.aws.amazon.com/general/latest/gr/sunset_services.html · https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html |
| "AWS Service Availability Updates" posts | The quarterly announcements behind those tables (seen: 13 Oct 2025, 31 Mar, 30 Jun, 29 Sep 2026); AWS's Product Lifecycle page is described in the launch blog | https://aws.amazon.com/blogs/aws/introducing-the-aws-product-lifecycle-page-and-aws-service-availability-updates/ |
| What's New | Announcements of GA, preview, renames, Region launches (the feed behind https://aws.amazon.com/new/) | `scripts/aws_lookup.py` |
| Service documentation | Features, limits, quotas, Region tables, "availability change" guides | https://docs.aws.amazon.com |
| AWS Regions page | The list of Regions, Availability Zones and opt-in status | https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html |
| AWS Services by Region | Product and feature availability per Region | https://aws.amazon.com/about-aws/global-infrastructure/regional-product-services/ |
| Service Level Agreements | SLA percentages and conditions | https://aws.amazon.com/legal/service-level-agreements/ |
| Compliance programmes and services in scope | Which services are in scope for SOC, ISO, FedRAMP, and so on | https://aws.amazon.com/compliance/services-in-scope/ |
| Products page | Current product names and one-line descriptions (**lags renames**: see below) | https://aws.amazon.com/products/ |
| Well-Architected Framework | Current guidance (updated 16 Nov 2026) | https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html |

Blogs, partner posts and community answers are leads, not evidence. Confirm in documentation or What's New.

**Sources lag each other.** On 9 December 2026 the products page (updated 9 Nov 2026) still listed "AWS DevOps Agent", "AWS FinOps Agent" and "AWS Security Agent", while What's New had announced on 1 and 2 December that they are now AWS Ops Agent, AWS Ops Agent for FinOps and AWS Continuum for penetration testing; the lifecycle table still said "AWS DevOps Agent" as the alternative to Amazon DevOps Guru. The newest dated What's New post wins; say which source you followed.

## 3. Watch list: renames, lifecycle changes and new names to re-check every time

"Verified" means the statement was checked against the source named on 9 December 2026. "Not re-verified" means a long-standing fact kept from memory, which this research did not re-check.

### 3.1 Renames (verified in What's New unless stated)

| Old name | Current name | Date | Notes |
|---|---|---|---|
| AWS DevOps Agent | **AWS Ops Agent** | 2 Dec 2026 | Same service; icon file still `AWS-DevOps-Agent` |
| AWS FinOps Agent | **AWS Ops Agent for FinOps** (Preview) | 2 Dec 2026 | |
| AWS Security Agent | **AWS Continuum for penetration testing** (GA); AWS Continuum announced 17 Jun 2026 | 1 Dec 2026 | Other Continuum parts are Preview or Gated Preview |
| Amazon Quick | **AWS Quick**; Amazon Quick Sight is now **AWS Quick Sight** | 9 Nov 2026 | |
| Amazon Q Developer in the AWS Management Console and Console Mobile Apps | **AWS assistant** | 5 Nov 2026 | Amazon Q Developer IDE plugins are in sunset (end of support 30 Apr 2027; alternative: Kiro) |
| AWS Chatbot | Amazon Q Developer (in chat applications) | 26 Feb 2025 | Check the current console name; the icon file is still `AWS-Chatbot` |
| Amazon Bedrock Agents | **Amazon Bedrock Agents Classic** (maintenance) | 30 Jun 2026 | AgentCore and Bedrock Managed Agents (Preview, 29 Sep 2026) are the newer routes |
| Lambda functions | **Lambda Event Functions** (wording in the 18 Nov 2026 post); custom runtimes renamed "bring your own language" | 18 Nov 2026 | Check which name the audience uses |
| EventBridge custom event bus | **Custom event bus - classic**; a new enhanced Custom event bus was launched alongside it | 24 Sep 2026 | Read the post before drawing either |
| FedRAMP Moderate / High | **FedRAMP Class C / Class D** | Aug 2026 onward | Appears in service-scope posts |
| Amazon Kinesis Data Analytics for SQL | gone (end of support 27 Jan 2026); Managed Service for Apache Flink is the current service | | |
| Amazon Kinesis Data Firehose → Amazon Data Firehose; AWS Single Sign-On → IAM Identity Center; Amazon Elasticsearch Service → OpenSearch Service; Amazon SageMaker (ML) → SageMaker AI (the name "Amazon SageMaker" now means the data, analytics and AI centre, Unified Studio) | | | Not re-verified, except that the icon package and products page use the new names |

### 3.2 Closed to new customers (maintenance), per the General Reference table read 9 December 2026

AWS App Runner (31 Mar 2026), AWS Audit Manager (31 Mar 2026), Amazon Kendra (30 Jun 2026), Amazon Q Business (30 Jun 2026), Amazon Bedrock Agents Classic (30 Jun 2026), AWS CloudTrail Lake (31 Mar 2026), Amazon Cognito Sync, AWS Directory Service Simple AD, AWS Systems Manager Application Manager (all 30 Jun 2026), AWS Systems Manager Change Manager and Incident Manager, AWS Migration Hub, Amazon CodeCatalyst, Amazon CodeGuru Reviewer, Amazon Fraud Detector, AWS Application Discovery Service, Amazon S3 Object Lambda (all 7 Nov 2025 or 7 Oct 2025), AWS Cloud9 (25 Jul 2024), Amazon CloudSearch (25 Jul 2024), Amazon Forecast (29 Jul 2024), Amazon Timestream for LiveAnalytics (20 Jun 2025), Amazon Chime SDK SIP Media Application and Amazon WorkSpaces Secure Browser (29 Sep 2026), and the SageMaker AI features A2I, Clarify, Debugger, GeoSpatial, Ground Truth, Model Monitor, Role Manager, Studio Lab (30 Jun 2026). The full table is in `references/lifecycle.json`; read it with `scripts/aws_lifecycle.py list --stage maintenance`.

### 3.3 Sunset (end-of-support date announced), same source

Amazon Managed Blockchain, Amazon DevOps Guru, AWS Backint Agent for SAP ASE (29 and 30 Sep 2027); AWS Infrastructure Composer standalone console (7 Dec 2026, now passed); AWS Managed Services (AMS) Advanced, AWS re:Post Private, Amazon SageMaker AI Profiler, Amazon WorkSpaces PCoIP and Pool (30 Jun 2027); Amazon Q Developer IDE plugins (30 Apr 2027); Amazon RDS Custom for Oracle, AWS Service Management Connector, Amazon WorkMail, Amazon WorkSpaces Thin Client (31 Mar 2027).

### 3.4 Shut down (62 entries), including recent ones

AWS App Mesh (30 Sep 2026), Amazon Pinpoint (30 Oct 2026), AWS Proton, Amazon FinSpace, Amazon Lookout for Equipment, AWS WAF Classic, AWS IoT Greengrass V1 (all 7 Oct 2026), Amazon Mechanical Turk (29 Sep 2026), AWS IoT Events, AWS Panorama, Amazon Inspector Classic (20 May 2026), Amazon Chime (20 Feb 2026), Amazon Kinesis Data Analytics for SQL (27 Jan 2026), AWS Snowball Edge (12 Nov 2025), Amazon QLDB (31 Jul 2025), Amazon WorkDocs (25 Apr 2025).

### 3.5 New names and products worth knowing (verified in What's New; each is dated in `whats-new-digest.md`)

Amazon Bedrock AgentCore (GA 13 Oct 2025; Policy, Evaluations, harness, payments GA during 2026); Amazon Bedrock Managed Knowledge Base (GA 17 Jun 2026); Amazon Bedrock Gateway and smart routing (Gated Preview, 1 Dec 2026); Amazon Nova 2 (2 Dec 2025), Nova Forge, Nova Act (GA); Amazon Ergo (open weight model on Bedrock, 1 Dec 2026); AWS Agent Registry (GA 31 Aug 2026); Amazon S3 Vectors (GA 2 Dec 2025); Amazon S3 Files (announced 7 Apr 2026); Amazon S3 Tables (current, 8 Dec 2026 post raises the limit to 100,000 tables per table bucket); Amazon Aurora DSQL (GA 27 May 2025); AWS Interconnect - last mile (GA 30 Nov and 4 Dec 2026); AWS Context (GA 1 Dec 2026); AWS Greenlight (Preview, 1 Dec 2026); AWS Assurance (GA 1 Dec 2026); AWS Well-Architected Agent (Preview, 1 Oct 2026); AWS Certificate Manager plans Essentials and Pro (GA 29 Nov 2026); Amazon ECS Gateway (20 Oct 2026); Amazon EBS multi-AZ volumes and Adaptive Volumes (30 Nov 2026); AWS Transform; Kiro. The Amplify service was "reintroduced" on 30 Nov 2026 with hosting, database, authentication and a Data API in one service.

## 4. How to word status in documents

- GA, confirmed: "Amazon S3 Vectors (generally available)". Keep the source in the register, not in the bid text.
- Preview or gated preview: name it, say it is in preview, give the fallback: "AWS Greenlight is in preview; until it is generally available the service uses <alternative>."
- Maintenance: do not put it in a new design; if the customer already uses it, say so and show the migration path.
- Unknown: do not write "generally available". Write the plain capability and add the item to the open-items list.
- Never write a blanket "all services are generally available" unless every row in the register is GA with a source dated within 30 days.
- Do not state that a service is available in a Region (for example London) because it is available "in Europe". Quote the Region table.
