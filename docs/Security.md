# Security — Life Expectancy Predictor
IntelliDec LLC | Last updated: 2026-12-22

This file records every protection and check for the project. It was first written on
2026-12-22 from the IntelliDec security template (checklist version 3). The checklist lives at
`B:\Development\Python\IntelliDec-Desk\docs\Security-Checklist.md`. Open items are in
[Enhancements-and-Bugs.md](Enhancements-and-Bugs.md), and the review itself is recorded in
[Beginning-End-Development-Guide.md](Beginning-End-Development-Guide.md).

---

## Threat model

**What the project is.** This is a portfolio data-science project. Its code runs only on the owner's PC: it trains
a Random Forest on public WHO data, writes results to files, and builds a **static** project
page. Another project (the schirko.com portfolio site, repository `Schirko`) publishes that
page at <https://schirko.com/scott/life-expectancy/>.

**What the project does not have.**
- No sign-in, accounts, forms or uploads.
- No database, payments or email.
- No server code of its own.
- No live model.

The page is HTML, images, fonts and downloadable files. Nothing on it takes input.

**What it holds.**
- Code and results, in a **public** GitHub repository (`schirko/Life-Expectancy-Predictor`).
- One licensed dataset kept off git: the EM-DAT download, whose terms forbid redistribution.
- No secrets. The only setting is `SITE_DIR` in a git-ignored `.env`, and it is a folder path, not a secret.

**Who might try what, and how.**

1. **Defacement or malware on the page.** Someone could tamper with what the page serves, for
   example through a compromised outside script, or someone with push access to the portfolio
   repository. Defence: the page loads **no** script, font or stylesheet from another site
   (since 2026-12-22, tested). The site is rebuilt from git on every deploy.
2. **A leaked secret.** The project has no secrets. A scan of the whole git history found none
   (2026-12-22). The before-push check below keeps it that way.
3. **Licence breach.** Publishing data the project may not redistribute. EM-DAT was taken out of
   git in milestone 26. Copies remain in older git history, and removing them is an owner
   decision (E6).
4. **Supply chain.** A bad version of a Python package could enter the project. Defence: exact
   versions are pinned in `requirements-lock.txt` and scanned with `pip-audit`.
5. **Personal details on a public page.** The owner's name appears only on the project page and
   deck, which are part of the employer portfolio (schirko.com/scott), where instructions v15
   allow it. No email address or photo is published.

## Controls

| Control | What it does | Where it's set | How it was tested |
|---|---|---|---|
| No outside scripts or fonts | The page and notebook pages load nothing from another site except plain links to GitHub and schirko.com. The fonts (Inter, Space Grotesk) are served from the page's own `fonts/` folder. The scripts the notebook export added are removed: require.js and MathJax from a CDN, MathJax's inline settings, and a Mermaid loader. | `site_build/site_template.html` (`@font-face`); `site_build/build_site.py` (`strip_notebook_scripts`, the font copy in `make_charts`) | `tests/test_site_build.py::test_builds_all_pages_with_back_bar_and_noindex` asserts no outside `<script>`/`<link>`, no Google Fonts, no `<script>` in notebook pages, and the fonts present. A headless browser loaded the built page and a notebook page and made **0** outside requests, and the fonts loaded (2026-12-22). |
| Writes only its own folder | The build refuses to write the portfolio root. It never touches `scott/index.html`, `styles.css` or `backbar.css`. | `site_build/build_site.py` | `test_refuses_to_write_the_portfolio_root` (2026-12-22, passed) |
| Every page noindex | Search engines are asked not to index any page. | `site_template.html`; notebook/doc pages get the meta tag in `build_site.py` | `test_builds_all_pages_with_back_bar_and_noindex` (2026-12-22) |
| Licensed data kept off git | EM-DAT files and the table derived from them are ignored by git. | `.gitignore` | `tests/test_disaster_recovery.py` checks they are ignored (2026-12-22) |
| Pinned dependencies | Exact versions for a rebuild. | `requirements-lock.txt` | `pip-audit -r requirements-lock.txt` (2026-12-22): one advisory; 2027-01-01: two, both with no fixed version and in functions the project never calls, see S21 |
| History scan | Looks for key-shaped strings in every commit ever made. | gitleaks on every commit since 2026-12-28 (pre-commit hook); full-history scans by hand | The two `git log -G` searches from the checklist, run on all 40 commits on 2026-12-22: **no matches.** `gitleaks git --redact` over all 47 commits on the owner's PC, 2026-12-28: **no leaks found.** It could not read one file, a 162-byte Word lock file (`~$fe Expectancy App.docx`) committed and then removed on 2026-09-20. Lock files hold only the name of whoever opened the document, which is already public as every commit's author, so nothing secret is in it. `~$*` is now git-ignored so it can't happen again. |

