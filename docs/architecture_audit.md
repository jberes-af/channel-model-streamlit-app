# Architecture audit: model reuse and Python path headers

## Colors

For light, subtle card backgrounds:

- **Pastel blue:** `#EAF2FB` For matching thin borders, use `#C9D9EE` for blue 

- **Pastel pink:** `#FCEEF1`For matching thin borders, use  `#EBCBD2` for pink.

`#EAF6EE` is a subtle pastel green, and `#C8E6D0` gives it a matching light border.

Here are some subtle pastel backgrounds that work well for highlighting UI cards or sections:

| Color | Background | Matching light border |
|---|---|---|
| Lavender | `#F2EEFA` | `#D9CEED` |
| Peach | `#FFF1E8` | `#F0D3BF` |
| Butter yellow | `#FFF8DB` | `#EBDD9F` |
| Mint | `#EAF6F0` | `#C9E4D5` |
| Sky blue | `#EAF2FB` | `#C9D9EE` |
| Rose | `#FCEEF1` | `#EBCBD2` |
| Pale teal | `#E8F4F3` | `#C5DFDC` |
| Cool gray | `#F2F4F7` | `#D8DEE6` |

For a calm business dashboard, I’d use **blue** for primary results, **green** for favorable outcomes, **amber** for attention or assumptions, and **gray** for supporting information. Use the same dark text color across these light backgrounds for readability.


`st.metric` has a built-in `border` option, but no `key` parameter to target an individual metric directly. Wrap the metrics in a keyed `st.container`, then use its generated CSS class to scope the style. The selector targets Streamlit’s metric element, so it depends on its current `data-testid` attribute. 

```python

import streamlit as st
st.html(
    """
    <style>
    .st-key-pca_model-green-metrics [data-testid="stMetric"] {
        background-color: #EAF6EE;
        border: 1px solid #C8E6D0;
        border-radius: 0.5rem;
        padding: 0.75rem 1rem;
    }
    </style>
    """
)

with st.container(key="pca_model-green-metrics"):
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Patients", "219.2")

    with col2:
        st.metric("CCC monthly receipts", "$4,589")
```

`#EAF6EE` is a subtle pastel green, and `#C8E6D0` gives it a matching light border. This applies the style to every `st.metric` inside that container.

## Verdict

**Mostly compliant after targeted wiring corrections.** The active CCC and
Partnership application paths now run through plain request/response DTOs and
can be called without a Streamlit runtime. Streamlit owns navigation, page
input, and session state. Automated checks cover the active wiring and header
rule. A real-browser check was unavailable in this environment; Streamlit
`AppTest` is the UI evidence, not a substitute for browser verification.

The audit found a functional startup defect before correction: `main()` called
`build_streamlit_app()`, while that composition module referenced undefined
builders/types. The partnership presenter also called an undefined view-model
builder. The composition path was not proved by the earlier router-only test.
These defects are corrected below; financial formulas were not changed.

## Active dependency and state flow

```mermaid
flowchart TD
    Main[main.main] --> Compose[build_streamlit_app]
    Compose --> App[StreamlitApp]
    App --> Router[run_router]
    Router --> CCC[CCCBusinessModelPage.render]
    Router --> PM[PartnershipModelPage.render]
    CCC --> CCCC[ChannelBaselineController]
    PM --> PMC[PartnershipModelController]
    CCCC --> CCCUse[CalculateChannelBaseCcmRpmUseCase]
    PMC --> PMUse[CalculatePartnershipModelUseCase]
    CCCUse --> CCCCalc[Pure baseline calculation]
    PMUse --> PMCalc[Pure partnership calculation service]
    CCCCalc --> CCCPresenter[ChannelBaselinePresenter]
    PMCalc --> PMPresenter[PartnershipModelPresenter]
    CCCPresenter --> CCCSink[CCC SessionViewModelHolder]
    PMPresenter --> PMSink[Partnership SessionViewModelHolder]
    CCCSink --> CCCState[Streamlit session state]
    PMSink --> PMState[Streamlit session state]
    CCCState --> CCC
    PMState --> PM
```

### Runtime calls

