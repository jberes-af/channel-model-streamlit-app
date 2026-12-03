# src/gui/streamlit/components/segmented_control_css.py


CSS_VERTICAL_SEGMENT_CONTROL: str = """
<style>

/* =========================
   ALL SEGMENT BUTTONS
   ========================= */

[class*="st-key-vertical_segment_"] button,
[class*="st-key-vertical_segment_selected_"] button {
    border: none !important;
    box-shadow: none !important;
    background-color: transparent !important;

    justify-content: flex-start !important;
    text-align: left !important;
}


[class*="st-key-vertical_segment_"] button > div,
[class*="st-key-vertical_segment_selected_"] button > div {
    width: 100%;
    justify-content: flex-start !important;
}

/* =========================
   SELECTED SEGMENT
   ========================= */

[class*="st-key-vertical_segment_selected_"] button {
    background-color: #fbf1f3 !important;
    font-weight: 600 !important;
}


/* =========================
   HOVER
   ========================= */

[class*="st-key-vertical_segment_"] button:hover,
[class*="st-key-vertical_segment_selected_"] button:hover {
    border: none !important;
    box-shadow: none !important;
    background-color: #f5f5f5 !important;
}

</style>
"""
