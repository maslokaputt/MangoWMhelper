from pathlib import Path


class MangoConfig:
    """Read and write key-value, rule, and keybinding directives in mangoWM config files."""

    def __init__(self, config_path: Path | None = None):
        self.config_path = config_path or (Path.home() / ".config" / "mango" / "config.conf")

    def read_raw(self) -> str:
        if not self.config_path.is_file():
            return ""
        return self.config_path.read_text(encoding="utf-8")

    def write_raw(self, content: str) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(content, encoding="utf-8")

    def get_directives(self, key: str) -> list[str]:
        """Return all values matching `key=value` lines (ignoring comments)."""
        results = []
        for line in self.read_raw().splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if "=" in stripped:
                k, v = stripped.split("=", 1)
                if k.strip() == key:
                    results.append(v.strip())
        return results

    def get_input_bindings(self, directive: str) -> list[dict]:
            """Parse mousebind, axisbind, gesturebind, or switchbind lines with active key_mode."""
            current_mode = "default"
            results: list[dict] = []

            for line in self.read_raw().splitlines():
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
                        }
                    )

            return results

    def set_single_directive(self, key: str, value: str) -> None:
        """Update an existing `key=value` directive or append it if missing."""
        lines = self.read_raw().splitlines()
        updated = False
        new_lines = []

        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                k, _ = stripped.split("=", 1)
                if k.strip() == key:
                    new_lines.append(f"{key}={value}")
                    updated = True
                    continue
            new_lines.append(line)

        if not updated:
            new_lines.append(f"{key}={value}")

        self.write_raw("\n".join(new_lines) + "\n")

    def append_directive(self, key: str, value: str) -> None:
        raw = self.read_raw()
        prefix = "" if (not raw or raw.endswith("\n")) else "\n"
        self.write_raw(f"{raw}{prefix}{key}={value}\n")

    def remove_directive(self, key: str, value: str) -> None:
        target = f"{key}={value}"
        new_lines = [
            line for line in self.read_raw().splitlines()
            if line.strip() != target
        ]
        self.write_raw("\n".join(new_lines) + "\n")

    def get_bindings(self) -> list[dict]:
        """Parse bind[flags]=MOD,KEY,CMD[,PARAMS] entries along with active key_mode."""
        current_mode = "default"
        bindings: list[dict] = []

        for line in self.read_raw().splitlines():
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
                # Ensure lhs is strictly bind + valid flag chars (l, s, r, p, c, n)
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
                        }
                    )

        return bindings

    def append_binding(self, mode: str, lhs: str, rhs: str) -> None:
        """Append a keybinding, emitting `key_mode=<mode>` if needed."""
        raw = self.read_raw()
        last_mode = "default"
        for line in raw.splitlines():
            s = line.strip()
            if s.startswith("key_mode="):
                last_mode = s.split("=", 1)[1].strip() or "default"

        prefix = "" if (not raw or raw.endswith("\n")) else "\n"
        block = ""
        if mode != last_mode:
            block += f"key_mode={mode}\n"
        block += f"{lhs}={rhs}\n"
        self.write_raw(f"{raw}{prefix}{block}")

    def remove_raw_line(self, exact_line: str) -> None:
        new_lines = [
            line for line in self.read_raw().splitlines()
            if line.strip() != exact_line.strip()
        ]
        self.write_raw("\n".join(new_lines) + "\n")
