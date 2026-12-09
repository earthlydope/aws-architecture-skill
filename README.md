# AWS Architecture skill

A Claude skill for designing, drawing, reviewing and gap-checking AWS architectures to current AWS practice. It is the AWS counterpart of the Azure Architecture skill and follows the same layout and workflow.

| | |
|---|---|
| **AWS Architecture Icons release installed** | **31 July 2026** (`Icon-package_07312026`; deck "Release 24-2026.07.31"). Source: https://aws.amazon.com/architecture/icons/ . SHA-256 `d2d166c453526471749d520e0db022c459abef759d2946cf2dd1d1c992dc6526` |
| **Research date** | **9 December 2026** (see `references/research-log.md`) |
| Next icon release | AWS publishes quarterly (end of January, April, July; none in Q4), so expect the end of January 2027. Run `python3 scripts/fetch_icons.py check` |
| Well-Architected version used | Framework updated 16 November 2026 (six pillars, Cloud Foundations, Cloud Workloads) |
| Status | Built and tested end to end on 9 December 2026: icon download and index, catalogue, lifecycle refresh, lookups, register, consistency and lint checks, two sample diagrams exported to draw.io, PNG and PDF |
| Package | `python3 scripts/package_skill.py` builds `aws-architecture.skill` (full, with icons, for your own use) and `aws-architecture-lite.skill` (no icon files; run the download once). The packages are build artefacts and are not stored in the git repository |

## What it does

1. **Starts with today's date.** Every register, review and diagram footer carries an as-of date.
2. **Builds a dated service register.** Each service, feature and Region gets a status (GA, Preview, Gated preview, Maintenance, Sunset, Shutdown, Unknown), a source link and the date checked. It refuses a blanket "all services are generally available" claim.
3. **Reads AWS's own lifecycle tables** (maintenance = closed to new customers, sunset, shutdown). The July 2026 icon package still contains icons for services AWS has since closed or shut down (for example AWS App Mesh, Amazon Pinpoint, AWS Proton); the skill warns about them.
4. **Uses only the latest official AWS icons**, with the icon release, source and checksum recorded, and a name-to-icon lookup that knows aliases and old names (AWS DevOps Agent, Amazon Quick and so on).
5. **Builds diagrams from a JSON spec**: editable `.drawio` (icons embedded), PNG and PDF, in the official AWS style (groups, open arrows, numbered callouts, data-flow key, footer with as-of date and icon release).
6. **Covers 14 views**, from context to networking, identity, security, AI security (Amazon Bedrock, AgentCore, agents), governance, resilience and cost, with patterns for common architectures.
7. **Checks gaps** for completeness, correctness, technical depth and readability, against the restructured Well-Architected Framework.

## Install

Clone or copy this folder to `~/.claude/skills/aws-architecture/` (the folder name must match the skill name), or unzip `aws-architecture.skill` there. The GitHub repository is private; clone it with `gh repo clone earthlydope/aws-architecture-skill ~/.claude/skills/aws-architecture`. The lite package needs one download first:

```bash
python3 scripts/fetch_icons.py check
python3 scripts/fetch_icons.py download --yes
```

Requirements: Python 3 (no extra packages) and, for PNG and PDF export, the draw.io desktop app with the `drawio` command line (`brew install --cask drawio`). Without it the `.drawio` file is still written.

## Quick start

```bash
python3 scripts/asof.py                                              # today's date
python3 scripts/aws_lifecycle.py refresh                             # AWS lifecycle tables
python3 scripts/aws_lookup.py "S3 Vectors" --since 2026-01-01        # status wording, dates, links
python3 scripts/build_diagram.py assets/samples/sample-2-genai-agent.json --out out/agent --export png,pdf
```

## Folder layout

| Path | Contents |
|---|---|
| `SKILL.md` | The workflow Claude follows (7 steps) |
| `references/` | Currency check, lifecycle tables, What's New digest, Regions, service catalogue, views, patterns, diagram standards, review checklists, AI security, icons and licence, icon map, research log |
| `scripts/` | Python tools (table in `SKILL.md`) and `catalogue.json` |
| `assets/icons/` | The official icon package (SVG only) with `manifest.json` and `index.json` |
| `assets/samples/` | Two worked examples: spec, `.drawio`, PNG, PDF |
| `assets/page-frame-template.drawio`, `page-frame-spec.json` | Blank page frame |
| `assets/*-register-template.csv` | Service register and gap register formats |
| `aws-architecture.skill`, `aws-architecture-lite.skill` | Installable packages (zip), built by `scripts/package_skill.py`; not in git |

## Refreshing

| When | Do |
|---|---|
| Before every piece of work | `scripts/asof.py`, `scripts/aws_lifecycle.py refresh`, `scripts/fetch_icons.py check` |
| New icon release | Ask first, then `fetch_icons.py download --yes`, then `python3 scripts/build_catalogue.py` and `python3 scripts/build_icon_map.py`; update the release in this README and `references/icons.md` |
| New renames or services | Edit the table in `scripts/build_catalogue.py`, rebuild, add the dated source to `references/research-log.md` |
| Links | `python3 scripts/check_links.py` |

## Icons and licence: read before sharing

The icons are AWS Marks. What AWS says (icon page and deck, 9 December 2026): "Customers and partners can use AWS icons to create architecture diagrams", also in whitepapers, presentations, data sheets and posters; use them unaltered; do not imply AWS endorsement. **No text found grants the right to redistribute the icon files themselves**, and the zip ships no licence file. Therefore:

- Keep any repository or package that contains `assets/icons/aws/` **private**, or publish the skill without that folder (the lite package) and let each user download the icons from AWS.
- The sample `.drawio`, PNG and PDF files embed the 15 to 27 icons they use: that is diagram use, not the library. Remove them too if a recipient must receive no icon artwork at all.
- Do not alter, crop, flip, rotate or recolour icons; do not put AWS's branding more prominently than your own.
- For redistribution questions write to trademarks@amazon.com. Details and quotations: `references/icons.md`.

## What could not be verified

Listed in full in `references/research-log.md`, section 3. Main items: a licence to redistribute the icon files; Region availability of new services in specific Regions (for example S3 Vectors in London); older renames that predate the feed window; differences between icon releases; prices, quotas and SLAs. The skill marks these Unknown rather than guessing.

## Boundaries

The skill is generic. It contains no client names or proposal details. Sample diagrams are fictional.