## Secrets

The project has **no secrets**.

| Secret | What it's for | Where it lives | Last rotated |
|---|---|---|---|
| (none) | `.env` holds only `SITE_DIR`, a folder path, which is not secret. It is git-ignored all the same. | Local `.env` | — |

**Accounts.** The project has no accounts of its own. It uses:
- **GitHub**, shared by every project (recorded in the shared server document).
- **An EM-DAT data-download login**, used only to download data. It controls nothing that is published.

## Privacy and legal

- **Personal data collected:** none. The project's pages have no forms, no cookies, no analytics
  and no sign-in. The server's access logs belong to the schirko.com site (see its Security.md).
- **What the pages add for visitors:** nothing from outside services. Since 2026-12-22 the fonts
  are self-hosted, so visitors' addresses no longer go to Google Fonts. Links to GitHub go there
  only when a visitor clicks them. This is the processor list item S40 asks the hosting project to
  hold.
- **Privacy policy, terms, cookie notice:** these belong to the hosting site (schirko.com).
- **Data licences:**
  - WHO data (via Kaggle, public).
  - UCDP v26.1 (CC BY 4.0, credited on the page and in FINDINGS).
  - EM-DAT (used locally; not redistributed).
- **Font licences:** SIL Open Font License; the licence texts are in `site_build/fonts/`. Logged in
  [credits.csv](credits.csv).
- **Accessibility target:** WCAG 2.1 AA. Charts carry alt text.
- **Personal details:** the owner's name is not in the documents. It appears on the page footer
  and the deck, which instructions v15 allow on the employer portfolio (schirko.com/scott;
  E5 closed 2026-12-23). No personal email address or photo appears anywhere.

## Incident plan

| What happens | What to do |
|---|---|
| The page is wrong, defaced or serving something unexpected | Rebuild from git: run `python -m site_build.build_site` from this project, commit the `scott/life-expectancy/` folder in the Schirko repository and push. Coolify redeploys from git. If the server itself is compromised, follow the schirko.com project's and the shared server document's emergency plans (host, DNS, Coolify). |
| A secret is suspected leaked | Not applicable today (no secrets). If one is ever added: rotate it at the service first, then remove it from the files. |
| A licence complaint (for example EM-DAT) | Remove the file from the published repository at once. Purge it from history if asked (E6). Reply to the data owner. |
| Contacts | The data owners: EM-DAT (CRED, UCLouvain) and UCDP (Uppsala University). Hosting and registrar contacts are in the shared server document. |
| Rebuilding everything | [Disaster-Recovery.md](Disaster-Recovery.md) |

## Checklist before each push

- [ ] The pre-commit hooks are installed (`python -m pre_commit install`): gitleaks scans every commit and
  the tests run on every push (coding baseline, 2026-12-28). The checks below are still worth a glance.
- [ ] No `.env` or secret file staged:
  `git diff --cached --name-only | Select-String -Pattern "\.env$|secret|key|credentials"` prints nothing.
  (`.env.example` is the one allowed file. It holds no values that matter.)
- [ ] Tests pass: `python -m pytest`
- [ ] Ignored folders not staged: `venv/`, `notes/`, `site/`, `.idea/`, the EM-DAT files.
- [ ] Every page still noindex, and no outside scripts (the site-build test checks both).

---

<!-- SECURITY CHECKLIST SECTION: copy from this line -->

