"""Tests for importing YAML-configured players into config entries."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.components.media_player import DOMAIN as MP_DOMAIN
from homeassistant.components.media_player import MediaPlayerState
from homeassistant.components.mqtt.const import CONF_TOPIC
from homeassistant.const import CONF_ID, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry

from custom_components.shairport_sync.const import DOMAIN

YAML_TOPIC = "yaml/topic"
YAML_UID = f"shairport-sync-{YAML_TOPIC}"
YAML_CONFIG = {
    MP_DOMAIN: {
        "platform": DOMAIN,
        "name": "Yaml Player",
        "topic": YAML_TOPIC,
    }
}


async def _setup_yaml(hass: HomeAssistant) -> None:
    assert await async_setup_component(hass, MP_DOMAIN, YAML_CONFIG)
    await hass.async_block_till_done()


async def test_yaml_imported(hass: HomeAssistant, mqtt_mock) -> None:
    """A YAML player becomes a config entry with a device and a repair issue."""
    await _setup_yaml(hass)

    entries = hass.config_entries.async_entries(DOMAIN)
    assert len(entries) == 1
    entry = entries[0]
    assert entry.source == config_entries.SOURCE_IMPORT
    assert entry.unique_id == YAML_UID
    assert entry.data[CONF_NAME] == "Yaml Player"
    assert entry.data[CONF_TOPIC] == YAML_TOPIC

    state = hass.states.get("media_player.yaml_player")
    assert state is not None
    assert state.state == MediaPlayerState.IDLE

    entity = er.async_get(hass).async_get("media_player.yaml_player")
    assert entity.config_entry_id == entry.entry_id
    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, YAML_TOPIC), entry.entry_id
    )
    assert device is not None
    assert entity.device_id == device.id

    issue = ir.async_get(hass).async_get_issue(DOMAIN, "deprecated_yaml")
    assert issue is not None
    assert issue.severity is ir.IssueSeverity.WARNING
    assert issue.breaks_in_ha_version == "2027.8.0"


async def test_yaml_import_keeps_entity_id(hass: HomeAssistant, mqtt_mock) -> None:
    """An entity created from YAML before the import keeps its entity ID."""
    registry = er.async_get(hass)
    legacy = registry.async_get_or_create(
        MP_DOMAIN, DOMAIN, YAML_UID, suggested_object_id="main_bedroom"
    )
    assert legacy.entity_id == "media_player.main_bedroom"
    assert legacy.config_entry_id is None

    await _setup_yaml(hass)

    entry = hass.config_entries.async_entries(DOMAIN)[0]
    entity = registry.async_get("media_player.main_bedroom")
    assert entity.config_entry_id == entry.entry_id
    assert entity.device_id is not None
    assert hass.states.get("media_player.main_bedroom") is not None
    assert hass.states.get("media_player.yaml_player") is None


async def test_yaml_already_imported(hass: HomeAssistant, mqtt_mock) -> None:
    """On later starts the YAML is not imported again, but the issue remains."""
    MockConfigEntry(
        domain=DOMAIN,
        source=config_entries.SOURCE_IMPORT,
        unique_id=YAML_UID,
        data={CONF_ID: YAML_UID, CONF_NAME: "Yaml Player", CONF_TOPIC: YAML_TOPIC},
    ).add_to_hass(hass)

    await _setup_yaml(hass)

    assert len(hass.config_entries.async_entries(DOMAIN)) == 1
    assert ir.async_get(hass).async_get_issue(DOMAIN, "deprecated_yaml") is not None

    # At startup Home Assistant loads every config entry
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    assert hass.states.async_entity_ids(MP_DOMAIN) == ["media_player.yaml_player"]


async def test_import_flow_invalid_topic(hass: HomeAssistant, mqtt_mock) -> None:
    """The import flow rejects a topic that can't be subscribed to."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_IMPORT},
        data={CONF_NAME: "Bad", CONF_TOPIC: "bad/#/topic"},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "invalid_subscribe_topic"


async def test_yaml_import_failed(hass: HomeAssistant, mqtt_mock) -> None:
    """A failed import raises an error issue instead of the deprecation one."""
    with patch.object(
        hass.config_entries.flow,
        "async_init",
        return_value={"type": FlowResultType.ABORT, "reason": "unknown"},
    ):
        await _setup_yaml(hass)

    issues = ir.async_get(hass)
    assert issues.async_get_issue(DOMAIN, "deprecated_yaml") is None
    issue = issues.async_get_issue(
        DOMAIN, f"deprecated_yaml_import_failed_{YAML_TOPIC}"
    )
    assert issue is not None
    assert issue.severity is ir.IssueSeverity.ERROR
    assert issue.translation_placeholders == {"topic": YAML_TOPIC, "reason": "unknown"}
