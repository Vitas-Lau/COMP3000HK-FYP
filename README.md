# Designing a Privacy-Preserving Phishing Self-Check Website and Interactive Game for Hong Kong Young People

**Module:** COMP3000HK Computing Project (2026–2027) · **Sprint 0 scaffold**

| | |
|---|---|
| **Author** | Vitas Lau |
| **Student ID** | 10964897 |
| **Allocated Supervisor** | [Supervisor Name] — `[VERIFY]` |
| **Working title** | Designing a Privacy-Preserving Phishing Self-Check Website and Interactive Game for Hong Kong Young People |
| **Keywords** | phishing; URL detection; data breach; privacy-by-design; cybersecurity awareness; youth; Hong Kong |

## Project Vision

Young people in Hong Kong meet phishing through SMS, instant messaging, social media and school-loaned devices, yet most awareness material is static, English-first or written for employees. This project designs, builds and evaluates a mobile-first, bilingual (Traditional Chinese / English), privacy-preserving platform with three parts:

1. **Explainable URL risk checker** — combines public threat-intelligence APIs with lexical and domain features, returning a risk level and human-readable reasons rather than an opaque score.
2. **Email-only breach checker** — reports whether an address appears in known breaches. It never asks for a password, never stores the address and never requires an account.
3. **JSON-driven branching game** — realistic Hong Kong youth scenarios with immediate consequences and short debriefs, so learners practise rather than read.

The contribution is the combination: local relevance, explainability and privacy-by-design in one evaluated artefact, with each component tied to a research question.

## Research Questions

- **RQ1** — What is the scale and trend of phishing threats to young people in Hong Kong, including the impact of AI? (official statistics + peer-reviewed literature)
- **RQ2** — How accurate is a lightweight, multi-source URL checker compared with simple baselines on a public labelled dataset (precision, recall, F1, FPR, error analysis by phishing type)?
- **RQ3** — How far can the website and branching game be shown to be clear, accurate and usable through structured expert review, alignment with official Hong Kong guidance, and automated usability/accessibility checks?

## Privacy-by-Design Principles

These are architectural constraints, not aspirations. They apply from the first commit.

- **No password fields** anywhere on the platform, ever.
- **No school or student identity data** is collected.
- **Data minimisation:** submitted URLs and email addresses are processed in memory only. They are never written to a database, an application log, an analytics service or an error report.
- **No third-party tracking, ads or web fonts.** The frontend loads no resources from other domains.
- **No server-side fetch of a submitted URL.** The backend checks strings and queries threat-intelligence APIs; it never retrieves the target page (prevents SSRF).
- **Referrer suppressed** (`<meta name="referrer" content="no-referrer">`) and no cookies are used for the checker.
- **Honest uncertainty:** if a provider fails, the verdict is `unknown`, never `clean`.

The same rules are repeated in code comments at every layer so a future contributor cannot miss them.

## Layered Architecture

The backend is deliberately **not monolithic**. Layers depend inward: the HTTP boundary knows the application layer, which in turn knows only abstractions. Every feature — present and planned — follows the same shape, so adding one does not disturb the others.

| Layer | Location | Responsibility | Depends on |
|---|---|---|---|
| HTTP boundary | `backend/app/routers/` | Validate input, call a service, map results and status codes | services, schemas |
| Application | `backend/app/services/` | Orchestrate one use case per module: URL check, breach check, game validation | ports/abstractions |
| Domain | `backend/app/analyzers/`, `backend/app/providers/base.py` | Pure lexical rules; ports for external services | Python standard library |
| Adapters | `backend/app/providers/` | Translate one vendor's API into the domain model | vendor API |
| Contracts | `backend/app/schemas/` | Pydantic request/response models, one module per use case | pydantic |
| Presentation | `frontend/` | Stateless UI, i18n dictionary, scenario data and game state machine | browser only |

**How each module plugs into that design**

| Module | Router | Service | Domain / adapter | Schemas | Frontend |
|---|---|---|---|---|---|
| URL risk checker (Sprint 1–2) | `routers/url_check.py` | `services/url_check_service.py` (exists) | `analyzers/lexical.py`, `providers/google_safe_browsing.py` | `schemas/url_check.py` | form + reason list rendered from i18n keys |
| Breach checker (Sprint 4) | `routers/breach_check.py` | `services/breach_check_service.py` | `providers/breach_repository.py` — adapter over a k-anonymity range API; no credential field exists | `schemas/breach_check.py` | email-only field, result card |
| JSON branching game (Sprint 5) | not needed for narrative | `services/game_state_service.py` (validates scenario JSON only) | `frontend/js/game.js` + `frontend/data/scenarios/*.json` | `schemas/game.py` (scenario/state contracts) | `frontend/js/game.js`, debrief views |

Design consequences worth stating explicitly:

