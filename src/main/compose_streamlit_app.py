# src/main/compose_streamlit_app.py

from pathlib import Path

from src.gui.streamlit.app import (
    StreamlitApp
)
from src.gui.streamlit.screens.ccc_model.ccc_business_model_page import (
    CCCBusinessModelPage
)
from src.gui.streamlit.screens.partnership.partnership_model_page import (
    PartnershipModelPage
)
from src.gui.streamlit.screens.pca.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselineViewModel,
)
from src.interface_adapters.view_models.partnership_model_view_models import (
    PartnershipModelViewModel,
)
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.interface_adapters.view_models.pca_service_fee_view_model import (
    PcaServiceFeeViewModel,
)
from src.main.compose_channel_baseline import (
    build_channel_baseline_dependencies
)
from src.main.compose_partnership_model import (
    build_partnership_model_dependencies
)
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_service_fee_assessment import (
    build_pca_service_fee_assessment_controller,
)

APP_NAME = "Economic Model"
DEFAULT_ROUTE_ID = "pca"  # "ccc"  "partnership"  "pca"
FILE_NAME_FAVICON = Path(r"src/gui/streamlit/static/favicon/favicon.ico")


def build_streamlit_app(
        project_root: Path,
) -> StreamlitApp:
    # --- CCC BUSINESS MODEL PAGE

    ccc_holder = SessionViewModelHolder[ChannelBaselineViewModel](
        "ccc_business_model_view_model"
    )

    ccc_dependencies = build_channel_baseline_dependencies(ccc_holder)
    ccc_page = CCCBusinessModelPage(
        ccc_dependencies.controller,
        ccc_holder,
    )

    # --- CCC-AF PARTNERSHIP MODEL PAGE

    partnership_holder = SessionViewModelHolder[PartnershipModelViewModel](
        "partnership_model_view_model"
    )

    partner_dependencies = build_partnership_model_dependencies(partnership_holder)

    partnership_page = PartnershipModelPage(
        partner_dependencies.controller,
        partnership_holder,
    )

    pca_holder = SessionViewModelHolder[PcaAnalysisViewModel](
        "pca_analysis_model_view_model"
    )
    pca_service_fee_holder = SessionViewModelHolder[PcaServiceFeeViewModel](
        "pca_service_fee_assessment_view_model"
    )
    pca_management_code_prices = {
        code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")
    }
    pca_dependencies = build_pca_analysis_dependencies(
        pca_holder,
        pca_management_code_prices,
    )
    pca_service_fee_controller = build_pca_service_fee_assessment_controller(
        pca_service_fee_holder
    )
    pca_page = PcaAnalysisModelPage(
        pca_dependencies.controller,
        pca_holder,
        pca_service_fee_controller,
        pca_service_fee_holder,
    )

    app = StreamlitApp(
        app_name=APP_NAME,
        ccc_page=ccc_page,
        partnership_page=partnership_page,
        pca_analysis_page=pca_page,
        default_page_id=DEFAULT_ROUTE_ID,
        path_file_favicon=project_root / FILE_NAME_FAVICON,
    )

    return app
