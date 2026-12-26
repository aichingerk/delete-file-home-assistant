import pytest

import custom_components.delete  # noqa: F401  (use this repository, not the test config)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow Home Assistant to load custom_components/delete."""
