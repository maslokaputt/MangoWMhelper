import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


WAYBAR_SNIPPET = """{
  "modules-left": ["mango/workspaces", "mango/layout", "mango/window"],
  "modules-right": ["mango/language", "mango/keymode"],
  "mango/workspaces": {
    "format": "{icon}",
    "hide-empty": true,
    "on-click": "activate",
    "on-click-right": "toggle"
  }
}"""


class StatusBarPage(Gtk.Box):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.config = config
        self.ipc = ipc

        title = Gtk.Label(label="Status Bar Integration", xalign=0)
        title.add_css_class("header-title")
        self.append(title)

        exec_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        exec_card.add_css_class("card-box")

        sec_lbl = Gtk.Label(label="Autostart Bar in config.conf (exec_once)", xalign=0)
        sec_lbl.add_css_class("category-title")
        exec_card.append(sec_lbl)

        btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        add_mangobar = Gtk.Button(label="Add exec_once=mangobar")
        add_mangobar.connect("clicked", lambda _: self._add_exec("mangobar"))

        add_waybar = Gtk.Button(label="Add exec_once=waybar")
        add_waybar.connect("clicked", lambda _: self._add_exec("waybar"))

        self.status_lbl = Gtk.Label(label="", xalign=0)
        self.status_lbl.add_css_class("status-bar-label")

        btn_row.append(add_mangobar)
        btn_row.append(add_waybar)
        btn_row.append(self.status_lbl)
        exec_card.append(btn_row)
        self.append(exec_card)

        wb_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        wb_card.add_css_class("card-box")
        wb_card.set_vexpand(True)

        wb_lbl = Gtk.Label(label="Waybar Module Reference (config.jsonc)", xalign=0)
        wb_lbl.add_css_class("category-title")
        wb_card.append(wb_lbl)

        code_lbl = Gtk.Label(label=WAYBAR_SNIPPET, xalign=0, yalign=0)
        code_lbl.set_selectable(True)
        wb_card.append(code_lbl)
        self.append(wb_card)

    def _add_exec(self, binary: str) -> None:
        existing = self.config.get_directives("exec_once")
        if binary in existing:
            self.status_lbl.set_text(f"exec_once={binary} already exists.")
            return
        self.config.append_directive("exec_once", binary)
        self.status_lbl.set_text(f"Added exec_once={binary}")
