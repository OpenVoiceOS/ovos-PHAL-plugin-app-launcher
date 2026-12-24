# Bus messages

<!-- agent-hint
covers: the four bus requests, their responses, the errors and the cases with no response
source: ovos_phal_plugin_app_launcher/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/applications.md, README.md
-->

This page is for a program that sends requests to the plugin.

## Example

This program reads the application list.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait(10)

response = bus.wait_for_response(Message("ovos.phal.app_launcher.list"), timeout=5)
if response is not None:
    for app in response.data.get("apps", []):
        print(app["name"], app["exec"])
bus.close()
```

## Requests and responses

The type of each response is the type of the request with `.response` at the end.

| Request | Request data | Response data |
|---|---|---|
| `ovos.phal.app_launcher.list` | none | `apps`: a list of `{name, exec}` |
| `ovos.phal.app_launcher.launch` | `name` | `name`, `success: true` |
| `ovos.phal.app_launcher.close` | `name` | `name`, `success: true` |
| `ovos.phal.app_launcher.is_running` | `name` | `name`, `running` (`true` or `false`) |

The `list` response has one entry for each program or command line.
`exec` is the program name of an application, or the command line of your own command.
`name` is one of the names that lead to that `exec`.
The plugin does not fix which one, so it can differ after a restart of the service.

## Errors

A failed request gives a response with an `error` text, except in the [cases with no response](#when-no-response-comes).
A response with `success: true` has no `error`.
For `close`, it says that the plugin ran `wmctrl -ic` on a window, or called `terminate` on a process.
It does not say that the application ended.

| `error` | Requests | Cause |
|---|---|---|
| `invalid or missing name` | `launch`, `close`, `is_running` | `name` is not a text, or it is empty or only spaces. |
| `No application matched '<name>'` | `launch` | No name reaches `match_threshold`. |
| `process exited with code <code>` | `launch` | The program ended at once with a code other than zero. |
| `No running process matched '<name>'` | `close` | No window and no process matched, or the plugin could not close what matched. |

The `is_running` response for an invalid name also has `running: false`.
An exit code error also has `success: false`.

Other errors carry the text of the Python exception:

- `launch` answers each exception this way.
- `close` and `is_running` answer this way for a `psutil` error.
- `list` answers this way for an `OSError`.

## When no response comes

A `.desktop` file that `configparser` rejects makes the [application scan](applications.md#limits) fail.
The plugin scans at each `list` request, and at a request that needs the list before one exists.
A scan can also find no application.

| Request | The scan fails | The list is empty |
|---|---|---|
| `list` | No response. | An empty `apps` list. |
| `launch` | An `error` response. | An `error` response. |
| `close` | No response, unless `wmctrl -ic` finishes for a window. | No response, unless `wmctrl -ic` finishes for a window. |
| `is_running` | No response, unless a window matches. | No response, unless a window matches. |

Thus always give `wait_for_response` a timeout, and handle `None`.
See [#17](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/17) and [#18](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/18).

Each call to `wmctrl` stops after 3 seconds.
A `close` request can make more than one call.
The default timeout of `wait_for_response` is 3 seconds, so set a longer one.

## Across machines

The plugin and its client share only the messagebus.
The plugin acts on the machine where it runs.
When the client runs on another machine, something must carry these messages between the two buses.
This package does not do that.

---

[← Prev](applications.md) · [Home](index.md)
