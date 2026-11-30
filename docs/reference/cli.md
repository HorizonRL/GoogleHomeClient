# Command line

```text
HomeClient.exe [--autostart] [--no-window] [--no-tray] [--port N]
```

| Option | Effect |
|---|---|
| `--autostart` | Launched at Windows sign-in: start in the tray (no window) and fire **PC turns on**, once per sign-in. Used by the *Start with Windows* entry. |
| `--no-window` | Don't open the window on start |
| `--no-tray` | Run without a tray icon (stop with ++ctrl+c++). Useful for development. |
| `--port N` | Use this port for the local UI instead of the saved one |

Only one copy runs at a time. Launching it again just opens the existing window.

From source, use `python -m ghclient` with the same options, or `pythonw run.pyw` to run without a console.

## Environment variables
| Variable | Effect |
|---|---|
| `GHC_DATA_DIR` | Use this folder for data instead of `%APPDATA%\GoogleHomeClient` |
