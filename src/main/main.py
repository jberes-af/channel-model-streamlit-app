# path-file: src/main/main.py

"""
Local entry point:
python -m streamlit run src/main/main.py
"""

from pathlib import Path

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pathlib import Path
from typing import TYPE_CHECKING

import logging

# --- APPLICATION

# --- UI FRAMEWORK

from src.gui.streamlit.app import run_app

# --- INTERFACE ADAPTERS

# --- MAIN & COMPOSITE ROOT

from src.infrastructure.config.app_config import (
    AppConfig,
    load_app_config,
)
from src.main.compose_infrastructure_adapters import (
    InfrastructureAdaptersContainer,
    build_infrastructure_adapters,
)
from src.main.compose_use_cases import (
    UseCasesContainer,
    build_use_cases,
)
from src.main.compose_presenters import (
    PresentersContainer,
    build_presenters,
)
from src.main.compose_controllers import (
    ControllersContainer,
    build_controllers,
)
from src.main.compose_gui_dependencies import (
    GuiDependenciesContainer,
    build_gui_dependencies,
)

if TYPE_CHECKING:
    pass


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s |  %(message)s | %(filename)s:%(lineno)d",
    )


ROOT_DIR = Path(__file__).parent.parent.parent
APP_NAME = "Alerta Analytics"
DEFAULT_ROUTE_ID = "overview"


# --- PROGRAM

def main() -> int:
    configure_logging()

    app_config: AppConfig = load_app_config()

    use_cases_container: UseCasesContainer = (
        build_use_cases(
            project_root=ROOT_DIR,
            app_config=app_config,
        ))

    presenters_container: PresentersContainer = (
        build_presenters()
    )

    infrastructure_container: InfrastructureAdaptersContainer = (
        build_infrastructure_adapters()
    )

    controllers_container: ControllersContainer = (
        build_controllers(
            infrastructure_container=infrastructure_container,

            use_cases_container=use_cases_container,
            presenters_container=presenters_container,
        ))

    gui_dependencies_container: GuiDependenciesContainer = (
        build_gui_dependencies(
            infrastructure_container=infrastructure_container,
            controllers_container=controllers_container,
        ))

    run_app(
        app_name=APP_NAME,
        default_page=DEFAULT_ROUTE_ID,
        path_file_favicon=ROOT_DIR / app_config.favicon_file,
        gui_dependencies_container=gui_dependencies_container,
    )

    return 0


if __name__ == "__main__":
    main()
