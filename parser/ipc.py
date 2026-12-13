import json
import os
import subprocess
import threading
from pathlib import Path
from typing import Callable

from gi.repository import GLib


class MangoIPC:
    """Wrapper around mmsg and mango CLI for live compositor queries and streams."""

    def __init__(self):
        self.runtime_dir = Path(os.getenv("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
        self.error_log = self.runtime_dir / "mango" / "config-errors.log"

    def _run(self, *args: str) -> str:
        try:
            res = subprocess.run(
                ["mmsg", *args],
                capture_output=True,
                text=True,
                check=False,
                timeout=2.0,
            )
            return res.stdout.strip()
        except FileNotFoundError:
            return "mmsg binary not found in PATH"
        except Exception as exc:
            return f"IPC error: {exc}"

    def get_version(self) -> str:
        return self._run("get", "version")

    def get_monitors(self) -> str:
        return self._run("get", "all-monitors")

    def get_monitors_data(self) -> list[dict]:
        raw = self.get_monitors()
        try:
            data = json.loads(raw)
            return data.get("monitors", [])
        except Exception:
            return []

    def get_clients(self) -> str:
        return self._run("get", "all-clients")

    def get_clients_data(self) -> list[dict]:
        raw = self.get_clients()
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                return data.get("clients", [])
            if isinstance(data, list):
                return data
            return []
        except Exception:
            return []

    def get_focused_client(self) -> str:
        return self._run("get", "focusing-client")

    def get_layers(self) -> str:
            return self._run("get", "all-layers")

        def get_last_open_surface(self) -> str:
            return self._run("get", "last_open_surface")

        def get_layers_data(self) -> list[dict]:
            raw = self.get_layers()
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    return data.get("layers", [])
                if isinstance(data, list):
                    return data
                return []
            except Exception:
                return []

    def get_layouts(self) -> str:
        return self._run("get", "layouts")

    def get_layouts_data(self) -> list[dict]:
        raw = self.get_layouts()
        try:
            data = json.loads(raw)
            return data.get("layouts", [])
        except Exception:
            return []

    def get_keymode(self) -> str:
        return self._run("get", "keymode")

    def get_keyboard_layout(self) -> str:
        return self._run("get", "keyboardlayout")

    def dispatch(self, func_and_args: str, target_client_id: str | None = None) -> str:
        cmd = ["dispatch", func_and_args]
        if target_client_id:
            cmd.append(f"client,{target_client_id}")
        return self._run(*cmd)

    def check_config(self, config_path: Path | None = None) -> tuple[bool, str]:
        """Validate configuration syntax using `mango -p` before reloading."""
        cmd = ["mango", "-p"]
        if config_path:
            cmd.extend(["-c", str(config_path)])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        except FileNotFoundError:
            return False, "mango binary not found in PATH"

        output = (res.stdout + "\n" + res.stderr).strip()
        if res.returncode != 0:
            return False, output or "Configuration check failed"

        if self.error_log.is_file():
            log_text = self.error_log.read_text(encoding="utf-8", errors="ignore").strip()
            if log_text:
                return False, log_text

        return True, "Configuration syntax OK"

    def reload_config(self, config_path: Path | None = None) -> tuple[bool, str]:
        """Validate config and trigger live compositor reload."""
        ok, msg = self.check_config(config_path)
        if not ok:
            return False, msg
        out = self.dispatch("reload_config")
        return True, out or "Configuration reloaded successfully"

    def watch_async(
        self,
        topic: str,
        on_event: Callable[[str], None],
        extra_arg: str | None = None,
    ) -> subprocess.Popen | None:
        """Stream `mmsg watch <topic>` events in a daemon thread and dispatch to GTK main loop."""
        cmd = ["mmsg", "watch", topic]
        if extra_arg:
            cmd.append(extra_arg)

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=1,
            )
        except Exception:
            return None

        def _reader():
            assert proc.stdout is not None
            for line in proc.stdout:
                clean = line.strip()
                if clean:
                    GLib.idle_add(on_event, clean)

        threading.Thread(target=_reader, daemon=True).start()
        return proc
