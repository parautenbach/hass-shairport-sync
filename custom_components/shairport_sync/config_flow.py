"""Config flow for Shairport Sync media player."""

from __future__ import annotations

from typing import Any

import homeassistant.helpers.config_validation as cv
import probatio
from homeassistant.components.mqtt.const import CONF_TOPIC
from homeassistant.components.mqtt.util import valid_subscribe_topic
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ID, CONF_NAME

from .const import DOMAIN


def _unique_id(topic: str) -> str:
    """Build a "unique" ID from the MQTT topic.

    YAML-created players used the same format, so imported entities keep their
    entity IDs and history.
    """
    return f"shairport-sync-{topic}"


class ShairportConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle config flow for Shairport Sync."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initiated by the user."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                valid_subscribe_topic(user_input[CONF_TOPIC])
            except probatio.Invalid:
                errors[CONF_TOPIC] = "invalid_subscribe_topic"

            if not errors:
                return await self._async_create(
                    user_input[CONF_NAME], user_input[CONF_TOPIC]
                )

        user_input = user_input or {}

        data_schema = probatio.Schema(
            {
                probatio.Required(CONF_NAME): cv.string,
                probatio.Required(
                    CONF_TOPIC,
                    description={
                        "suggested_value": user_input.get(CONF_TOPIC, "Shairport")
                    },
                ): cv.string,
            }
        )

        return self.async_show_form(
            step_id="user", data_schema=data_schema, errors=errors
        )

    async def async_step_import(self, import_data: dict[str, Any]) -> ConfigFlowResult:
        """Import a player configured with the deprecated YAML platform."""
        try:
            valid_subscribe_topic(import_data[CONF_TOPIC])
        except probatio.Invalid:
            return self.async_abort(reason="invalid_subscribe_topic")

        return await self._async_create(import_data[CONF_NAME], import_data[CONF_TOPIC])

    async def _async_create(self, name: str, topic: str) -> ConfigFlowResult:
        """Create the config entry, or abort if the topic is already configured."""
        uid = _unique_id(topic)
        await self.async_set_unique_id(uid)
        self._abort_if_unique_id_configured()

        data = {CONF_ID: uid, CONF_NAME: name, CONF_TOPIC: topic}
        return self.async_create_entry(title=f"{DOMAIN} {topic}", data=data)
