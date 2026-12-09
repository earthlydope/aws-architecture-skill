---
name: aws-architecture
description: Design, draw, review and gap-check AWS solution architectures to current AWS best practice. Starts with today's date and a dated check of every AWS service used (GA, preview, closed to new customers, sunset, shut down, renamed, available in the target Regions) and uses only the latest official AWS Architecture Icons (release 31 Jul 2026 installed). Builds draw.io, PNG and PDF diagrams from a spec; covers solution, data, networking, identity, security, AI security (Amazon Bedrock, AgentCore, agents), governance and resilience views; checks designs against the Well-Architected Framework. Use whenever someone asks for an AWS architecture or diagram, VPC or landing zone design, generative AI or agent design on AWS, a Well-Architected style review or gap analysis, a bid or proposal architecture on AWS, which AWS icon to use, or whether an AWS service is GA, in preview, renamed or retired, even if they do not say "skill".
---

# AWS Architecture

Build architectures that a reviewer can trust on three counts: **complete** (nothing a reviewer expects is missing), **correct** (every service, feature and claim is true *today*, in the Region you need), and **deep enough** (sized, configured and justified, not just named). Then draw them so a busy reviewer understands each page in under a minute.

AWS changes weekly. Services are renamed (AWS DevOps Agent became AWS Ops Agent on 2 Dec 2026; Amazon Quick became AWS Quick on 9 Nov 2026), closed to new customers (AWS App Runner, Amazon Kendra, Amazon Q Business), or shut down (AWS App Mesh on 30 Sep 2026, Amazon Pinpoint on 30 Oct 2026). **The official icon package still contains icons for services that are closed or gone**, and the products page lags renames. That is why this skill starts with the date and a dated evidence trail, and never relies on memory for service status.

What this skill carries (research of 9 Dec 2026, see `references/research-log.md`): AWS Architecture Icons release 31 Jul 2026 (305 service, 513 resource, 26 category, 15 group icons, SVG); a 319-entry service catalogue with aliases, old names and lifecycle stage; AWS's own lifecycle tables (maintenance, sunset, shutdown); a What's New digest; Region notes; the 16 Nov 2026 Well-Architected structure.

## Workflow

Follow these steps in order. Steps 1 and 2 make the rest trustworthy; do not skip them even for a "quick diagram". Scripts are Python 3 with no extra packages; run from the skill folder.

### Step 1. Establish today

Run `python3 scripts/asof.py`. Use the date it prints as the **as-of date** on every register, review and diagram footer. Never take the date from memory or from a document: training knowledge has a cut-off.

### Step 2. Check the currency of every service (the service register)

Every service, feature and Region in the design gets a row in a service register with a status, a source URL and the date checked.

1. Refresh AWS's lifecycle tables: `python3 scripts/aws_lifecycle.py refresh`.
2. Seed the register from your drafts: `python3 scripts/service_register.py init --out <work>/service-register.csv --from <diagram.drawio> <answer.docx|.md> ... --regions "eu-west-2"`. It detects services (using `scripts/catalogue.json`, which knows current names, aliases and old names) and pre-fills any service AWS lists as maintenance, sunset or shutdown.
3. Look up each row: `python3 scripts/aws_lookup.py "<service or feature>"` (add `--since 2026-01-01`, `--region "Europe (London)"`, or `--url <docs page>`). It reads the What's New feed and the lifecycle tables and prints sentences about GA, preview, renames and Region launches. Then open the documentation page and the **Region table**: posts alone do not prove Region availability. See `references/currency-check.md`.
4. Record status (GA / Preview / Gated preview / Maintenance / Sunset / Shutdown / Unknown) for the exact **feature** ("Amazon Aurora DSQL multi-Region cluster", not "Aurora"), Region availability, end-of-support dates, renames, source URL and date checked.
5. Run `python3 scripts/service_register.py check <register.csv> --contract-end <date>` to flag unknowns, stale checks (older than 30 days), preview features on the critical path, maintenance-stage services in a new design, and anything ending before the contract does.