## Security checklist (checklist version 3)

From the IntelliDec security checklist, `B:\Development\Python\IntelliDec-Desk\docs\Security-Checklist.md`,
which says how to check each item.
- **Status:** Done, Partly, Not yet, Doesn't apply (with a short reason) or Shared.
- **Evidence:** where it's set and how it was checked, with the date, or "see Controls: <row>". It never
  holds a secret, a password, the admin path or the detail of an open weakness.
- **Task:** the Enhancements-and-Bugs item for every Partly or Not yet.

Reviewed 2026-12-22.

**Hosted by schirko.com (the Schirko project):** the domain, server, TLS, headers, firewall
and uptime monitoring are set there and recorded in its Security.md. This project builds the
pages; it records what those pages contain (scripts, fonts, links, data) and its own code,
data and repository.

Adds for schirko.com's S40: none. The pages load no outside services (Google Fonts removed
2026-12-22); the only outside addresses are plain links to github.com.

**PC-only code:** the training, analysis and build scripts run only on the owner's PC. They have no
sign-in, users, payments, email or uploads.

**AI tag:** the project trains its own model (a scikit-learn Random Forest), so S50, S51 and
S53 apply. The model never reads outside text, takes actions or answers users; it only
produces saved results that the page shows. Claude was used only as a development tool.

### A. Transport and encryption

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S1 | HTTPS everywhere | Site, Server | Shared (project: schirko.com) | See the Hosted by line. The project's own pages use only relative links and `https://` links (checked in the built pages, 2026-12-22), so they add no mixed content. | |
| S2 | TLS hardened | Site, Server | Shared (project: schirko.com) | See the Hosted by line | |
| S3 | Certificates and HSTS | Site, Server | Shared (project: schirko.com) | See the Hosted by line | |

### B. Accounts, sign-in and access

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S4 | MFA on every account that controls the project | All | Shared (server) | The only account that controls the project is GitHub, shared by every project. It is recorded in `Shared-Infrastructure-Recovery.md` (section 3). The project has no accounts of its own. The EM-DAT download login controls nothing published. 2026-12-22 | |
| S5 | Passwords for the project's own users | Accounts | Doesn't apply | No user accounts: the page is static | |
| S6 | Sessions and cookies | Accounts | Doesn't apply | No sign-in; the pages set no cookies | |
| S7 | Authorization on every request | Accounts | Doesn't apply | No accounts or per-user records | |
| S8 | Sign-in and recovery flows | Accounts | Doesn't apply | No sign-in | |
| S9 | Admin pages | Site, Accounts | Doesn't apply | No admin pages; the page is static files | |

### C. Input handling and application defenses

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S10 | No injection | All with code that takes input | Doesn't apply | Nothing takes outside input. The scripts read only the project's own committed files and config, on the owner's PC. There is no database, and nothing calls the shell from input. | |
| S11 | No cross-site scripting | Site | Partly | The page has no inputs and shows no visitor-supplied text. All text comes from the project's own files, built on the PC. The main page and notebook pages carry **no scripts at all** (2026-12-22; see Controls: No outside scripts or fonts). One page still has an inline script that a strict policy would block. Moving it out is this project's job. | E2 |
| S12 | CSRF protection | Accounts | Doesn't apply | No forms, no sign-in | |
| S13 | Safe file uploads | Uploads | Doesn't apply | No uploads | |
| S14 | Outbound requests are fenced (SSRF) | All that fetch URLs | Doesn't apply | No code fetches URLs. Outside data was downloaded by hand once; it is listed in Disaster-Recovery.md section 3. Checked by searching the code for `requests`, `urllib` and `http` (2026-12-22). | |
| S15 | No open redirects | Site | Doesn't apply | Static pages; no redirect or `next` parameters | |
| S16 | CORS is narrow | Site, Server | Shared (project: schirko.com) | See the Hosted by line; the pages make no cross-origin requests | |
| S17 | Errors fail safe | All with code | Done | The build stops at the first error before anything is pushed. It refuses to write outside its own folder (Controls: Writes only its own folder). Nothing is published until the owner commits after the tests pass. The page has no server-side errors to show. 2026-12-22 | |
| S18 | Webhooks are verified | Payments | Doesn't apply | No payments or webhooks | |
| S19 | Card data never touches our server | Payments | Doesn't apply | No payments | |

