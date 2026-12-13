import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


class RulesPage(Gtk.Box):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.config = config
        self.ipc = ipc

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        title = Gtk.Label(label="Window Rules", xalign=0)
        title.add_css_class("header-title")
        title.set_hexpand(True)

        refresh_btn = Gtk.Button(label="Refresh Live Clients")
        refresh_btn.connect("clicked", lambda _: self.refresh_clients())

        header.append(title)
        header.append(refresh_btn)
        self.append(header)

        live_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        live_card.add_css_class("card-box")

        card_title = Gtk.Label(label="Active Clients (Live IPC)", xalign=0)
        card_title.add_css_class("category-title")
        live_card.append(card_title)

        self.clients_label = Gtk.Label(xalign=0, wrap=True)
        self.clients_label.set_selectable(True)
        live_card.append(self.clients_label)
        self.append(live_card)

        rules_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        rules_card.add_css_class("card-box")

        rules_title = Gtk.Label(label="Configured windowrule Directives", xalign=0)
        rules_title.add_css_class("category-title")
        rules_card.append(rules_title)

        self.rules_label = Gtk.Label(xalign=0, wrap=True)
        self.rules_label.set_selectable(True)
        rules_card.append(self.rules_label)
        self.append(rules_card)

        self.refresh_clients()
        self.refresh_rules()

        self.ipc.watch_async("all-clients", lambda _: self.refresh_clients())

    def refresh_clients(self) -> None:
        raw = self.ipc.get_clients()
        self.clients_label.set_text(raw or "No active clients detected.")

    def refresh_rules(self) -> None:
        rules = self.config.get_directives("windowrule")
        self.rules_label.set_text("\n".join(rules) if rules else "No windowrule entries found in config.")