Rules that come from this, and why:
- **Only claim "generally available" for a feature with a dated GA source.** One preview feature makes a blanket claim false.
- **A service in maintenance is closed to new customers**: a new design cannot depend on it. A **shut down** service must not appear at all.
- **Preview or gated preview on a production critical path needs a recorded decision** and a fallback: no SLA, and gated preview needs AWS approval.
- **Use current names** (AWS Ops Agent, AWS Quick, Amazon Bedrock Agents Classic ...). Old names signal stale work. `references/currency-check.md` lists renames and lifecycle changes to re-check; verify them, do not trust the list blindly.
- **Do not generalise Region availability** ("available in Europe" is not "in London").
- When you cannot confirm a status, write "Unknown – to verify" and say so.

`references/service-catalogue.md` maps AWS services by domain as a completeness prompt, not evidence of status.

### Step 3. Use only the latest official icons

Run `python3 scripts/fetch_icons.py check`. It reads https://aws.amazon.com/architecture/icons/ and compares the newest release with what is installed (`assets/icons/manifest.json`). AWS releases quarterly (end of Jan, Apr, Jul; none in Q4).

- Downloading is a file download: **ask the person first**, giving the file name, source and size `check` prints, then `python3 scripts/fetch_icons.py download --yes`.
- Installed now: **release 31 Jul 2026** (`Icon-package_07312026`). Re-run `check` before each piece of work.
- Find an icon: `python3 scripts/fetch_icons.py find "S3 Vectors"`. The full service-to-icon table is `references/icon-map.md`.
- Do not use draw.io's built-in AWS shapes (`mxgraph.aws4.*`, `img/lib/aws*`) or icons copied from old decks: they lag the package. `drawio_lint.py` flags them.
- Label with the **current** product name even when the icon file carries the old name; products with no icon yet (Kiro, Amazon Ergo, AWS Greenlight, AWS Context, AWS Assurance, AWS Agent Registry) get a plain labelled tile. See `references/icons.md`.
- Put the icon release on each page footer (the builder does it).
- **Licence:** the icons may be used to create architecture diagrams; no text found grants redistribution of the icon files. Keep any repository that contains `assets/icons/aws/` private. Do not alter, crop, flip, rotate or recolour icons; do not imply AWS endorsement. Details in `references/icons.md`.

### Step 4. Design the views

Use the view set in `references/views-catalogue.md`: context, business-technology, solution, integration and event flow, data lifecycle, deployment, networking, identity, security, AI security, governance and account structure, resilience, operations, cost. Each answers one question. A bid usually needs L2 plus networking, security, AI security (when AI is used) and resilience at minimum; state which views were left out and why. `references/patterns.md` gives starting patterns (multi-AZ web, serverless API, event-driven, lakehouse, agentic RAG, hybrid connectivity, landing zone, DR, containers). `references/ai-security.md` covers generative AI and agents (OWASP LLM Top 10 2026 and Agentic Top 10 2026 names, Bedrock Guardrails, AgentCore Policy, agent identity in preview).

### Step 5. Draw for readability

