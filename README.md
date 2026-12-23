# ovos-PHAL-plugin-app-launcher

<!-- agent-hint
covers: what the plugin does, the install, the settings and one bus request
source: ovos_phal_plugin_app_launcher/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This PHAL plugin for [OpenVoiceOS](https://openvoiceos.org) lists, launches, closes and checks desktop applications.
A client sends each request on the messagebus.
The plugin finds applications in the `.desktop` files of a Linux desktop.

The [ovos-skill-application-launcher](https://github.com/OpenVoiceOS/ovos-skill-application-launcher) skill is one client.
It turns speech such as "launch Firefox" into `is_running`, `launch` and `close` requests.

## Install

PyPI holds only prerelease versions of this package, so the command allows prereleases.

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-app-launcher
```

Install the plugin in the environment that runs the PHAL service (`ovos-PHAL`).
Then restart that service.
The service loads the plugin without a configuration entry.

`wmctrl` is an optional system program.
Install it with the package manager of your system.
With `wmctrl`, `close` tries to close a window before it ends a process.

For voice commands, also install the skill in the environment that runs OpenVoiceOS.
Only prereleases of the skill send these requests.

```bash
uv pip install --prerelease=allow ovos-skill-application-launcher
```

## Configuration

Put the settings in `mycroft.conf`, under `PHAL`.
The values in this block are the defaults.

```json
{
  "PHAL": {
    "ovos-phal-plugin-app-launcher": {
      "skip_categories": ["Settings", "ConsoleOnly", "Building"],
      "skip_keywords": [],
      "target_categories": [],
      "target_keywords": [],
      "blacklist": [],
      "require_icon": true,
      "require_categories": true,
      "aliases": {"kcalc": ["calculator"]},
      "user_commands": {},
      "match_threshold": 0.85,
      "terminate_all": false,
      "shell": false,
      "disable_window_manager": false
    }
  }
}
```

| Key | Type | Default | Effect |
|---|---|---|---|
| `skip_categories` | list | `["Settings", "ConsoleOnly", "Building"]` | Leaves out an application that has one of these categories. |
| `skip_keywords` | list | `[]` | Leaves out an application that has one of these keywords. |
| `target_categories` | list | `[]` | A list with values keeps only applications in one of these categories. |
| `target_keywords` | list | `[]` | A list with values keeps only applications with one of these keywords. |
| `blacklist` | list | `[]` | Leaves out these `.desktop` file names and these `Name` values. |
| `require_icon` | bool | `true` | Leaves out an application without an `Icon` line. |
| `require_categories` | bool | `true` | Leaves out an application without a `Categories` line. |
| `aliases` | object | `{"kcalc": ["calculator"]}` | Adds [names to an application](docs/applications.md#your-own-commands-and-aliases). A value with entries replaces the default. |
| `user_commands` | object | `{}` | Adds [your own commands](docs/applications.md#your-own-commands-and-aliases), each as a name and a command line. |
| `match_threshold` | number | `0.85` | The lowest score, from 0 to 1, that counts as a match. |
| `terminate_all` | bool | `false` | `close` acts on each match, not only on the first one. |
| `shell` | bool | `false` | Goes to `subprocess.Popen`. With `true`, the program [gets no arguments](docs/applications.md#limits). |
| `disable_window_manager` | bool | `false` | Stops the use of `wmctrl`. |

`"enabled": false` in the same block stops the PHAL service from loading the plugin.
Restart the service after you change a setting.

## Example

This program asks the plugin to launch Firefox.
It needs a running messagebus and a running PHAL service.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait(10)

request = Message("ovos.phal.app_launcher.launch", {"name": "firefox"})
response = bus.wait_for_response(request, timeout=5)
if response is None:
    print("No response")
else:
    print(response.data)
bus.close()
```

A successful launch gives a response with the `name` and `success: true`.

## Documentation

| Page | What you get there |
|---|---|
| [Applications and names](docs/applications.md) | Which applications the plugin finds, which names match, and the limits. |
| [Bus messages](docs/bus-messages.md) | The four requests, their responses and the errors. |
| [PHAL in the OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | How the PHAL service loads and configures its plugins. |

## Credits

[TigreGótico](https://tigregotico.pt) develops this plugin for [OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

Apache-2.0, as `pyproject.toml` states.
