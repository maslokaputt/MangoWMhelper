from pathlib import Path


class MangoConfig:
    """Read and write key-value and rule directives in mangoWM config files."""

    def __init__(self, config_path: Path | None = None):
        self.config_path = config_path or (Path.home() / ".config" / "mango" / "config.conf")

    def read_raw(self) -> str:
        if not self.config_path.is_file():
            return ""
        return self.config_path.read_text(encoding="utf-8")

    def write_raw(self, content: str) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(content, encoding="utf-8")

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
