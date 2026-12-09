# Icons: only the latest official AWS Architecture Icons

## Official source (checked 9 December 2026)

| Item | Value |
|---|---|
| Page | https://aws.amazon.com/architecture/icons/ |
| Newest release on the page | **31 July 2026** (`Icon-package_07312026`); the PowerPoint deck of the same release calls itself "Release 24-2026.07.31" |
| Release rhythm (stated on the page) | Quarterly: Q1 end of January, Q2 end of April, Q3 end of July. **No releases in Q4.** So from August to January the July release is the newest. The next one is expected at the end of January 2027 |
| Download | `https://d1.awsstatic.com/onedam/marketing-channels/website/public/shared/architecture-icon-release/Icon-package_07312026.5846e92413caa21490223536cc97f1269e44fa92.zip` (13.99 MB, last modified 6 Aug 2026) |
| SHA-256 of that file | `d2d166c453526471749d520e0db022c459abef759d2946cf2dd1d1c992dc6526` |
| Guidelines deck | `Microsoft-PPTx-toolkits_07312026...zip` (18.9 MB): light and dark background decks with the official guidelines (read on 9 December 2026; see `diagram-standards.md`) |
| What the deck says is new in this release | Cloud Financial Management: the AWS FinOps Agent icon (the deck's "What's New" slide) |

Always run `python3 scripts/fetch_icons.py check` again: it reads the page live and says whether a newer release exists.

## What is installed (`assets/icons/`)

`assets/icons/manifest.json` records release date, source URL, download date and SHA-256. The package was reduced to scalable SVG files only: PNG files and the 16, 32 and 48 px service sizes carry no extra information.

| Kind | Count | Size kept | Folder inside `assets/icons/aws/Icon-package_07312026/` |
|---|---|---|---|
| Service icons | 305 SVG (302 distinct services) | 64 px | `Architecture-Service-Icons_07312026/Arch_<Category>/64/` |
| Resource icons | 513 SVG | 48 px, Light and Dark where both exist | `Resource-Icons_07312026/Res_<Category>/` |
| Category icons | 26 SVG | 64 px | `Category-Icons_07312026/Arch-Category_64/` |
| Group icons | 15 SVG | 32 px | `Architecture-Group-Icons_07312026/` |

`assets/icons/index.json` is the machine-readable index (kind, category, key, name, file). `references/icon-map.md` is the readable map from service name to icon.

## Finding an icon

- `python3 scripts/fetch_icons.py find "S3 Vectors"` searches service and resource icons by name, using the catalogue's aliases (EKS, ALB, SQS, DSQL ...).
- In a diagram spec, `"icon": "<name>"` resolves in this order: exact icon key, `res:<resource>`, catalogue name, alias or **old name**, General icon (User, Users, Client, Internet ...). An unknown name stops the build with suggestions. `"icon": "none"` draws a plain labelled tile.
- Check what a name resolves to: `python3 scripts/build_diagram.py --icons "Amazon Bedrock"`.

## What to know before drawing

1. **An icon in the package does not mean the service is open.** The July 2026 package still holds icons for services that AWS has since moved to maintenance (closed to new customers), put into sunset, or shut down. Examples checked on 9 December 2026: AWS App Mesh (shut down 30 Sep 2026), Amazon Pinpoint (end of support 30 Oct 2026), AWS Proton (7 Oct 2026), Amazon FinSpace (7 Oct 2026), Amazon Lookout for Equipment (7 Oct 2026), AWS IoT Events (20 May 2026), Amazon Chime (20 Feb 2026), AWS Snowball Edge (12 Nov 2025). Check `scripts/aws_lifecycle.py status "<service>"` for every service you draw.
2. **Renamed services keep their old icon file names until the next release.** The file `Arch_AWS-DevOps-Agent_64.svg` is the icon for AWS Ops Agent (renamed 2 Dec 2026), `Arch_AWS-Security-Agent_64.svg` for AWS Continuum for penetration testing (renamed 1 Dec 2026), `Arch_Amazon-Quick_64.svg` for AWS Quick (renamed 9 Nov 2026), `Arch_AWS-FinOps-Agent_64.svg` for AWS Ops Agent for FinOps (preview). Label the box with the **current** name, not the file name.
3. **Some current products have no icon yet** (checked in the July 2026 release): Kiro, Amazon Ergo, AWS Greenlight, AWS Context, AWS Assurance, AWS Agent Registry, and sub-features such as Bedrock Guardrails or Bedrock Knowledge Bases. For a sub-feature use the parent service icon and name the feature in the label; for a product with no icon at all use a plain labelled tile (`"icon": "none"`); the page footer then says "No official icon available for ..." automatically.
4. **Some services share an icon.** Aurora DSQL uses the Amazon Aurora icon; AgentCore Runtime and Gateway use the Amazon Bedrock AgentCore icon; AWS Quick Sight uses the AWS Quick icon. S3 Vectors, S3 Tables and S3 Files have resource icons (`res:`) but no service icon.
5. **The deck's "What's New" is the only place AWS lists icon changes.** The icon page itself has no change log. To see what changed, compare two packages (`fetch_icons.py` keeps only the newest).

## Licence: what AWS allows (read 9 December 2026)

What AWS states, and where:

- Icon page: "We allow customers and partners to use these toolkits and assets to create architecture diagrams." and "You can also put icons in materials like whitepapers, presentations, data sheets, and posters." Also: "Check that you're using up-to-date icons, because some libraries may contain legacy icon sets."
- Icon deck (slide 5): "Customers and partners can use AWS icons to create architecture diagrams."
- Icon deck, guidelines slides: in diagrams use icons at their predefined size, colour and format; do not crop, flip, rotate or change icon shapes; do not create groups with non-approved AWS icons.
- AWS Trademark Guidelines & License Terms (last updated 5 November 2026, https://aws.amazon.com/trademark-guidelines/): AWS product names and logos are AWS Marks. §5 no implied sponsorship or endorsement; §9 do not alter logo images; §10 do not imitate AWS's trade dress "including ... product icons"; §15 AWS "does not provide licenses ... for use of AWS content in third party publications ... However, AWS does not object to limited fair use ... for educational or non-profit purposes"; §16 questions to trademarks@amazon.com.

What this skill concludes (a reading, not legal advice):

- **Drawing architecture diagrams with the icons is permitted** to customers and partners, unaltered, and without implying AWS endorses the work.
- **No text found grants a right to redistribute the icon files themselves** (for example in a public repository or as a downloadable pack). The permission on the page is for creating diagrams. Neither the icon page, the deck nor the zip contains a separate licence file.
- So: keep a repository that contains the icon files **private**, or publish the skill **without** `assets/icons/aws/` and let each user run `fetch_icons.py download --yes`. When in doubt, write to trademarks@amazon.com.
- A diagram should not suggest that AWS has approved it. Put your own name or brand at least as prominently as AWS's (Trademark Guidelines §5).

## Official drawing rules from the deck (summary; details in `diagram-standards.md`)

- Labels: 12 pt Arial. Service names fit on two lines at most; "AWS" or "Amazon" stays with the service name; never break a word. Short forms (Amazon EC2) only after the full name has appeared once.
- Arrows: the deck's preset is "Open Arrow", size 4; straight lines and right angles; 2 pt lines in training material.
- Numbered callouts: black circles with bold white numerals, linear order (left to right, top to bottom, or clockwise), one size per diagram, no letters.
- Groups: an icon plus a label, nested groups at least 0.05 inch apart. In AWS China Regions, AWS does not own the rights to the "AWS" letters logo; use the cloud-icon group (`AWS-Cloud-logo` is the logo variant, `AWS-Cloud` the cloud icon) there.
