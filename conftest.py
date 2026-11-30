import pytest

pytest.register_assert_rewrite("flows")

pytest_plugins = ("fixtures.api",)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--mobile-width", type=int, choices=(393, 440))
