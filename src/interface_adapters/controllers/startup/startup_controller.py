# path_file: src/interface_adapters/controllers/startup_controllers/startup.py

from src.application.use_cases.startup.startup_use_case import (
    StartupResult,
    BuildStartupUseCase,
)


class StartupController:
    def __init__(
            self,
            use_case: BuildStartupUseCase
    ):
        self._use_case = use_case

    def run_startup_app(
            self,
    ) -> StartupResult:
        return self._use_case.execute()
