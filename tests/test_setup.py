"""Tests for setting up the delete integration."""

from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component


async def test_setup_from_ui(hass):
    result = await hass.config_entries.flow.async_init(
        "delete", context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].state is ConfigEntryState.LOADED
    assert hass.services.has_service("delete", "file")
    assert hass.services.has_service("delete", "files_in_folder")

    result = await hass.config_entries.flow.async_init(
        "delete", context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_yaml_is_imported_once(hass):
    # "delete:" without a value is None in Home Assistant
    assert await async_setup_component(hass, "delete", {"delete": None})
    await hass.async_block_till_done()
    entries = hass.config_entries.async_entries("delete")
    assert len(entries) == 1
    assert hass.services.has_service("delete", "files_in_folder")

    result = await hass.config_entries.flow.async_init(
        "delete", context={"source": "import"}, data={}
    )
    assert result["type"] is FlowResultType.ABORT
    assert len(hass.config_entries.async_entries("delete")) == 1


async def test_unload_and_reload(hass):
    assert await async_setup_component(hass, "delete", {"delete": None})
    await hass.async_block_till_done()
    entry = hass.config_entries.async_entries("delete")[0]
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED
    assert await hass.config_entries.async_unload(entry.entry_id)
