# ovos-PHAL-plugin-app-launcher documentation

<!-- agent-hint
covers: the path of a request and the list of pages
source: ovos_phal_plugin_app_launcher/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

Control the desktop applications of a machine through the OpenVoiceOS messagebus.

```mermaid
flowchart LR
    client["Client, for example the launcher skill"] -->|request| bus[messagebus]
    bus --> plugin[Plugin in the PHAL service]
    plugin -->|response| bus
    plugin --> files[".desktop files"]
    plugin --> processes[processes]
    plugin --> windows["windows, through wmctrl"]
```

The [README](../README.md) has the install steps, the settings and a first request.

| Page | What you get there |
|---|---|
| [Applications and names](applications.md) | Which applications the plugin finds, which names match, and the limits. |
| [Bus messages](bus-messages.md) | The four requests, their responses and the errors. |
