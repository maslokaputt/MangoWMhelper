import os
from pathlib import Path


class MangoConfig:
    """Read and write directives across mangoWM config.conf and any `source=` files."""

    def __init__(self, config_path: Path | None = None):
        self.config_path = config_path or (Path.home() / ".config" / "mango" / "config.conf")

    def _resolve_source_path(self, raw_target: str, base_dir: Path) -> Path:
        expanded = os.path.expandvars(os.path.expanduser(raw_target.strip()))
        candidate = Path(expanded)
        if not candidate.is_absolute():
            candidate = base_dir / candidate
        return candidate.resolve()

    def get_source_files(self) -> list[Path]:
        """Return ordered list of config.conf followed by all resolved `source=` files."""
        visited: list[Path] = []

        def _walk(path: Path) -> None:
            resolved = path.resolve()
            if resolved in visited or not resolved.is_file():
                return
            visited.append(resolved)

            try:
                content = resolved.read_text(encoding="utf-8")
            except Exception:
                return

            for line in content.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or "=" not in stripped:
                    continue
                k, v = stripped.split("=", 1)
                if k.strip() == "source" and v.strip():
                    target = self._resolve_source_path(v, resolved.parent)
                    _walk(target)

        _walk(self.config_path)
        return visited if visited else [self.config_path]

    def _find_target_file(self, keywords: tuple[str, ...]) -> Path:
        """Pick an existing sourced file matching keywords (e.g. 'bind', 'rule', 'color'), or fallback to main config."""
        for path in self.get_source_files()[1:]:
            stem = path.stem.lower()
            if any(kw in stem for kw in keywords):
                return path
        return self.config_path

    def _iter_lines(self) -> list[tuple[Path, str]]:
        """Yield (file_path, raw_line) across config.conf and all sourced files in order."""
        entries: list[tuple[Path, str]] = []
        for path in self.get_source_files():
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                entries.append((path, line))
        return entries

    def get_directives(self, key: str) -> list[str]:
        """Return all values matching `key=value` across config.conf and sourced files."""
        results: list[str] = []
        for _path, line in self._iter_lines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            k, v = stripped.split("=", 1)
            if k.strip() == key:
                results.append(v.strip())
        return results

    def set_single_directive(self, key: str, value: str) -> None:
        """Update `key=value` in whichever sourced file defines it, or append to a matching/main file."""
        for path in self.get_source_files():
            if not path.is_file():
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            updated = False
            new_lines: list[str] = []

            for line in lines:
                stripped = line.strip()
                if stripped and not stripped.startswith("#") and "=" in stripped:
                    k, _ = stripped.split("=", 1)
                    if k.strip() == key:
                        new_lines.append(f"{key}={value}")
                        updated = True
                        continue
                new_lines.append(line)

            if updated:
                path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
                return

        # Not found yet: route color/theme keys to colors file if sourced, otherwise main config
        target = (
            self._find_target_file(("color", "theme", "visual"))
            if "color" in key or "border" in key or "gap" in key
            else self.config_path
        )
        self._append_raw(target, f"{key}={value}\n")

    def append_directive(self, key: str, value: str) -> None:
        """Append `key=value` to a matching sourced file (e.g. rules/autostart) or main config."""
        if key in ("window_rule", "tag_rule", "layer_rule"):
            target = self._find_target_file(("rule",))
        elif key in ("exec", "exec_once"):
            target = self._find_target_file(("autostart", "exec", "startup"))
        else:
            target = self.config_path

        self._append_raw(target, f"{key}={value}\n")

    def remove_directive(self, key: str, value: str) -> None:
        """Remove exact `key=value` line from whichever sourced file contains it."""
        self.remove_raw_line(f"{key}={value}")

    def get_bindings(self) -> list[dict]:
        """Parse bind[flags]=MOD,KEY,CMD[,PARAMS] across config.conf and all sourced files."""
        current_mode = "default"
        bindings: list[dict] = []

        for path, line in self._iter_lines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue

            lhs, rhs = stripped.split("=", 1)
            lhs = lhs.strip()
            rhs = rhs.strip()

            if lhs == "key_mode":
                current_mode = rhs or "default"
                continue

            if lhs.startswith("bind"):
                flags = lhs[4:]
                if all(ch in "lsrpcn" for ch in flags):
                    parts = [p.strip() for p in rhs.split(",", 3)]
                    bindings.append(
                        {
                            "mode": current_mode,
                            "lhs": lhs,
                            "flags": flags,
                            "mods": parts[0] if len(parts) > 0 else "",
                            "key": parts[1] if len(parts) > 1 else "",
                            "command": parts[2] if len(parts) > 2 else "",
                            "params": parts[3] if len(parts) > 3 else "",
                            "raw": stripped,
                            "source_file": path.name,
                        }
                    )

        return bindings

    def get_input_bindings(self, directive: str) -> list[dict]:
        """Parse mousebind, axisbind, gesturebind, or switchbind across all sourced files."""
        current_mode = "default"
        results: list[dict] = []

        for path, line in self._iter_lines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue

            lhs, rhs = stripped.split("=", 1)
            lhs = lhs.strip()
            rhs = rhs.strip()

            if lhs == "key_mode":
                current_mode = rhs or "default"
                continue

            if lhs == directive:
                results.append(
                    {
                        "mode": current_mode,
                        "lhs": lhs,
                        "rhs": rhs,
                        "raw": stripped,
                        "source_file": path.name,
                    }
                )

        return results

    def append_binding(self, mode: str, lhs: str, rhs: str) -> None:
        """Append a key/mouse/gesture binding into the sourced binds file (or main config)."""
        target = self._find_target_file(("bind", "key", "input"))

        last_mode = "default"
        if target.is_file():
            for line in target.read_text(encoding="utf-8").splitlines():
                s = line.strip()
                if s.startswith("key_mode="):
                    last_mode = s.split("=", 1)[1].strip() or "default"

        block = ""
        if mode != last_mode:
            block += f"key_mode={mode}\n"
        block += f"{lhs}={rhs}\n"
        self._append_raw(target, block)

    def remove_raw_line(self, exact_line: str) -> None:
        """Delete the first matching line across config.conf and all sourced files."""
        target_str = exact_line.strip()
        for path in self.get_source_files():
            if not path.is_file():
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            new_lines = [line for line in lines if line.strip() != target_str]
            if len(new_lines) != len(lines):
                path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
                return

    @staticmethod
    def _append_raw(path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = path.read_text(encoding="utf-8") if path.is_file() else ""
        prefix = "" if (not existing or existing.endswith("\n")) else "\n"
        path.write_text(f"{existing}{prefix}{text}", encoding="utf-8")
