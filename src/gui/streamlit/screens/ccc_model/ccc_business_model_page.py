# src/gui/streamlit/screens/ccc_model/ccc_business_model_page.py

from src.gui.streamlit.screens.ccc_model.render_channel_baseline import (
    render_channel_baseline
)
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder
)
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselineViewModel,
)


class CCCBusinessModelPage:
    def __init__(
            self,
            controller,
            view_model_holder: SessionViewModelHolder[ChannelBaselineViewModel]
    ):
        self.controller = controller
        self.view_model_holder = view_model_holder

    def render(self):
        render_channel_baseline(
            self.controller,
            self.view_model_holder)