Read `references/diagram-standards.md` first (it merges AWS's official guidelines with readability rules). Build pages from a JSON spec:

1. Write a spec (start from `assets/samples/sample-1-web-multi-az.json` for a VPC page or `sample-2-genai-agent.json` for an agent page; `python3 scripts/build_diagram.py --example` prints a minimal one).
2. `python3 scripts/build_diagram.py spec.json --out <work>/name --export png,pdf` writes the editable `.drawio` (icons embedded), PNG and PDF with the draw.io desktop command line, then runs the linter. Layout warnings (an arrow through an icon, an icon outside its group) print as `LAYOUT:`.
3. **Look at the PNG.** Fix overlaps by changing coordinates, `via` points, `label_w` or `badge_t`, and rebuild. Edges are explicit poly-lines: the picture is exactly the spec.
4. An unknown icon name stops the build with suggestions; use `"icon": "none"` only when AWS has no icon (the footer then says so).

Rules in short: one question per page and a title that states the answer; left to right; trust boundaries as groups; at most about 25 to 30 icons; 12 pt text; numbered callouts with a "Data flow" key; the same component looks the same on every page; footer with title, version, as-of date and icon release; preview items marked. Start blank pages from `assets/page-frame-template.drawio`.

### Step 6. Review for gaps

1. `python3 scripts/drawio_lint.py <file.drawio> --min-font 12`: icon count, unlabelled arrows, tiny text, missing title, key or footer, draw.io built-in AWS shapes, non-embedded icons.
2. `python3 scripts/consistency_check.py --diagrams <*.drawio> --text <answers.docx|.md> --register service-register.csv`: services named in the words but not drawn, drawn but not explained, old names, services in maintenance or shutdown, "generally available" claims against the register.
3. `python3 scripts/aws_lifecycle.py check <files>`: any drawn or written service that is closed, sunset or shut down.
4. Work through `references/review-checklists.md`: completeness (Well-Architected pillars, Cloud Foundations, landing zone, the views), correctness (currency, Regions, limits, network, identity and resilience logic, numbers), depth (instance family, Availability Zone spread, CIDR ranges, how every call authenticates, RTO and RPO).
5. Write a gap register (`assets/gap-register-template.csv`): ID, view, gap, category, severity, evidence, fix, owner, status. High means a reviewer could mark the work down or the design could fail.

### Step 7. Hand over

Deliver in one folder: the `.drawio` sources and their spec files, PNG and PDF exports, the service register (CSV and a Markdown table from `service_register.py md`), the gap register, and a short change note (what changed, as-of date, icon release, what is still unverified). Say plainly what you could not verify. Ask before sending, submitting, uploading or publishing anything.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/asof.py` | Today's date and time for the as-of stamp |
| `scripts/aws_lifecycle.py` | `refresh`, `status`, `list`, `check`: AWS maintenance, sunset and shutdown tables |
| `scripts/aws_lookup.py` | Search AWS What's New and docs pages; status wording, Region mentions, lifecycle |
| `scripts/service_register.py` | `init`, `check`, `md`: the dated service register |
| `scripts/fetch_icons.py` | `check`, `download`, `reindex`, `find`, `list`: the official icon package |
| `scripts/build_diagram.py` | JSON spec to `.drawio`, PNG, PDF, SVG with embedded official icons |
| `scripts/drawio_lint.py` | Readability and icon checks on `.drawio` files |
| `scripts/consistency_check.py` | Words versus diagrams versus register |
| `scripts/build_catalogue.py`, `catalogue.json` | Service names, aliases, old names, icon keys, lifecycle (edit the table, rebuild) |
| `scripts/build_icon_map.py` | Regenerates `references/icon-map.md` |
| `scripts/check_links.py` | Checks every URL in the skill's Markdown files |
| `scripts/package_skill.py` | Builds `aws-architecture.skill` (full) and `aws-architecture-lite.skill` (no icons) |
| `assets/page-frame-template.drawio`, `page-frame-spec.json` | Blank page with title, groups, key and footer |
| `assets/samples/` | Two worked examples: spec, `.drawio`, PNG, PDF |
| `assets/service-register-template.csv`, `gap-register-template.csv` | Register formats with one example row each |

The `.drawio` export needs the draw.io desktop app on the machine (`drawio` on the PATH). Without it the `.drawio` is still written; open it in draw.io and export there.

## Reference files (read when needed)

| File | Read it when |
|---|---|
| `references/currency-check.md` | Checking service status, renames, lifecycle, Regions; wording status |
| `references/lifecycle.json` | The raw maintenance, sunset and shutdown tables (fetched 9 Dec 2026) |
| `references/whats-new-digest.md` | Dated launches, previews and renames, Oct 2025 to Dec 2026, with links |
| `references/regions.md` | Region list, opt-in, partitions, rollout caveats |
| `references/service-catalogue.md` | Making sure no relevant service was forgotten |
| `references/views-catalogue.md` | Deciding which views to draw and what each must contain |
| `references/patterns.md` | Starting from a common pattern |
| `references/diagram-standards.md` | Drawing or restyling any page |
| `references/review-checklists.md` | Reviewing completeness, correctness and depth |
| `references/ai-security.md` | Any design with generative AI, agents or machine learning |
| `references/icons.md`, `icon-map.md` | Choosing, downloading, citing icons; licence |
| `references/research-log.md` | What was checked, what could not be verified |
| `references/products-snapshot-2026-12-09.json` | The 244 product listings on aws.amazon.com/products |
