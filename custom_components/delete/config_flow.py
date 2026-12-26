"""Set up the delete integration from the Home Assistant UI."""

from homeassistant.config_entries import ConfigFlow

from . import DOMAIN


class DeleteConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask for confirmation only, there is nothing to configure.

    "single_config_entry" in manifest.json prevents a second entry.
    """

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle "Add integration" in the UI."""
        if user_input is None:
            return self.async_show_form(step_id="user")
        return self.async_create_entry(title="Delete", data={})

    async def async_step_import(self, import_data):
        """Handle "delete:" in configuration.yaml."""
        return self.async_create_entry(title="Delete", data={})
