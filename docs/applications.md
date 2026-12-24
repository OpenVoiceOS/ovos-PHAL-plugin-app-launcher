# Applications and names

<!-- agent-hint
covers: the application scan, the names, the match, launch, close and the limits
source: ovos_phal_plugin_app_launcher/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md, README.md
-->

This page says which applications the plugin finds and which names they answer to.
It also says what `launch`, `close` and `is_running` do with a name.

## Your own commands and aliases

Use `user_commands` to add a command of your own.
Use `aliases` to add names to an application.

```json
{
  "PHAL": {
    "ovos-phal-plugin-app-launcher": {
      "user_commands": {"Backup Files": "/home/user/bin/backup.sh --all"},
      "aliases": {
        "firefox": ["Web Browser"],
        "kcalc": ["Calculator"]
      }
    }
  }
}
```

The plugin splits a command line with `shlex.split`.
With `shell` set to `false`, it does not expand `~`, variables or pipes.

The plugin puts the requested name in title case before it compares it with its list.
The comparison is case-sensitive.
Thus write each command name and each alias in title case, such as `Web Browser`.
A name in lower case can stay below the threshold.

Each key of `aliases` must be equal to a name of an application, for example its program name.
Your `aliases` value replaces the default, so repeat the `kcalc` entry to keep it.

Give each command a name that no application has.
An application with the same name replaces your command.

## Where the plugin looks

The plugin reads the `.desktop` files in these folders:

- `/usr/share/applications/`
- `/usr/local/share/applications/`
- `~/.local/share/applications/`

It does not read `XDG_DATA_DIRS`.
It does not find an application whose `.desktop` file is only in another folder.

## Which files count

A file counts when all these conditions are true:

- Its name ends with `.desktop`.
- It has a `Desktop Entry` section with an `Exec` line.
- Its `Type` is `Application`.
- The [filter settings](../README.md#configuration) keep it.

The plugin does not read `NoDisplay` or `Hidden`.
An entry that a desktop menu hides can thus be in the list.

`target_categories` with values also leaves out each file without a `Categories` line.
`target_keywords` with values leaves out each file without a `Keywords` line.

## The program

The plugin keeps only the program name from the `Exec` line:

1. It takes the first word.
2. It removes the folder.
3. It removes all text from the first dot.

It drops the arguments.
The program must thus be on the `PATH` of the PHAL service.
An application that starts through another program, such as `env` or `flatpak`, starts only that program.
For such an application, add a command in `user_commands`.

## Names

An application answers to these names:

- Its program name.
- Its `Name` line and each `Name[..]` line, for all languages in the file.
- A title case form of each of these names, with spaces for `-` and `_`. It keeps only the text after the last dot.
- The aliases that `aliases` gives to one of these names.

The plugin keeps a scanned name only when it has 3 to 20 characters.
This rule does not apply to aliases or to your own commands.

For an application in the `KDE` category, a name that starts with `K` also works with `C`.
For example, `Kate` also answers to `Cate`.

## The match

The plugin compares the requested name with each name in its list.
It uses `match_one` from `ovos_utils.parse`, which gives a score from 0 to 1.
It takes the name with the best score.
A score below `match_threshold` is not a match.

The plugin builds the list at the first request that needs it.
A `list` request builds the list again.
The launcher skill does not send `list`.
Thus restart the PHAL service after you install an application.

## Launch

The plugin starts the program with `subprocess.Popen`.
It then looks at the process, and looks again 0.3 seconds later if the process still runs.
An exit code other than zero at either time gives an error response.

## Close and running state

With `wmctrl`, the plugin looks at the windows first:

- It compares the requested name, without a change of case, with the title and the process name of each window.
- It takes the windows with the best score, if that score reaches `match_threshold`.
- `close` closes the first of these windows with `wmctrl -ic`.
- With `terminate_all`, `close` closes each of them.

The filters and the list do not apply to this step.

`close` looks at the processes when no window matches, or when no `wmctrl -ic` call finishes.
It does not check that the window closed.
`is_running` looks at the processes when no window matches.
Without `wmctrl`, both look only at the processes.

The process step works this way:

- It finds the program of the requested name in its list.
- It takes each process whose name has a score above 0.9 against that program name.
- It skips zombie processes.
- `close` asks the newest process to end with `terminate`.
- With `terminate_all`, `close` asks each of them.

`is_running` answers `true` when a window or a process matches.

## Limits

- The process step matches only the program name, not the arguments. For a command such as `python3 script.py`, it finds each `python3` process. See [#15](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/15).
- The process step does not find an application whose process has another name than its program. See [#15](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/15).
- With `shell: true`, only the first word of a command is the program. The other words do not reach it. See [#16](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/16).
- A `.desktop` file that `configparser` rejects, for example with a repeated key, stops the whole scan. See [#17](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/17).
- An empty list gives no match. [Bus messages](bus-messages.md#when-no-response-comes) says what a client receives. See [#18](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-app-launcher/issues/18).

---

[Home](index.md) · [Next →](bus-messages.md)
