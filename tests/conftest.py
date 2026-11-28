from collections.abc import Callable, Generator
from pathlib import Path
from typing import ParamSpec, Protocol, TypeVar

import pytest
from pyinstrument import Profiler

PROFILE_PATH: Path = Path(__file__).parent.parent / ".profiles"

P = ParamSpec("P")
T = TypeVar("T")


class ProfileRunner(Protocol):
    def __call__(
        self,
        func: Callable[P, T],
        *args: P.args,
        **kwargs: P.kwargs
    ) -> T: ...


def pytest_addoption(parser: pytest.Parser) -> None:
    # parser.addini("profile", "Enable profiling", bool, False)
    # parser.addini("profile_iterations", "Iterations count", int, default=1000)
    parser.addoption("--profile", action="store_true", default=False)
    parser.addoption("--profile-iterations", type=int, action="store", default=1000)


@pytest.fixture(scope="session")
def profile[T](request: pytest.FixtureRequest) -> Generator[ProfileRunner]:
    config = request.config
    profile_enabled: bool = config.getoption("--profile")
    profile_iterations: int = config.getoption("--profile-iterations")
    profiler = Profiler()

    def profile_function(func: Callable[..., T], *args, **kwargs) -> T:
        if profile_enabled:
            profiler.start()

        for _ in range(profile_iterations):
            result = func(*args, **kwargs)

        if profile_enabled:
            profiler.stop()

        return result

    yield profile_function

    if profile_enabled:
        PROFILE_PATH.mkdir(exist_ok=True)
        # TODO: Better name
        result_file = PROFILE_PATH / "profile_results.html"
        profiler.write_html(result_file)
