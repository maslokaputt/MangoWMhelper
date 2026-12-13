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
