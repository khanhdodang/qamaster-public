# QA Masterclass public website

Enable GitHub Pages in Settings > Pages, deploy from main / (root). Keep the existing public policy URLs stable for Google Play and App Store Connect. After a merge, verify the deployed privacy, terms, deletion and support pages return HTTP 200 and show the updated version. A repository merge or local build alone does not confirm deployment.

## Structure

- `html/`: public website pages and stylesheet.
- `md/`: equivalent Markdown documents.
- Root HTML pages remain available at the established store listing URLs.
- `md/privacy.md`, `md/terms.md`, `md/data-deletion.md`, `md/support.md` and `md/faq.md` are canonical for the legal/help pages. Regenerate both HTML copies after editing; don't edit the generated copies independently.

## Local policy checks

Python 3 is sufficient; there are no third-party dependencies.

```sh
python3 scripts/render_legal_pages.py
python3 scripts/render_legal_pages.py --check
python3 -m unittest discover -s tests -v
```

For a local browser-only check, run `python3 -m http.server 8000` from the repository root and visit `http://localhost:8000/privacy.html`, `terms.html`, and the corresponding `html/` pages. The regression checks cover mirror parity, HTML structure, relative links, privacy content, both stores' billing provisions and deletion/restore guidance. They do not establish legal compliance or external URL availability.

## Release review

The 22 December 2026 policy update reflects the current [QA Masterclass app](https://github.com/khanhdodang/store.qamaster/tree/305ab64a97b7f33d13a1ea5d7b0cd5bdc4998bc2), including the native StoreKit adapter, secure entitlement storage, local opt-in usage history and learning backup exclusions. The terms link to the Apple Standard EULA; they are supplemental service terms, not a replacement license. The prior connected-services policy remains in Git history; deletion/support instructions also cover records from older services where applicable.

Before release, the owner must confirm the policy against actual signed app/SDK network behavior, support-record retention practices and applicable law; complete the appropriate App Store Connect privacy disclosures and required compliance review. Verify public HTTPS links on iPhone and Android. Do not treat policy updates as native StoreKit verification, App Review approval or a final privacy-label determination.
