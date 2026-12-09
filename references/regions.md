# Regions, Availability Zones and availability caveats

Source: AWS Regions page, https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html (read 9 December 2026), and the AWS Global Infrastructure page, https://aws.amazon.com/about-aws/global-infrastructure/regions_az/ (read 9 December 2026). Re-read both before relying on this file.

## Counts

- The docs page says: "There are currently **34 Regions**" for an AWS account (the table below).
- AWS GovCloud (US-East) and (US-West) are only visible to AWS GovCloud (US) accounts; Beijing and Ningxia are only visible to AWS (China) accounts (docs page).
- The **AWS European Sovereign Cloud** (Germany, Region code `eusc-de-east-1`) is a separate partition; it appears in What's New posts (for example 16 Apr 2026, 4 Aug 2026). Check its service list separately; do not assume a service offered in other Regions is there. Region code seen in the posts; the docs Regions table above does not list it.
- The Global Infrastructure page says: "124 Availability Zones within 39 Geographic Regions, with announced plans for 7 more Availability Zones and 2 more AWS Regions in the Kingdom of Saudi Arabia, and Chile." The split of 39 is not stated there; 34 + 2 GovCloud + 2 China + 1 European Sovereign Cloud = 39 is an inference.
- Regions launched after 20 March 2019 are **disabled by default** and must be enabled per account (list below). 17 Regions are enabled by default.
- US West (N. California): newer accounts can access two Availability Zones, not three (footnote on the docs page).

## The 34 Regions (docs table, 9 December 2026)

| Code | Name | AZs | Opt-in |
|---|---|---|---|
| `us-east-1` | US East (N. Virginia) | 6 | Not required |
| `us-east-2` | US East (Ohio) | 3 | Not required |
| `us-west-1` | US West (N. California) | 3 † | Not required |
| `us-west-2` | US West (Oregon) | 4 | Not required |
| `af-south-1` | Africa (Cape Town) | 3 | Required |
| `ap-east-1` | Asia Pacific (Hong Kong) | 3 | Required |
| `ap-south-2` | Asia Pacific (Hyderabad) | 3 | Required |
| `ap-southeast-3` | Asia Pacific (Jakarta) | 3 | Required |
| `ap-southeast-5` | Asia Pacific (Malaysia) | 3 | Required |
| `ap-southeast-4` | Asia Pacific (Melbourne) | 3 | Required |
| `ap-south-1` | Asia Pacific (Mumbai) | 3 | Not required |
| `ap-southeast-6` | Asia Pacific (New Zealand) | 3 | Required |
| `ap-northeast-3` | Asia Pacific (Osaka) | 3 | Not required |
| `ap-northeast-2` | Asia Pacific (Seoul) | 4 | Not required |
| `ap-southeast-1` | Asia Pacific (Singapore) | 3 | Not required |
| `ap-southeast-2` | Asia Pacific (Sydney) | 3 | Not required |
| `ap-east-2` | Asia Pacific (Taipei) | 3 | Required |
| `ap-southeast-7` | Asia Pacific (Thailand) | 3 | Required |
| `ap-northeast-1` | Asia Pacific (Tokyo) | 4 | Not required |
| `ca-central-1` | Canada (Central) | 3 | Not required |
| `ca-west-1` | Canada West (Calgary) | 3 | Required |
| `eu-central-1` | Europe (Frankfurt) | 3 | Not required |
| `eu-west-1` | Europe (Ireland) | 3 | Not required |
| `eu-west-2` | Europe (London) | 3 | Not required |
| `eu-south-1` | Europe (Milan) | 3 | Required |
| `eu-west-3` | Europe (Paris) | 3 | Not required |
| `eu-south-2` | Europe (Spain) | 3 | Required |
| `eu-north-1` | Europe (Stockholm) | 3 | Not required |
| `eu-central-2` | Europe (Zurich) | 3 | Required |
| `il-central-1` | Israel (Tel Aviv) | 3 | Required |
| `mx-central-1` | Mexico (Central) | 3 | Required |
| `me-south-1` | Middle East (Bahrain) | 3 | Required |
| `me-central-1` | Middle East (UAE) | 3 | Required |
| `sa-east-1` | South America (São Paulo) | 3 | Not required |

## Availability caveats that change designs

1. **Features arrive Region by Region.** A service that is "generally available" is not necessarily in the Region you must use. Examples from What's New, checked 9 December 2026:
   - Amazon S3 Vectors: GA 2 Dec 2025; "17 additional AWS Regions" 31 Mar 2026; AWS GovCloud (US) 7 Jul 2026; AWS European Sovereign Cloud 4 Aug 2026. A What's New search for "S3 Vectors" restricted to posts that mention London returned no post, so **London availability is Unknown: verify it in the S3 Vectors documentation**.
   - Amazon Aurora DSQL: GA 27 May 2025; further Regions 3 Jul 2025; Frankfurt 23 Oct 2025; 11 Feb 2026 ("additional AWS Regions"); 11 May 2026 (Hong Kong, Mumbai, Singapore, Stockholm, São Paulo), Spain 14 Jul 2026; multi-Region clusters added in Stockholm, Spain, Mumbai and Singapore 31 Jul 2026; multi-Region peering across continents 19 Nov 2026.
   - Amazon Bedrock AgentCore: GA 13 Oct 2025; São Paulo 1 May 2026; GovCloud (US-West) 5 May 2026; four more Regions 1 Jul 2026; runtime instances in six more Regions 16 Nov 2026.
   Treat these as examples of the pattern: always check the feature's own Region list.
2. **Bedrock model availability and inference routing.** Model availability differs by Region. Cross-Region inference profiles route requests across Regions: What's New of 7 Dec 2026 describes a "Japan geographic inference profile" that keeps processing within Tokyo and Osaka, and a "Global cross-Region inference" option appeared for another model on 5 Dec 2025. If data residency matters, draw the inference profile and say which Regions it may use.
3. **Opt-in Regions** need enabling and some global services behave differently there. Say so on the networking or governance page.
4. **Local Zones and Dedicated Local Zones** extend a parent Region; new Local Zones opened in 2026 (for example Istanbul 20 May, Hanoi 19 Jun, Athens 20 Jul, Bogotá 20 Nov). Check which services each Local Zone offers.
5. **Sovereignty and isolated partitions** (European Sovereign Cloud, GovCloud, China) have separate accounts, separate endpoints and different service lists. FedRAMP names changed in 2026 (Moderate is now Class C, High is Class D).
6. **Account-level quotas and opt-ins** are not visible in any public Region table.

## Where to look

| Question | Source |
|---|---|
| Is Region X open and how many AZs? | the Regions page above |
| Is service or feature Y in Region X? | https://aws.amazon.com/about-aws/global-infrastructure/regional-product-services/ and the service's own documentation |
| Did Y launch in X recently? | `python3 scripts/aws_lookup.py "Y" --region "Europe (London)"` (a missing post is not proof of absence) |
| Which compliance programmes cover Y in X? | https://aws.amazon.com/compliance/services-in-scope/ |