### D. Configuration, software and supply chain

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S20 | Kept up to date and minimal | All | Done | Exact versions pinned in `requirements-lock.txt` on 2026-11-28. The tests ran against them on 2026-12-19 and again on 2026-12-22 (45 passed, 1 skipped in a clean clone). Unused packages were removed in milestone 17 (Streamlit, Plotly, SHAP). Monthly updates are on the Training Guide's Upkeep list. | |
| S21 | Dependency scanning | All | Done | `pip-audit -r requirements-lock.txt`, 2026-12-22. It reported one advisory, in an image library function that the project never calls. No fixed version has been released yet. Re-checked monthly until one is (E4, Low). Re-run 2027-01-01, now also over `requirements-dev.txt` (coding baseline, standard 15): the same image-library advisory (it also reaches the dev tools through the deck export), plus one new advisory in a text-cleaning library that only the notebook-to-HTML exporter installs. The exporter never calls the affected function (checked in its installed source), and it only reads the project's own notebooks on the owner's PC. No fixed version yet; same monthly re-check (E4). No CUDA/PyTorch builds. | |
| S22 | Secure configuration, no defaults | All, Server | Shared (project: schirko.com) | Server side: see the Hosted by line. Project side: there is no debug mode, no default accounts and no services. Folder listings are the host's setting. | |
| S23 | Security headers | Site | Shared (project: schirko.com) | The host sets the headers, the CSP included. This project's part is S11 (pages that work under a strict CSP). | |
| S24 | Outside scripts kept few and pinned | Site | Done | Fixed during this review (2026-12-22). The pages now load **no** outside script, font or stylesheet. Before the fix they loaded Google Fonts on the main page, plus require.js and MathJax from a CDN on each notebook page, without integrity checks. See Controls: No outside scripts or fonts. The only outside addresses left are plain links to github.com and schirko.com. Confirmed live 2026-12-24: the live page makes 0 requests outside schirko.com, the fonts load from its own folder, and the notebook pages carry 0 scripts. | |

### E. Network, infrastructure and perimeter

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S25 | Web Application Firewall | Site, Server | Shared (project: schirko.com) | See the Hosted by line | |
| S26 | Rate limiting, bots and DDoS | Site, Server | Shared (project: schirko.com) | See the Hosted by line (OVHcloud anti-DDoS: Shared (server)) | |
| S27 | Server hardened | Server (usually Shared) | Shared (server) | `Shared-Infrastructure-Recovery.md` section 5 | |
| S28 | Containers | Server | Shared (project: schirko.com) | See the Hosted by line; this project ships no container | |
| S29 | Database protected | Server | Doesn't apply | No database | |
| S30 | DNS and domain | Site | Shared (project: schirko.com) | See the Hosted by line | |
| S31 | Email authentication | Email, Site | Shared (project: schirko.com) | This project sends no email; the domain's records belong to schirko.com | |