- The **breach checker is a second use case, not a second architecture**: its own router, service, schema module and provider port, reusing the same `unknown`-on-failure rule. Its privacy constraint is stronger than the URL checker's — the schema accepts an email address only, so a password field cannot exist without a schema change that would fail review.
- The **game is deliberately client-side.** A branching narrative needs no server state, so scenario JSON and the state machine ship with the frontend and the server only validates the scenario schema. This keeps the game playable offline, removes any temptation to log choices, and avoids storing player progress.
- **No module imports another module's internals.** The two checkers never share mutable state, and each provider is interchangeable behind its own port.

**SOLID in practice**

- **S**ingle responsibility — routers do HTTP, services orchestrate, analyzers score, providers translate.
- **O**pen/closed — a new analyzer or provider is added without editing `UrlCheckService`.
- **L**iskov — `NullThreatIntelProvider` and `SafeBrowsingProvider` are interchangeable behind `ThreatIntelProvider`.
- **I**nterface segregation — `UrlAnalyzer` and `ThreatIntelProvider` are small, separate ports.
- **D**ependency inversion — services receive abstractions through their constructors; no vendor import appears in a service.

## Repository Structure

```
COMP3000HK-FYP/
├─ backend/
│  ├─ __init__.py
│  └─ app/
│     ├─ main.py                     # app factory, router + static mount
│     ├─ config.py                   # app name, version, environment
│     ├─ routers/
│     │  └─ health.py                # GET /api/health
│     ├─ schemas/
│     │  ├─ health.py
│     │  └─ url_check.py             # request/response contracts, no URL echo
│     ├─ services/
│     │  └─ url_check_service.py     # orchestration + provisional risk bands
│     ├─ analyzers/
│     │  ├─ base.py                  # UrlAnalyzer port, Reason, AnalyzerResult
│     │  └─ lexical.py               # Sprint 0 stub (no scoring yet)
│     └─ providers/
│        ├─ base.py                  # ThreatIntelProvider port + null adapter
│        └─ google_safe_browsing.py  # Sprint 0 adapter stub
├─ frontend/
│  ├─ index.html
│  ├─ css/styles.css
│  └─ js/{main.js,i18n.js}
├─ evaluation/
│  └─ README.md                      # RQ2 protocol: datasets, baselines, metrics
├─ tests/
│  └─ test_health.py
├─ docs/
│  ├─ phase2_project_initiation.md
│  └─ genai_and_tools_log.md
├─ requirements.txt
├─ pytest.ini
└─ .gitignore
```

## Setup and Run (Windows PowerShell)

Clone the repository, then run every command from the repository root.

```powershell
git clone https://github.com/Vitas-Lau/COMP3000HK-FYP.git
cd COMP3000HK-FYP

# 1. Create and activate a virtual environment (Python 3.12)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# If `python` is not on PATH, create it with: py -3.12 -m venv .venv
# If activation is blocked by execution policy, allow it for this shell only:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 2. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run the development server:

```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Equivalent when the virtual environment is active:

```powershell
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

| URL | Purpose |
|---|---|
| <http://127.0.0.1:8000/> | Bilingual frontend |
| <http://127.0.0.1:8000/api/health> | Health JSON |
| <http://127.0.0.1:8000/api/docs> | OpenAPI documentation |

Run the tests:

```powershell
pytest
# or, without activating the environment:
.\.venv\Scripts\python.exe -m pytest
```

Expected: `3 passed`.

> **Note:** `python -m uvicorn` and `python -m pytest` are equivalent to the
> bare commands when the virtual environment is active, and safer when it is
> not. The app is imported as `backend.app.main:app`, so commands must be run
> from the repository root.

## Sprint 0 Status

| Component | Status |
|---|---|
| FastAPI app + `/api/health` | Implemented and tested |
| Static frontend mount, bilingual toggle, health ping | Implemented |
| Layered package structure + ports | Implemented (interfaces only) |
| Lexical analyzer | Stub: returns `unknown`, `complete=False` |
| Safe Browsing adapter | Stub: raises `NotImplementedError` (no network code) |
| URL check endpoint | Not exposed (Sprint 1–2) |
| Breach checker | Not started (Sprint 4) |
| Game engine and scenarios | Not started (Sprint 5) |
| Evaluation harness and dataset | Protocol only (Sprint 2–3) |

## Documentation

- [`docs/phase2_project_initiation.md`](docs/phase2_project_initiation.md) — ePortfolio Section 02: vision, literature review, risk matrix, backlog, sprint plan.
- [`docs/genai_and_tools_log.md`](docs/genai_and_tools_log.md) — tools and GenAI usage log for academic referencing.
- [`evaluation/README.md`](evaluation/README.md) — RQ2 evaluation protocol.

## Academic Integrity

AI assistance, libraries and tools are recorded in `docs/genai_and_tools_log.md` as they are used. No statistic, DOI or quotation is included without a verifiable source; items still to be checked manually are tagged `[VERIFY]` in the documents.

---

*Coursework repository for COMP3000HK. Not licensed for reuse.*
