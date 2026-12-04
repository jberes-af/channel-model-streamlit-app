### Channel Partner Economic Model

A Python 3.12+ Streamlit app for deterministic channel economics scenarios.

## CCC Business Model

Run the app from the repository root:

```powershell
.\.venv\Scripts\python.exe -m streamlit run src/main/main.py
```

The CCC Business Model page models the CY 2026 CCM/RPM management-services
scenario before RTM. Its 70% CCM / 30% RPM assumptions are **observed revenue
share targets**, never patient allocations. CCM-only and RPM-only percentages
are editable; Both is calculated as the remainder. Minute weights, active-month
weights, RPM interactive-communication probability, prices,
collection rate, and direct staff costs are editable provisional inputs.

The baseline excludes complex/practitioner-only CCM, RPM device/setup revenue,
RTM, Alerta, hardware, tenant, ownership, and partnership pricing. Missing
operating, billing, platform, acquisition, overhead, taxes, denial, and
practitioner allocation items are not modeled. See the page's source and
exclusions panel for full context and links to the CY 2026 CMS fee schedule
rule and MedPAC payment table.

## Partnership Model

The Partnership Model page adds an expected-value RTM cohort scenario with
CY 2026 editable national reference prices, practitioner share of RTM collections, the CCC
active-patient-month fee, AF operating and activation costs, retention-aware
cohorts, payback, funding need, and practitioner-share sensitivity. Unknown
CCC costs remain unestimated unless entered. RTM code references and
assumptions are documented on the page; no billing or accounting cash-routing
model is implied.
