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
from src.gui.streamlit.screens.pca_model.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.screens.pca_comparison.page_pca_comparison import (
    PcaScenarioComparisonPage,
)
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES, load_app_config
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselineViewModel,
)
from src.interface_adapters.view_models.partnership_model_view_models import (
    PartnershipModelViewModel,
)
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.main.compose_channel_baseline import (
    build_channel_baseline_dependencies
)
from src.main.compose_partnership_model import (
    build_partnership_model_dependencies
)
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_scenario_comparison import (
    build_pca_scenario_comparison_dependencies,
)

APP_NAME = "Economic Model"
DEFAULT_ROUTE_ID = "pca_model"  # "ccc"  "partnership"  "pca_model"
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
    pca_management_code_prices = {
        code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")
    }
    pca_device_code_prices = {
        code: CPT_CODE_PRICES[code] for code in ("98985", "98977")
    }
    pca_dependencies = build_pca_analysis_dependencies(
        pca_holder,
        pca_management_code_prices,
        pca_device_code_prices,
    )
    scenario_dependencies = build_pca_scenario_comparison_dependencies(
        load_app_config().pca_scenario_comparison
    )
    pca_page = PcaAnalysisModelPage(pca_dependencies.controller, pca_holder)
    scenario_page = PcaScenarioComparisonPage(
        pca_dependencies.controller,
        scenario_dependencies.controller,
        pca_holder,
    )

    app = StreamlitApp(
        app_name=APP_NAME,
        ccc_page=ccc_page,
        partnership_page=partnership_page,
        pca_analysis_page=pca_page,
        pca_scenario_comparison_page=scenario_page,
        default_page_id=DEFAULT_ROUTE_ID,
        path_file_favicon=project_root / FILE_NAME_FAVICON,
    )

    """
    def render_authenticated_phase(
            *,
            session: SessionContext,
            app_container: AppContainer,
            dashboard_dependencies: DashboardPageDependencies,
            sensing_dependencies: SensingPageDependencies,
    ) -> None:
        if session.access_scope is None:
            raise RuntimeError(
                "Authenticated phase requires AccessScope."
            )

        render_router(
            app_name=_APP_NAME,
            default_route=_DEFAULT_ROUTE_ID,
            container=app_container,
            access_scope=session.access_scope,
            dashboard_dependencies=dashboard_dependencies,
            sensing_dependencies=sensing_dependencies,
        )

        if st.sidebar.button("Logout"):
            logout()

    def render_login_phase(authentication: AuthenticationContainer) -> None:
        login_form = LoginForm(
            auth_controller=authentication.auth_controller,
            auth_presenter=authentication.auth_presenter,
        )

        login_form.render()

    render_login_phase(
        authentication=authentication,
    )

    render_authenticated_phase(
        app=app,
    )
    """

    return app
