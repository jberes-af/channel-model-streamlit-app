# src/gui/streamlit/screens/partnership/section_partner_references.py

import streamlit as st


def _set_expander_css() -> None:
    st.html(
        """
        <style>
        .st-key-references_partnership_page_expander details {
            border: none;
        }
        .st-key-references_partnership_page_expander details summary p {
            font-size: 1.5rem;
            font-weight: 600;
        }
        </style>
        """
    )


def render_sources_and_limitations_section() -> None:
    st.subheader(":material/dictionary: References")

    _set_expander_css()

    with st.expander(
            "Assumptions & Sources",
            expanded=False,
            key="references_partnership_page_expander",
    ):
        st.warning(
            "Economic allocation only. This does not assign billing, receivables, "
            "accounting revenue recognition, or cash timing."
        )

        st.info(
            "Editable CY 2026 national non-facility reference rates (GPCI 1.0, non-QP); "
            "see Sources below for documents, date checked, and payer caveats."
        )

        st.markdown(
            """- Editable price inputs use CY 2026 national non-facility Medicare PFS references at GPCI 1.0, non-QP; they are not payer-confirmed: [CMS RVU26D](https://www.cms.gov/medicare/payment/fee-schedules/physician/pfs-relative-value-files/rvu26d), [CY 2026 PFS final rule](https://www.govinfo.gov/content/pkg/FR-2025-11-05/pdf/2025-19787.pdf). Checked 2026-12-03. Rates vary by payer, locality and contract.
- Device codes 98985 (2–15 days) and 98977 (16–30 days) are mutually exclusive here. Management 98979 covers 10–19 minutes; 98980 is first 20 minutes, then full 20-minute 98981 increments, modeled up to 3. Codes 98979/98980/98981 require live interactive communication. See [CMS 2026 rule](https://www.govinfo.gov/content/pkg/FR-2025-11-05/pdf/2025-19787.pdf) and [CMS MUE archive](https://www.cms.gov/medicare/coding-billing/national-correct-coding-initiative-ncci-edits/medicare-ncci-medically-unlikely-edit-mue-archive).
- 98975 setup is excluded. One modeled 30-day device period is assumed per active patient-month; management is calendar-month based. No duplicated time is modeled. Eligibility and interaction inputs are expected-value scenario assumptions, not clinical compliance decisions.
- Cohort counts are fractional expected values. Initial active customers and new activations each receive a full month; monthly retention applies to next month's survivors. No replacement/downtime assumption. CCC fee applies per active month even without paid claims. Collection realization assumes immediate realization; there is no payment lag.
- AF residual = collections − practitioner allocation − CCC fee and can be negative. Combined contribution excludes internal transfer of the CCC fee. AF $0 costs and CCC costs left off are not established actual costs/profits. No RPM/CCM revenue, taxes, billing costs or intra-month cash timing."""
        )
