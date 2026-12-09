# Research log: what was checked, where, and what could not be verified

Research date: **9 December 2026** (the date on the machine; AWS re:Invent 2026 ended days earlier). Icon release: **31 July 2026**. Everything below was read from AWS's own sites unless stated. The skill carries these facts as dated evidence, not as a standing truth: re-run the scripts before relying on them.

## 1. Sources read

| # | Source | What was taken | How |
|---|---|---|---|
| 1 | AWS Architecture Icons page, https://aws.amazon.com/architecture/icons/ | Newest release, download links, quarterly release rhythm ("No releases occur in Q4"), permission wording | HTTP fetch, parsed |
| 2 | `Icon-package_07312026.zip` (13,988,918 bytes, SHA-256 `d2d166c4...c6526`) | All icons: 305 service, 513 resource, 26 category, 15 group SVGs kept (8,426 zip entries incl. PNG and macOS metadata) | Downloaded to a scratch folder, unzipped, indexed |
| 3 | `Microsoft-PPTx-toolkits_07312026.zip` (18,900,782 bytes, SHA-256 `49b19b5c...8221`), the "AWS Architecture Icons Deck" for light and dark backgrounds, "Release 24-2026.07.31" | Official guidelines (label size, arrows, callouts, groups, do and don't), "What's New" slide, usage sentence | Downloaded, slide text read; **not redistributed** in the skill |
| 4 | AWS Trademark Guidelines & License Terms, https://aws.amazon.com/trademark-guidelines/ (last updated 5 Nov 2026) | Licence and fair-use terms; list of AWS Marks (184 lines) | HTTP fetch, read |
| 5 | AWS products page data (244 service listings), https://aws.amazon.com/products/ | Current names, categories, descriptions | The page's directory data, `references/products-snapshot-2026-12-09.json` |
| 6 | AWS What's New directory (the feed behind https://aws.amazon.com/new/) | 7,513 posts (4,922 for 2025, 2,591 for 2026 to 8 Dec) downloaded; searched for renames, launches, previews, Region launches, lifecycle wording; `references/whats-new-digest.md` | AWS directory API, local filtering |
| 7 | AWS General Reference lifecycle tables: maintenance, sunset, full shutdown, https://docs.aws.amazon.com/general/latest/gr/ | 56 maintenance, 14 sunset, 62 shutdown entries -> `references/lifecycle.json` | Markdown versions of the pages |
| 8 | "AWS Service Availability Updates" posts (13 Oct 2025, 31 Mar, 30 Jun, 29 Sep 2026) and the Product Lifecycle launch blog | Dates and categories of lifecycle changes | What's New, search |
| 9 | AWS Well-Architected Framework, https://docs.aws.amazon.com/wellarchitected/latest/framework/ (last updated 16 Nov 2026) and its release notes | Restructure on 16 Nov 2026; six pillars + Cloud Foundations + Cloud Workloads; pillar pages exist | Docs pages, markdown versions |
| 10 | AWS Regions page, https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html and Global Infrastructure page | 34 Regions with codes, AZ counts, opt-in status; 124 AZs in 39 Geographic Regions; announced Saudi Arabia and Chile | HTTP fetch |
| 11 | Amazon Pinpoint documentation banner | End of support 30 Oct 2026 and the End User Messaging pointer | HTTP fetch |
| 12 | OWASP Gen AI Security Project pages: LLM Top 10 2026, Agentic Top 10 2026 | Current risk names | HTTP fetch (non-AWS source) |
| 13 | Existing Azure Architecture skill (local) | Layout, conventions, script ideas | Read only |

## 2. Verified (checked against the source named, 9 December 2026)

- The icon release, its source URL, size and checksum; that AWS states no icon release in Q4; the icon contents and names; that no licence file ships in the zip.
- The usage sentence on the icon page and in the deck; the Trademark Guidelines clauses quoted in `icons.md`.
- Every rename, lifecycle stage and launch tagged "verified" in `currency-check.md`, `catalogue.json` and `whats-new-digest.md` (each ties to a What's New post, a General Reference table row or a documentation page).
- Region counts, codes and opt-in status as listed in `regions.md`.
- The Well-Architected restructure (16 Nov 2026) and pillar page existence.
- The current OWASP LLM Top 10 (2026) and Agentic Top 10 (2026) names.
- All URLs in the references returned HTTP 200 when checked (documentation pages that move are re-checked by `scripts/check_links.py`).

## 3. Could not be verified (marked Unknown or "not re-verified" in the skill)

1. **A right to redistribute the icon files.** The page and deck permit creating architecture diagrams; no text found grants redistribution of the files. See `icons.md`. Ask trademarks@amazon.com if it matters.
2. **UK (London) or any specific-Region availability** of S3 Vectors, Aurora DSQL, AgentCore, Bedrock features and models. What's New proves expansions, not the full Region list. Always read the service's own Region table.
3. **Older renames** (Kinesis Data Firehose to Data Firehose, Single Sign-On to IAM Identity Center, Elasticsearch Service to OpenSearch Service, SageMaker to SageMaker AI, CodeWhisperer to Q Developer) are long-standing; the current names are in the icon package and products page but the rename posts predate the feed window and were not re-read.
4. **What changed between icon releases.** AWS publishes no change log; the deck's "What's New" slide lists only the AWS FinOps Agent icon for this release. A diff of two packages would be needed.
5. **The next quarterly lifecycle announcement.** The 2026 pattern was 31 Mar, 30 Jun, 29 Sep; a December post had not appeared by 8 Dec 2026. Do not assume a date.
6. **The status of AWS Continuum sub-products, Bedrock Gateway, stateful guardrails and CloudWatch Omni beyond the posts cited.** They were read only as post titles and openings.
7. **Prices, quotas, SLAs and instance availability.** Not researched; the skill points to the sources.
8. **The count of 39 Geographic Regions** is AWS's number; its split (34 + 2 GovCloud + 2 China + 1 European Sovereign Cloud) is an inference.
9. **Whether AWS Copilot, AWS Cloud9 successors and other low-profile products** are affected by lifecycle changes beyond the tables read.
10. **Contents of AWS pages that need JavaScript** (the Product Lifecycle page itself, the "Capabilities by Region" tool): only the General Reference tables and the quarterly posts were read.

## 4. Method notes and traps found

- The products page and the icon file names **lag renames** by days to months; the newest dated What's New post wins (see `currency-check.md` section 2).
- A search of What's New by keyword returns relevance-ranked posts: a missing post is not proof of absence.
- The icon package contains icons for services that are shut down; the skill's catalogue and builder warn about this (`aws_lifecycle.py check`).
- The Azure skill's wording "latest edition" of the OWASP list would have given the 2025 edition here; the 2026 edition exists.