`main()` calls `build_streamlit_app().run()` in
[`src/main/main.py:14`](../src/main/main.py#L14). The composition root creates one
holder, presenter, controller, and page per model in
[`src/main/compose_streamlit_app.py:10`](../src/main/compose_streamlit_app.py#L10).
Each controller's presenter receives the exact holder that its page reads.
The Streamlit app configures the page and calls the router at
[`src/gui/streamlit/app.py:20`](../src/gui/streamlit/app.py#L20);
[`src/gui/streamlit/routing/router.py:13`](../src/gui/streamlit/routing/router.py#L13)
registers the two bound `render` methods and runs the selected page.

Each page converts its inputs to an application request DTO and invokes its
injected controller. Controllers execute use cases and pass response DTOs to
presenters. Presenters write plain view models through the interface-adapter
`ViewModelSink` port. The state holder stores values under page-specific keys
in the current Streamlit user's session. Pages read the current holder value
on each render; there is no process-global result cache and navigation does
not clear either result.

### Source imports versus runtime calls

The outer Streamlit composition imports the pages, Streamlit app, session
holder, controllers, and presenters. The application-only builder
[`src/main/compose_partnership_application.py:5`](../src/main/compose_partnership_application.py#L5)
imports and builds only the partnership use case. The partnership use case
delegates to the pure Decimal calculation service; the baseline use case
contains its deterministic calculation function. Application and domain
modules do not import Streamlit, GUI modules, session-state keys, or holders.
This was also checked by a fresh-process import hook that rejects both
`streamlit` and `src.gui` imports while invoking both use cases.

`src/main/main-00.py`, `src/application/legacy/`, and the older analytics
screens/adapters are repository-owned legacy/reference files, not imported by
the active channel-model entry point. They are included in the path-header
coverage because they are first-party files in this repository. No separate
`scripts/` directory or vendored Python source is included. `.venv`, `.git`,
build/cache directories, `site-packages`, and `node_modules` are excluded.

## Findings and corrections

| Severity | Finding | Correction / status |
| --- | --- | --- |
| High, corrected | Active `main()` called an incomplete illustrative composition with undefined names, so the actual startup path could fail before navigation ([composition](../src/main/compose_streamlit_app.py#L10), [entry point](../src/main/main.py#L14)). | Rebuilt the real composition root; `main()` is now a guarded, small entry point. Streamlit `AppTest` runs the composed app without exceptions. |
| High, corrected | `PartnershipModelPresenter` used an undefined view-model builder, while the concrete holder was duplicated in two GUI packages ([presenter](../src/interface_adapters/presenters/partnership_model_presenter.py#L12)). | Presenter now constructs its plain VM and writes through `ViewModelSink`; one Streamlit holder implements that port, and both page and presenter share it. |
| Medium, corrected | Baseline presenter returned a VM for the page to store, so it did not share the required presenter-to-holder path ([presenter](../src/interface_adapters/presenters/channel_baseline_presenter.py#L16)). | Baseline presenter now writes to the injected holder; the page reads that holder's current value. |
| Medium, corrected | Many repository-owned Python files had missing, stale, or malformed path comments. | Exact repository-relative first-line comments are applied and checked by [pytest](../tests/test_python_path_headers.py#L20). |
| Low, recommendation | Existing legacy analytics code remains alongside the two-model app. | Left in place to preserve unrelated work; it is not part of active startup. |
| Low, presentation choice | Screen renderers format some numeric values directly while presenters provide plain numeric view models. | Left unchanged to keep formatting frontend-specific; if identical display strings must be shared across clients, move that formatting into presenter view models. |

The page modules build typed requests from Streamlit input. Calculations remain
in application services, not pages. Baseline configuration is read at the UI
boundary and copied into each submitted request. Partnership prices are also
copied into the request; the calculation service has no hidden configuration
read. No global `AppConfig` mutation or constructor-time calculation occurs.

## Future HTML/TypeScript and HTTP boundary

A future HTTP adapter can call
`build_partnership_use_case().execute(request)` (or the baseline use case)
without importing `src.gui.streamlit` or `StreamlitApp`. It can pass the plain
request DTO and receive a plain response DTO. For JSON, the transport adapter
must choose an explicit `Decimal` representation (decimal strings preserve
precision; JSON numbers may not), and later serialize any dates or enums if
those are added. No HTTP session, persistent patient storage, API server, or
transport concern has been added to the economic DTOs.

## Path-header rule

The first physical line of each first-party `.py` file is exactly
`# repository/relative/path.py`, using forward slashes. This includes tests,
the legacy/reference modules listed above, and any scripts present in the
repository. The rule is recorded durably in the root `AGENTS.md` as a
user-requested convention for all future new/modified Python modules; tools
and refactors must preserve it.

The automated pytest check is
[`tests/test_python_path_headers.py`](../tests/test_python_path_headers.py).
It excludes virtual environments, vendored dependencies, VCS, generated
cache/build directories, and package metadata, while still scanning
git-ignored first-party scripts if present. It has an explicit shebang
exception mechanism; no shebang or encoding-cookie exceptions were found in
the current 173 Python files. Existing module contents and line-ending styles
were preserved; incorrect old path comments were replaced, not other comments
or license text. Module docstrings remain after the path comment and before
any `__future__` imports.

## Verification and remaining risks

- `pytest -q`: 62 tests passed, including application import isolation,
  in-memory presenter sinks, real composition holder identity, current holder
  reads, simulated session separation/reinitialization, Streamlit interaction,
  router registration, existing economics, and path headers.
- `python -m compileall -q src tests`: passed.
- Installed Streamlit: 1.68.0. The current `st.Page`/`st.navigation` route
  setup is exercised by the Streamlit test harness.
- No lint or type-check command is configured in `pyproject.toml`.
- Real-browser verification was not available. A prior local browser attempt
  encountered an unavailable browser access host and local connection timeout;
  no claim is made that the browser displayed navigation in this audit.

No audit establishes clinical billing compliance. Model rule and rate
assumptions remain scenario inputs documented in the application.
