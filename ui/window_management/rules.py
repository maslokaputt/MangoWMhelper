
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

        refresh_btn = Gtk.Button(label="Refresh Clients")
        refresh_btn.connect("clicked", lambda _: self.refresh_clients())

        header.append(title)
        header.append(refresh_btn)
        self.append(header)

        # Live clients picker
        live_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        live_card.add_css_class("card-box")

        card_title = Gtk.Label(label="Active Clients (Click to autofill rule)", xalign=0)
        card_title.add_css_class("category-title")
        live_card.append(card_title)

        self.clients_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        live_card.append(self.clients_box)
        self.append(live_card)

        # Rule builder form
        form_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        form_card.add_css_class("card-box")

        form_title = Gtk.Label(label="Add New window_rule", xalign=0)
        form_title.add_css_class("category-title")
        form_card.append(form_title)

        form_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        self.appid_entry = Gtk.Entry(placeholder_text="appid:zen")
        self.appid_entry.set_hexpand(True)

        self.rule_entry = Gtk.Entry(placeholder_text="isfloating:1,width:1000,height:700")
        self.rule_entry.set_hexpand(True)

        add_btn = Gtk.Button(label="Add Rule")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_rule)

        form_row.append(self.appid_entry)
        form_row.append(self.rule_entry)
        form_row.append(add_btn)
        form_card.append(form_row)
        self.append(form_card)

        # Existing rules list
        rules_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        rules_card.add_css_class("card-box")
        rules_card.set_vexpand(True)

        rules_title = Gtk.Label(label="Configured Rules", xalign=0)
        rules_title.add_css_class("category-title")
        rules_card.append(rules_title)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        self.rules_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        scroll.set_child(self.rules_list)
        rules_card.append(scroll)
        self.append(rules_card)

        self.refresh_clients()
        self.refresh_rules()
        self.ipc.watch_async("all-clients", lambda _: self.refresh_clients())

    def refresh_clients(self) -> None:
        while child := self.clients_box.get_first_child():
            self.clients_box.remove(child)

        clients = self.ipc.get_clients_data()
        if not clients:
            self.clients_box.append(Gtk.Label(label="No active clients reported by IPC.", xalign=0))
            return

        for client in clients:
            cid = client.get("id", "?")
            appid = client.get("appid") or client.get("app_id") or "unknown"
            win_title = client.get("title", "")

            btn = Gtk.Button()
            lbl = Gtk.Label(label=f"[{cid}]  {appid}  —  {win_title}", xalign=0)
            lbl.set_ellipsize(3)
            btn.set_child(lbl)
            btn.connect("clicked", lambda _b, a=appid: self.appid_entry.set_text(f"appid:{a}"))
            self.clients_box.append(btn)

    def refresh_rules(self) -> None:
        while child := self.rules_list.get_first_child():
            self.rules_list.remove(child)

        rules = self.config.get_directives("window_rule")
        if not rules:
            self.rules_list.append(Gtk.Label(label="No window_rule entries found.", xalign=0))
            return

        for rule in rules:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            lbl = Gtk.Label(label=f"window_rule={rule}", xalign=0)
            lbl.set_hexpand(True)
            lbl.set_selectable(True)

            del_btn = Gtk.Button(label="Delete")
            del_btn.connect("clicked", self._on_delete_rule, rule)

            row.append(lbl)
            row.append(del_btn)
            self.rules_list.append(row)

    def _on_add_rule(self, _button: Gtk.Button) -> None:
        match_part = self.appid_entry.get_text().strip()
        action_part = self.rule_entry.get_text().strip()
        if not match_part or not action_part:
            return

        directive_val = f"{action_part},{match_part}"
        self.config.append_directive("window_rule", directive_val)
        self.rule_entry.set_text("")
        self.refresh_rules()

    def _on_delete_rule(self, _button: Gtk.Button, rule_value: str) -> None:
        self.config.remove_directive("window_rule", rule_value)
        self.refresh_rules()
