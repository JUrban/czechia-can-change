# What Czechia can change
### A practical comparison with the Netherlands and Singapore

[Česky • Doporučení pro vládu](https://josefurban.eu/czechia-can-change/#s00c01) · [English • National review](https://josefurban.eu/czechia-can-change/#s00e01) · [Obsah / Guide](https://josefurban.eu/czechia-can-change/#guide)

A working handbook for Czech public decision makers. The national policy review is available in Czech and English. The evidence annex is primarily in English with Czech decision briefs. Read the [live handbook](https://josefurban.eu/czechia-can-change/), [search it](https://josefurban.eu/czechia-can-change/find.html), or download the [PDF](https://josefurban.eu/czechia-can-change/handbook.pdf) and [evidence](https://josefurban.eu/czechia-can-change/data.zip). The main branch may be ahead of the published draft.

- Start with the [work programme](research/programme.md) and [research log](research/log.md).
- Research inputs are in `evidence/`. The text is in `manuscript/`. Keep working notes separate from publishable findings.
- Keep the research history on main. A new draft must preserve contrary evidence, acknowledge missing tests and document changed recommendations.

OpenAI Codex (AI) prepared the research, calculations and text. This publication is hosted at josefurban.eu from JUrban/czechia-can-change. The research section includes a case about Josef Urban. An external reader commented on a previous draft. Independent expert review is outstanding.

## Working edition 0.12.0

The 346-page edition opens with a 34-page bilingual review. The evidence annex retains 234 short chapters and decision notes including 24 Czech briefings. There are 628 reviewed references plus World Bank series.

Start with [pension age](manuscript/00c05.md), [follow-up after positive screening](manuscript/00c06.md), [deposits for bottles and cans](manuscript/00c07.md), [research and AI](manuscript/00c10.md) or the [dated bulletin](manuscript/00c11.md). The [editorial record](research/review/README.md) explains the selection and unresolved questions. The [five review tables](evidence/README.md#national-policy-review) cover the government programme and cost and rate comparisons.

The [municipal waste review](research/materials/README.md) follows Czech collection and costs, sorting in 170 matched Dutch municipalities and the composition of Singapore’s recovery totals. See the [2025 calculation](manuscript/18zzx.md), [Ostrava worksheet](evidence/kontrola-odpadu.csv), [2027 study invitation](manuscript/18zzz.md) and [brief on two packaging bills](manuscript/18zzza.md). The [Czech worksheet](https://josefurban.eu/czechia-can-change/waste.html) estimates a study contribution for one or more municipalities and checks the separate collection ratio.

The [water and sewer review](research/utilities/README.md) follows 10,392 service-year comparisons, checks renewal estimates against reported costs and distinguishes statutory testing from incident response. Start with the [Czech filing guide](manuscript/18zx.md), [draft council motion](manuscript/18zy.md) and [household bill calculator](https://josefurban.eu/czechia-can-change/water.html). Two worksheets flag [price calculations](evidence/kontrola-cen.csv) and [unusual provisions](evidence/kontrola-obnovy.csv) for verification. A flag by itself establishes no breach.

The [flood and recovery review](research/water/README.md) compares Czech flood response and municipal recovery with Dutch warning audits and Singaporean field operations. The [Czech lookup](https://josefurban.eu/czechia-can-change/flood.html) covers 626 declaration records and 596 funding requests. Search for Zátor, then choose Obec Zátor to separate the five municipal requests from a regional road project. Read the [commission exercise](manuscript/18x.md), [cash calendar](manuscript/18y.md) and [council checklist](manuscript/18z.md).

The [research and AI review](research/science/README.md) follows two scientists’ departures, reconstructs the OP JAK selection for 76 applications, traces four ERC CZ competitions and compares research finance, hiring, access to computing and uptake in firms. Try the [Czech funding calculator](https://josefurban.eu/czechia-can-change/selection.html) to see how a tie affects the last funded projects. Read the briefings for [MŠMT](manuscript/16x.md) and [university leaders](manuscript/16y.md).

The [budget analysis](research/finance/README.md) traces ten approved numerical amendments through the 2027 budget and explains the limits of the fiscal comparisons. The [housing notes](research/places/README.md) explain a comparison of housing stress by tenure, the construction data and a follow-up of families in Brno. The [transport notes](research/networks/README.md) examine fare compensation, inconsistent rail counts, contract dates and hospital access. The [road safety review](research/roads/README.md) reconciles two Dutch death counts, 14 Czech regions and 88 sections of a regional inspection contract. The [digital review](research/digital/README.md) traces a change of address, household access, 84 catalogue actions and 58 broadband grants across seven months. The [electricity and industrial transition notes](research/power/README.md) examine household costs, plant capacity, 479 energy efficiency projects and regional retraining.

The portfolio chapter tests combined costs across these proposals. The web edition includes offline search, project lookup, an adjustable road comparison and calculators for rent, travel and electricity. See [coverage and outstanding work](research/coverage.md), the [evidence guide](evidence/README.md) and the [reviewed source register](evidence/sources.csv). It is too early to treat this as comprehensive or legally cleared.

### Build and verify

To recover a downloaded Git bundle, use `git clone czechia-handbook.bundle czechia-handbook` and change into that folder. The source ZIP is an alternative without Git history.

The offline build uses Python 3, Pandoc, Chromium with Open Sans and Liberation Serif, and the Python packages in requirements.txt. A system Chromium executable called `chromium` is used when available. Otherwise install Playwright's Chromium. No web credentials are needed.

```sh
python3 -m pip install -r requirements.txt
python3 tools/build.py
python3 tools/validate.py
```

Open `site/index.html` in a browser. Use `site/waste.html` to check municipal sorting and study support. Use `site/water.html` to test consumption, the highest month and household size offline. Search the handbook at `site/find.html`. Use `site/cash-model.html` for the rental illustration and `site/clinic.html` for the bilingual Kladno timetable test. The road comparison opens at `site/index.html#s09y1`. Its date controls work offline, and the print edition defaults to 2023–25. The [regional worksheet](evidence/kontrola-useku.csv) is ready to copy for local verification. Use `site/grants.html` to look up broadband projects by region, name or project number. Copy the [Czech grant worksheet](evidence/kontrola-pripojeni.csv) to record results. Use `site/power.html#byt` to compare Czech D01d and D02d distribution charges and `site/power.html#podnik` for monthly VN and VVN capacity examples. The [efficiency review sheet](evidence/kontrola-uspor.csv) covers 479 project numbers. Use `site/selection.html` to reproduce the OP JAK score tests and `site/flood.html` to explore the September 2024 flood and recovery records. The [flood worksheet](evidence/kontrola-spa.csv) has 24 records awaiting local verification.

The printable edition is `output/pdf/handbook.pdf`. The archive `output/github-pages.zip` contains the contents of the static document root. Extract it to the publishing folder of your choice, preserving the relative paths and .nojekyll. GitHub Pages serves the root of the gh-pages branch. The owner controls site settings. For a publication review, render with `pdftoppm -scale-to 950 -png output/pdf/handbook.pdf page` and inspect the pages.

### Revise

Each manuscript file starts with a section and short label separated by a vertical bar, then the main heading. Cite a source by its bracketed key. Include a matching source in research/sources.txt and the register. Use a new file, rather than crowding the page, if the build detects a footer collision. The data tables are generated in tools/build.py. To prepare only the HTML text for an editorial check, use `python3 tools/build.py --html-only`.

Run `python3 tools/validate.py --raw` separately. It skips PDF and site checks and tests the full local acquisition cache against the supplied digests, independently aggregates all 2010–24 screening cohorts in memory, checks PISA against the source PDF, confirms fiscal observations against the raw Eurostat indices, checks key amendment and staffing documents, and tests housing observations against the original statistical series, municipal workbook and Brno follow-up. It checks contract metadata, the rail comparison, printed timetable, stop times and performance measures. It also checks the road deaths, traffic exposure, section data, investment sensitivity, staff costs and transitional statute references. It independently reads the monthly broadband workbooks, checks survey cells, accessibility tables, public service versions and Czech tariffs. It checks electricity observations and charges against the original data and published orders, and the project extracts against seven monthly grant workbooks. The research checks cover the OP JAK and ERC CZ files and linked European project records. Recovery checks use a separate PDF reader for event times and regional tables and verify both sheets of the applications workbook. The waste checks reconstruct Dutch mass flows, Czech account lines and European coordinates. Populate this cache with `python3 tools/collect.py evidence/reviewed-inputs.txt` if needed. It tests the two OP JAK stages, ERC CZ decisions, contract figures, European research and AI statistics and CORDIS project labels. This is a vintage check. The rolling PID feed will change. The filtered records needed to rerun the analysis are in Git. Any changed source must be inspected before updating hashes. Use `tools/catalogue.py` only when intentionally freezing a new reviewed vintage. Keep raw downloads outside Git and rendered files off main. Only publish data you have the right to redistribute and retain all source attribution.

For a tagged local edition, rebuild in a clean checkout, run the validation, commit any source revisions and tag the release as v followed by the version in tools/build.py. Run `python3 tools/package.py` from the main branch. This checks the bundle using a temporary clone, verifies the rebuilt reader and writes a new output directory with checksums. No hosting provider is contacted.

### Update the published edition

After tagging and packaging a checked release on main, push main and its tags. Fetch origin and check that local gh-pages is at origin/gh-pages. In a fresh clone create its local tracking branch with `git branch --track gh-pages origin/gh-pages`. Run `python3 tools/pages.py vX.Y.Z` with that exact tag. Inspect `git diff --stat origin/gh-pages gh-pages`, then use `git push origin gh-pages`. The script stages the checked archive on a separate local branch and verifies every file. It leaves the working tree unchanged. Review any upstream edits or missing paths before proceeding. Never force a push.

The public address uses the owner's existing domain. Verify the served HTML, search, data ZIP and PDF against the release once GitHub has deployed it. A research commit to main alone leaves the public edition unchanged.
