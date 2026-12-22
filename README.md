# kotodama.study

The Kotodama website: landing page, privacy policy, support and account-deletion pages. Served by GitHub Pages from
the `docs/` folder of `main`.

- Landing page: edit `src/home.html`.
- Legal pages: edit the Markdown in `09_Legal/` of the Kotodama project folder (next to this one), not the HTML.
- Printable pages (`/printables/`): run `node scripts/build-printables.mjs` in `00_App`; the list and texts are in
  `PRINTABLES` in `build.py`, which copies the PDFs and previews into `docs/printables/`.
- Then run `python3 build.py` and commit `docs/`.

The terms of use are held back until the app build with Block and Report (launch plan, Phase 3). To publish them, set
`PUBLISH_TERMS = True` in `build.py` and rebuild.
