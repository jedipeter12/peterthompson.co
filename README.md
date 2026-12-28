# peterthompson.co

Static umbrella website for Peter Thompson's personal brands. The root
`index.html` is the landing page, `contact.html` is the contact page, and
`jp/`, `jpc/`, and `pmt/` contain brand pages. Shared images are in `assets/`.
The repository also anticipates MyShop and Outlanders brand pages.

Cloudflare serves assets from the repository root as configured in
`wrangler.jsonc`. `.assetsignore` allows only public pages and asset folders;
the kit pages remain excluded. Review that file before adding a public path.

`pmt/kit.html` is maintained as an unpublished static Kit page. The update
pattern and verification steps for equipment entries are in `AGENTS.md`.

## Local checks

Python 3.11 or later is sufficient; this repository has no package install step.

```sh
python3 scripts/check_site.py
git diff --check
```

The site check validates published page and image paths, image alt attributes,
new-tab link safety, trailing whitespace, high-confidence credential patterns,
and the reviewed Cloudflare publication rules. It does not verify that external
websites are live or replace a desktop and mobile visual review. Pull requests
and pushes to `main` run the check in GitHub Actions. Deployment is a separate
action.

For the unpublished PMT Kit page, run `SiteParser` as described in `AGENTS.md`
after each update.

Agents should read `AGENTS.md` before editing. The PR template records the
visitor-facing result, checks, and publication impact.