### F. Monitoring, detection and recovery

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S32 | Malware and file integrity | Site, Server | Shared (project: schirko.com) | The site is rebuilt from git on every deploy. This project's files reach it only through git commits. | |
| S33 | Security logging and alerts | Accounts, Server | Shared (project: schirko.com) | No accounts; the server's logs are the host's | |
| S34 | Backups tested | All with data | Done | All the data is public or can be downloaded again; the project's restore test is a rebuild in two parts. **(1)** Fresh clone: the full test suite in Claude's workspace, 45 passed and 1 skipped (the local-only EM-DAT table), on 2026-12-19 and again on 2026-12-22. **(2)** The owner's PC: the full suite, 46 passed, 2026-12-19; the data checksums are verified by `tests/test_disaster_recovery.py`. Steps are in Disaster-Recovery.md (Restore tests). The owner also keeps local backups. | |
| S35 | Secrets managed | All | Done | No secrets exist (see Secrets). `.env` is git-ignored and holds only a folder path. gitleaks full-history scan, 47 commits, 2026-12-28: no leaks found (one Word lock file unreadable; see Controls: History scan). Earlier, history scan of all 40 commits with both checklist patterns, 2026-12-22: no matches. The code calls no service with a key. | |
| S36 | Security testing | Site, Accounts | Done | This project's own pages were reviewed on 2026-12-22. Every script and outside reference in the built pages was listed: the outside ones were removed, and one inline script remains (E2). A headless browser run showed 0 outside requests. The code was checked against the OWASP items that apply (no input, no URLs fetched, no secrets). Header, TLS and scanner checks of the live site belong to schirko.com. | |
| S37 | Incident plan | Site, Accounts | Done | See the Incident plan section above, and Disaster-Recovery.md "Emergency plan" (2026-12-22) | |
| S48 | Uptime and health monitoring | Site, Server | Shared (project: schirko.com) | See the Hosted by line | |

### G. Privacy and personal data

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S38 | Personal data inventory and minimization | Accounts, Site | Done | None collected. The pages have no forms, cookies or analytics, and the fonts are self-hosted since 2026-12-22. See Privacy and legal. | |
| S39 | Deletion and export | Accounts | Doesn't apply | No user data | |
| S40 | Policies match reality | Site | Shared (project: schirko.com) | The host holds the policies and the processor list. What these pages add: no outside services (see Privacy and legal), 2026-12-22. | |

### H. AI, Claude and local models

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S41 | Outside text is data, never instructions | AI | Doesn't apply | The model is a Random Forest on numbers; it reads no text and has no tools | |
| S42 | Model output is checked before use | AI | Doesn't apply | No model answers users or feeds a page live; published numbers come from saved results checked by `tests/test_results_and_docs.py` | |
| S43 | MCP servers and connectors are scoped | AI | Doesn't apply | The project runs no MCP server | |
| S44 | What goes into and comes out of AI services is controlled | AI | Doesn't apply | The project calls no AI service | |
| S49 | A person approves high-impact actions | AI | Doesn't apply | No agent; the model takes no actions | |
| S50 | AI supply chain | AI | Done | See S21. The model is trained here from scratch with scikit-learn, pinned in `requirements-lock.txt` and scanned (S21). No pretrained models, adapters, plugins or Ollama models are used. 2026-12-22 | |
| S51 | Training and retrieval data can be trusted (poisoning) | AI | Done | Every source is recorded with its origin, licence and SHA-256 checksum in Disaster-Recovery.md section 3: WHO (Kaggle), UCDP v26.1 and EM-DAT. `tests/test_disaster_recovery.py` fails if the committed data changes. Only the project changes the data. Cleaning rules are in `config/who_life_expectancy.yaml`. 2026-12-22 | |
| S52 | Hidden context is assumed public | AI | Doesn't apply | No prompts or tool descriptions | |
| S53 | Local servers aren't exposed | AI, Local | Shared (PC) | The project starts no server of its own: no Streamlit since milestone 17, and no Flask or Ollama. Notebooks run in PyCharm's own Jupyter server, a PC tool recorded once for the PC. | |

### I. Code, repository and the PC

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S45 | Before each push | All | Done | See the Checklist before each push above, with the secret-pattern line (added 2026-12-22) | |
| S46 | Repository settings | All | Done | The repository is public on purpose (a portfolio piece, linked from the page), so GitHub's secret scanning covers it. A local history scan is also recorded (S35, 2026-12-22). There are no deploy keys; the portfolio deploys from its own repository. Dependabot alerts are on: GitHub's reply to the push of `c4d1687` (2027-01-01) reported "2 vulnerabilities (2 moderate)" on the default branch, a message it sends only when alerts are on. The count matches the two advisories pip-audit found that day (S21, E4). | |
| S47 | The PC | All (Shared) | Shared (PC) | Recorded once in IntelliDec Desk's Security.md | |

<!-- SECURITY CHECKLIST SECTION: to this line -->
