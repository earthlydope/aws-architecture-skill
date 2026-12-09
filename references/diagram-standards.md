# Diagram standards: easy to read, hard to misread

Reviewers read architecture pages fast, often printed, often next to the answer text. A good page lets them say what it shows in one sentence after thirty seconds. These rules combine AWS's own guidelines (the Architecture Icons deck, release 24-2026.07.31, read 9 December 2026) with readability rules for bids and design reviews. Rules marked **AWS** come from the deck.

## 1. One page, one question

- The title states the answer, not the topic: "A multi-AZ web application keeps serving when one Availability Zone fails", not "Architecture".
- A one-line subtitle gives scope: Region, environment, what is in and out.
- If a page answers two questions, split it.

## 2. Build order (AWS)

1. Start with the structure: the groups (AWS Cloud, Region, VPC, subnets, Availability Zones, accounts).
2. Add service and resource icons.
3. Connect the steps with arrows.
4. Add numbered callouts and the key.

`scripts/build_diagram.py` follows this order. Group types: `aws-cloud` (AWS-logo group, the deck's default), `aws-cloud-china` (cloud-icon group for Regions where the AWS logo cannot be used), `region`, `az`, `vpc`, `public-subnet`, `private-subnet`, `security-group`, `asg`, `account`, `corporate-dc`, `generic`, `server-contents`, `ec2-contents`, `category:<AWS category>`.

## 3. Layout

- Flow left to right: users and sources, edge, ingest, process, store, serve. Cross-cutting services (identity, keys, logging, security) sit in their own labelled group.
- Group by **trust boundary** first (AWS account, VPC, subnet, Region, customer data centre, third party), then by function. Same group style on every page. **AWS:** nested groups keep at least 0.05 inch (about 5 px at 96 dpi) clear on all sides; do not resize group icons.
- Align to a grid; equal spacing; **AWS:** straight lines and right angles wherever possible, a diagonal only when a right angle is not possible. Avoid crossing arrows: re-order the icons before adding bends.
- At most about 25 to 30 icons per page. Above that, readers stop reading. Move detail to a lower-level page and refer to it.
- Portrait documents (**AWS**): build on a 6.5 x 8.75 inch page, white background, then paste as a picture.

## 4. Icons and labels

- Official AWS icons only, latest release (see `icons.md`). **AWS:** in diagrams use icons at their predefined size, colour and format; do not crop, flip, rotate or reshape them. Scaling is for presentations only (hold Shift).
- One size for all service icons on a page. `build_diagram.py` uses 56 px; do not mix sizes.
- Every icon has a label: the current product name on line one, its role in this design on line two ("Amazon S3 Vectors" / "embeddings index").
- **AWS:** label text 12 pt Arial. Service names fit on two lines at most. "AWS" or "Amazon" is never dropped from the first mention; the short form (Amazon EC2) is allowed afterwards. Never break a word across lines.
- Use the **current** name even when the icon file carries the old one (see `icons.md` point 2).
- Customer systems and third parties use General icons or plain neutral tiles; AWS services use their icons. A product with no official icon is a plain labelled tile with a dashed border, and the footer says so.
- The same component has the same name, icon and position logic on every page.

## 5. Lines

- At most three line styles, explained in the key: solid (request or data flow), dashed (asynchronous or event), dotted (control, identity, telemetry or replication). Arrowheads show the direction of the call or the data.
- **AWS:** use the preset open arrow (size 4) and keep line weight and colour uniform. `build_diagram.py` draws open arrowheads at 2 pt.
- Number the main steps with callouts and explain them in a "Data flow" key, one sentence per number. **AWS:** callouts are black with bold white numerals; one size per diagram; order them linearly (left to right, top to bottom or clockwise); numbers only, never letters.
- Label an arrow when the protocol or purpose is not obvious (HTTPS 443, SQL, TLS, replication).

## 6. Text

- Plain words, short phrases; spell out acronyms once per page.
- Readable when printed: body text at least 12 pt on A4 and A3 pages. Never shrink text to fit: cut words or split the page. (Training and certification material, **AWS**: all type 16 pt black, all lines 2 pt, white background.)
- Use the reader's terms.

## 7. Colour and accessibility

- Colour is never the only signal: pair it with line style, a label or an icon.
- AWS category colours are fixed and accessibility-tested (**AWS**: do not alter icon colours). Keep group fills pale so icons and text stand out.
- Test the page in greyscale.

## 8. Every page has

- Title, subtitle, key, numbered data-flow notes where there are flows.
- Footer: document name, page reference, version, **as-of date**, "Icons: AWS Architecture Icons, release <date>".
- A marker for anything in preview or gated preview, and for anything planned for a later phase (dashed outline and the word "Later phase").
- Your own name or brand on the document. Do not imply AWS endorses the diagram (Trademark Guidelines §5, see `icons.md`).

## 9. Words and pictures must match

Every component on a page must be named in the accompanying text, and every service the text relies on must appear on at least one page. `consistency_check.py` checks this. Reviewers score what is written; a diagram showing something the text does not explain earns nothing and can raise doubt.

## 10. Files

- Keep the `.drawio` source (icons are embedded, so it is self-contained), and export PNG for documents and PDF for packs from it; never edit an export.
- Name files with a level and topic: `L3 Networking.drawio`.
- After any change: re-export, re-run `drawio_lint.py` and `consistency_check.py`, update the footer version and date.
- `build_diagram.py` draws arrows as explicit poly-lines. If you move an icon in draw.io, move its arrows too; or change the spec and rebuild.
