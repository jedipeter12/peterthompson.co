# peterthompson.co coding agent instructions

This is the shared entry point for Codex, Claude Code, Cursor, and other coding
agents working in this repository. Follow the user's scoped request and use the
repository as the source of truth. Do not infer new site content or product
requirements from a task title.

## Understand the site before editing

- Read `README.md` and inspect the pages and assets relevant to the task.
- Inspect Git status before editing. Use a focused branch and a reviewable PR
  for material changes; do not merge without an explicit owner request.
- This is a static HTML/CSS site. The root `index.html` is the main landing page,
  `contact.html` is the contact page, and `jp/`, `jpc/`, and `pmt/` contain brand
  pages. Public images live in `assets/`.
- `wrangler.jsonc` configures Cloudflare to serve assets from the repository
  root. `.assetsignore` is an allowlist for what gets published. Read it before
  adding a public page or asset or changing deployment behavior.
- Keep changes focused and follow the existing page structure and styling unless
  the user asks for a redesign. Do not add a framework, build system, or runtime
  dependency for a change that works in the existing static site.

## Content and public-site boundaries

- Preserve each brand's name, voice, and visual identity. Treat existing copy,
  email addresses, social links, and external destinations as intentional.
  Verify proposed replacements; do not invent personal facts, affiliations,
  endorsements, products, prices, or contact information.
- Use semantic HTML and accessible labels, alt text, visible focus states, and
  layouts that work on narrow screens. Keep navigation and links usable without
  JavaScript when practical.
- Check internal paths from the page where they appear. For links opening a new
  tab, use `rel="noopener noreferrer"`. Avoid broken `mailto:` links and missing
  images.
- Do not commit credentials, local environment files, private material, or
  unpublished drafts. The `kit.html` exclusions in `.assetsignore` are
  intentional; change them only when the user requests publication.
- Publish or deploy only when the owner explicitly requests it. Before a
  deployment, review the files allowed by `.assetsignore` and the final diff.

## Validate and hand off

- For page changes, inspect the result at desktop and mobile widths when a
  browser is available. Check affected navigation, external destinations,
  contact links, image paths, and basic keyboard access.
- Run `python3 scripts/check_site.py` and `git diff --check`, then review the
  final diff. Use any additional focused checks relevant to the change; this
  repository has no package-based test suite.
- Review the GitHub Actions result before asking for a merge. A passing check
  does not authorize a merge or deployment.
- Update `README.md` when the site structure or development/deployment workflow
  changes. In the handoff, state what changed, what was checked, and any
  remaining limitation. Do not claim a visual or live-site check that was not
  performed.

## Updating the PMT Kit

- Edit `pmt/kit.html` directly. It is a static, intentionally unpublished page;
  keep `/pmt/kit.html` excluded in `.assetsignore` until the owner requests
  publication. Do not add a CMS, data file, build step, or JavaScript renderer
  for routine equipment changes.
- The `kit-grid` contains one `<article class="kit-item">` per verified item.
  Copy the pattern below into that section, replace only the fields supported
  by owner-provided or otherwise verified material, and omit unavailable
  elements entirely. A product name is enough to display an entry. Do not
  publish template text, guessed images, specifications, experiences, scores,
  or URLs. Preserve existing entries unless the owner asks to change them.
- Put the item's category and status in its own `kit-meta` row. Use the status
  labels `In Use`, `Testing`, `Replacing`, or `Retired` when one is known. Keep
  each product URL in that item's own anchor so it can later be changed to an
  affiliate URL without altering other items. Give each related social post
  its own descriptive link. Use `../assets/...` for a verified local image and
  meaningful alt text. External links opening new tabs require
  `rel="noopener noreferrer"`.
- Remove the `coming-soon` section when the first real entry is added. Add an
  affiliate disclosure immediately after the `page-intro` section using the
  `affiliate-disclosure` class only when the owner instructs you to display it;
  no disclosure text is currently approved. Verify the disclosure and links
  before any later publication request.
- After each update, check the Kit page's local paths with `SiteParser` in
  `scripts/check_site.py` (the main site check covers published pages), run
  `python3 scripts/check_site.py` and `git diff --check`, and inspect desktop
  and mobile widths when a browser is available.

Copy this card and delete any elements for unknown fields before saving:

```html
<article class="kit-item">
  <div class="kit-image">
    <img src="../assets/VERIFIED_IMAGE" alt="DESCRIPTIVE_ALT_TEXT">
  </div>
  <div class="kit-content">
    <div class="kit-meta">
      <span class="kit-category">VERIFIED_CATEGORY</span>
      <span class="kit-status">VERIFIED_STATUS</span>
    </div>
    <h2>VERIFIED_PRODUCT_NAME</h2>
    <p class="short-description">VERIFIED_BRIEF_DESCRIPTION</p>
    <details>
      <summary>Notes / Review</summary>
      <p class="kit-note"><strong>Why I use it:</strong> VERIFIED_REASON</p>
      <p class="kit-note"><strong>Current impressions:</strong> VERIFIED_IMPRESSIONS</p>
    </details>
    <p class="closet-score"><strong>Closet Score:</strong> VERIFIED_SCORE</p>
    <a class="buy-button" href="VERIFIED_PRODUCT_URL" target="_blank" rel="noopener noreferrer">Product page</a>
    <div class="social-links" aria-label="Related social posts">
      <a href="VERIFIED_SOCIAL_URL" target="_blank" rel="noopener noreferrer">DESCRIPTIVE_POST_LABEL</a>
    </div>
  </div>
</article>
```
