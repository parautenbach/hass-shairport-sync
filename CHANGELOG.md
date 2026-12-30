## v1.6.1
### Improvements
- Complete the European Portuguese translation, adding the YAML deprecation repairs (thanks
  Guilherme Pintão).

## v1.6.0
### Compatibility
- Requires Home Assistant 2026.11.0 or newer
### Deprecations
- YAML setup (`platform: shairport_sync`) is deprecated. Players configured in YAML are imported
  into config entries on startup, keeping their entity IDs, and a repair asks you to remove the
  YAML. Home Assistant 2027.8 stops linking entities without a config entry to a device.
### New
- German translation for config flow (thanks [lejacobdev](https://github.com/lejacobdev)).
### Improvements
- Players are shown as services instead of devices, since each is a Shairport Sync instance
  rather than the hardware it runs on.
- Unit tests use Home Assistant's own pytest-homeassistant package instead of
  pytest-homeassistant-custom-component

## v1.5.0
### Compatibility
- Requires Home Assistant 2026.9.0 or newer (uses Probatio, which replaced voluptuous)
### New
- Volume slider
- Polish translation for config flow
### Fixes
- Await platform setup and use `async_unload_platforms`, as required by current Home Assistant Core
- Title, artist and album updates are shown immediately instead of waiting for the next state change
### Improvements
- Unit tests using pytest-homeassistant-custom-component, run on GitHub Actions against the
  minimum and latest supported Home Assistant
- Type annotations, checked by mypy in strict mode
- Development and testing documentation

## v1.4.0
### Fixes
- Home Assistant Core deprecations
- Python 3.12 compatibility

## v1.3.1
### Improvements
- Changelog corrections and links to contributors (no code changes).

## v1.3.0
### New
- Portuguese translation for config flow (thanks [ViPeR5000](https://github.com/ViPeR5000)).

## v1.2.1
### Fixes
- Set the idle state when the stream ends (`active_end`) and clear the metadata, so the card doesn't show the last track (thanks [mill1000](https://github.com/mill1000)).

## v1.2.0
### New
- Support for album name (thanks [ahayworth](https://github.com/ahayworth)).
- Using config flow (UI) (thanks [mill1000](https://github.com/mill1000)).
- Inclusion in HACS.
### Fixes
- Fixing an issue with the MQTT subscription to better handle stopped/paused streams: resumed streams (`play_resume`) now show as playing, and flushed streams (`play_flush`) as paused (thanks [mill1000](https://github.com/mill1000)).
- An exception when removing the media player (thanks [mill1000](https://github.com/mill1000)).
### Improvements
- The player's state updates as soon as you press a control, instead of waiting for Shairport Sync to report back (thanks [mill1000](https://github.com/mill1000)).
- Stop sends Shairport Sync's `stop` command (thanks [mill1000](https://github.com/mill1000)).
- Some technical changes regarding code structure.

## v1.1.1
### Deprecations
- Replace deprecated HA device class for media player speakers. 

## v1.1.0
### Compatibility
- Support for Home Assistant 2021.12, where the MQTT publish function is now a coroutine.

## v1.0.3
### New
- HACS support (thanks [ahayworth](https://github.com/ahayworth) and [qcasey](https://github.com/qcasey)).

## v0.1.0
### New
- Initial release.
