import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


class RulesPage(Gtk.Box):
    """Interactive rule builder for window_rule, tag_rule, and layer_rule directives."""

    WINDOW_FLAGS = [
        "is_floating",
        "is_fullscreen",
        "is_maximized",
        "is_global",
        "is_overlay",
        "is_open_silent",
        "stay_focused",
        "no_blur",
        "no_border",
        "no_shadow",
        "no_radius",
        "no_animation",
        "force_tearing",
        "is_named_scratchpad",
        "is_term",
        "no_swallow",
    ]

    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.config = config
        self.ipc = ipc

        # Top header with sub-view switcher
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        title = Gtk.Label(label="Rules Manager", xalign=0)
        title.add_css_class("header-title")
        title.set_hexpand(True)

        self.sub_stack = Gtk.Stack()
        self.sub_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.sub_stack.set_vexpand(True)

        switcher = Gtk.StackSwitcher()
        switcher.set_stack(self.sub_stack)

        header.append(title)
        header.append(switcher)
        self.append(header)

        self.sub_stack.add_titled(self._build_window_rules_tab(), "window_rule", "Window Rules")
        self.sub_stack.add_titled(self._build_tag_rules_tab(), "tag_rule", "Tag Rules")
        self.sub_stack.add_titled(self._build_layer_rules_tab(), "layer_rule", "Layer Rules")

        self.append(self.sub_stack)

    # -------------------------------------------------------------------------
    # TAB 1: window_rule
    # -------------------------------------------------------------------------
    def _build_window_rules_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        # Live clients picker
        live_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        live_card.add_css_class("card-box")

        live_hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        live_lbl = Gtk.Label(label="Live Clients (Click to autofill app_id & title)", xalign=0)
        live_lbl.add_css_class("category-title")
        live_lbl.set_hexpand(True)

        refresh_btn = Gtk.Button(label="Refresh")
        refresh_btn.connect("clicked", lambda _: self._refresh_clients())

        live_hdr.append(live_lbl)
        live_hdr.append(refresh_btn)
        live_card.append(live_hdr)

        self.clients_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        live_card.append(self.clients_box)
        root.append(live_card)

        # Rule builder card
        builder_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        builder_card.add_css_class("card-box")

        b_title = Gtk.Label(label="Create window_rule", xalign=0)
        b_title.add_css_class("category-title")
        builder_card.append(b_title)

        # Matchers row
        match_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.win_appid = Gtk.Entry(placeholder_text="app_id (regex, e.g. zen)")
        self.win_appid.set_hexpand(True)
        self.win_title = Gtk.Entry(placeholder_text="title (optional regex)")
        self.win_title.set_hexpand(True)
        match_row.append(self.win_appid)
        match_row.append(self.win_title)
        builder_card.append(match_row)

        # Geometry & placement row
        geom_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.win_width = Gtk.Entry(placeholder_text="width (px or 0.1-1.0)")
        self.win_height = Gtk.Entry(placeholder_text="height (px or 0.1-1.0)")
        self.win_tags = Gtk.Entry(placeholder_text="tags (e.g. 1 or 1|3)")
        self.win_monitor = Gtk.Entry(placeholder_text="monitor (e.g. DP-1)")
        for entry in (self.win_width, self.win_height, self.win_tags, self.win_monitor):
            entry.set_hexpand(True)
            geom_row.append(entry)
        builder_card.append(geom_row)

        # Boolean flags grid
        flags_grid = Gtk.Grid(column_spacing=12, row_spacing=6, column_homogeneous=True)
        self.win_flag_checks: dict[str, Gtk.CheckButton] = {}
        cols = 4
        for idx, flag in enumerate(self.WINDOW_FLAGS):
            chk = Gtk.CheckButton(label=flag)
            self.win_flag_checks[flag] = chk
            flags_grid.attach(chk, idx % cols, idx // cols, 1, 1)
        builder_card.append(flags_grid)

        # Extra raw key:val pairs + Add button
        bottom_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.win_extra = Gtk.Entry(
            placeholder_text="extra params (e.g. offset_x:20,offset_y:-30,focused_opacity:0.9,animation_type_open:zoom)"
        )
        self.win_extra.set_hexpand(True)

        add_btn = Gtk.Button(label="Add window_rule")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_window_rule)

        bottom_row.append(self.win_extra)
        bottom_row.append(add_btn)
        builder_card.append(bottom_row)
        root.append(builder_card)

        # Existing window_rule list
        list_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        list_card.add_css_class("card-box")
        l_title = Gtk.Label(label="Configured window_rule Entries", xalign=0)
        l_title.add_css_class("category-title")
        list_card.append(l_title)

        self.win_rules_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        list_card.append(self.win_rules_list)
        root.append(list_card)

        self._refresh_clients()
        self._refresh_rule_list("window_rule", self.win_rules_list)
        self.ipc.watch_async("all-clients", lambda _: self._refresh_clients())

        scroll.set_child(root)
        return scroll

    def _refresh_clients(self) -> None:
        while child := self.clients_box.get_first_child():
            self.clients_box.remove(child)

        clients = self.ipc.get_clients_data()
        if not clients:
            self.clients_box.append(Gtk.Label(label="No active clients reported by IPC.", xalign=0))
            return

        for client in clients:
            cid = client.get("id", "?")
            appid = client.get("appid") or client.get("app_id") or ""
            win_title = client.get("title", "")

            btn = Gtk.Button()
            lbl = Gtk.Label(label=f"[{cid}]  {appid or 'no-appid'}  —  {win_title}", xalign=0)
            lbl.set_ellipsize(3)
            btn.set_child(lbl)
            btn.connect("clicked", self._autofill_client, appid, win_title)
            self.clients_box.append(btn)

    def _autofill_client(self, _btn: Gtk.Button, appid: str, title: str) -> None:
        self.win_appid.set_text(appid)
        self.win_title.set_text(title)

    def _on_add_window_rule(self, _btn: Gtk.Button) -> None:
        parts: list[str] = []

        for flag, chk in self.win_flag_checks.items():
            if chk.get_active():
                parts.append(f"{flag}:1")

        optional_fields = [
            ("width", self.win_width.get_text().strip()),
            ("height", self.win_height.get_text().strip()),
            ("tags", self.win_tags.get_text().strip()),
            ("monitor", self.win_monitor.get_text().strip()),
        ]
        for key, val in optional_fields:
            if val:
                parts.append(f"{key}:{val}")

        extra = self.win_extra.get_text().strip().strip(",")
        if extra:
            parts.append(extra)

        appid = self.win_appid.get_text().strip()
        title = self.win_title.get_text().strip()
        if appid:
            parts.append(f"app_id:{appid}")
        if title:
            parts.append(f"title:{title}")

        if not parts:
            return

        self.config.append_directive("window_rule", ",".join(parts))

        for chk in self.win_flag_checks.values():
            chk.set_active(False)
        self.win_extra.set_text("")
        self._refresh_rule_list("window_rule", self.win_rules_list)

    # -------------------------------------------------------------------------
    # TAB 2: tag_rule
    # -------------------------------------------------------------------------
    def _build_tag_rules_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("card-box")

        c_title = Gtk.Label(label="Create tag_rule", xalign=0)
        c_title.add_css_class("category-title")
        card.append(c_title)

        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.tag_id = Gtk.Entry(placeholder_text="id (0-9 or * for all tags)")
        self.tag_id.set_text("*")

        self.tag_monitor = Gtk.Entry(placeholder_text="monitor_name (optional, e.g. DP-1)")

        layout_names = [l.get("name", "") for l in self.ipc.get_layouts_data() if l.get("name")]
        self.tag_layout = Gtk.DropDown.new_from_strings(["(keep default)", *layout_names])

        for widget in (self.tag_id, self.tag_monitor, self.tag_layout):
            widget.set_hexpand(True)
            row1.append(widget)
        card.append(row1)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.tag_no_hide = Gtk.CheckButton(label="no_hide:1")
        self.tag_floating = Gtk.CheckButton(label="open_as_floating:1")
        self.tag_no_border = Gtk.CheckButton(label="no_render_border:1")
        row2.append(self.tag_no_hide)
        row2.append(self.tag_floating)
        row2.append(self.tag_no_border)
        card.append(row2)

        row3 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.tag_extra = Gtk.Entry(
            placeholder_text="extra params (e.g. master_count:2,master_factor:0.6,scroller_default_proportion:0.9)"
        )
        self.tag_extra.set_hexpand(True)

        add_btn = Gtk.Button(label="Add tag_rule")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_tag_rule)

        row3.append(self.tag_extra)
        row3.append(add_btn)
        card.append(row3)
        root.append(card)

        list_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        list_card.add_css_class("card-box")
        l_title = Gtk.Label(label="Configured tag_rule Entries", xalign=0)
        l_title.add_css_class("category-title")
        list_card.append(l_title)

        self.tag_rules_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        list_card.append(self.tag_rules_list)
        root.append(list_card)

        self._refresh_rule_list("tag_rule", self.tag_rules_list)
        scroll.set_child(root)
        return scroll

    def _on_add_tag_rule(self, _btn: Gtk.Button) -> None:
        tid = self.tag_id.get_text().strip() or "*"
        parts = [f"id:{tid}"]

        mon = self.tag_monitor.get_text().strip()
        if mon:
            parts.append(f"monitor_name:{mon}")

        selected_item = self.tag_layout.get_selected_item()
        if selected_item:
            layout_str = selected_item.get_string()
            if layout_str and layout_str != "(keep default)":
                parts.append(f"layout_name:{layout_str}")

        if self.tag_no_hide.get_active():
            parts.append("no_hide:1")
        if self.tag_floating.get_active():
            parts.append("open_as_floating:1")
        if self.tag_no_border.get_active():
            parts.append("no_render_border:1")

        extra = self.tag_extra.get_text().strip().strip(",")
        if extra:
            parts.append(extra)

        self.config.append_directive("tag_rule", ",".join(parts))
        self.tag_extra.set_text("")
        self._refresh_rule_list("tag_rule", self.tag_rules_list)

    # -------------------------------------------------------------------------
    # TAB 3: layer_rule
    # -------------------------------------------------------------------------
    def _build_layer_rules_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        # Live layers box
        live_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        live_card.add_css_class("card-box")

        live_hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        live_lbl = Gtk.Label(label="Active Layer Surfaces (Click to autofill layer_name)", xalign=0)
        live_lbl.add_css_class("category-title")
        live_lbl.set_hexpand(True)

        refresh_btn = Gtk.Button(label="Refresh Layers")
        refresh_btn.connect("clicked", lambda _: self._refresh_layers())

        live_hdr.append(live_lbl)
        live_hdr.append(refresh_btn)
        live_card.append(live_hdr)

        self.layers_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        live_card.append(self.layers_box)
        root.append(live_card)

        # Builder card
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("card-box")

        c_title = Gtk.Label(label="Create layer_rule", xalign=0)
        c_title.add_css_class("category-title")
        card.append(c_title)

        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.layer_name = Gtk.Entry(placeholder_text="layer_name (regex, e.g. rofi, waybar, selection)")
        self.layer_name.set_hexpand(True)

        anim_options = ["(default)", "slide", "zoom", "fade", "none"]
        self.layer_anim_open = Gtk.DropDown.new_from_strings(anim_options)
        self.layer_anim_close = Gtk.DropDown.new_from_strings(anim_options)

        row1.append(self.layer_name)
        row1.append(Gtk.Label(label="Open:"))
        row1.append(self.layer_anim_open)
        row1.append(Gtk.Label(label="Close:"))
        row1.append(self.layer_anim_close)
        card.append(row1)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.layer_no_blur = Gtk.CheckButton(label="no_blur:1")
        self.layer_no_anim = Gtk.CheckButton(label="no_animation:1")
        self.layer_no_shadow = Gtk.CheckButton(label="no_shadow:1")
        self.layer_shield = Gtk.CheckButton(label="shield_when_capture:1")
        for chk in (self.layer_no_blur, self.layer_no_anim, self.layer_no_shadow, self.layer_shield):
            row2.append(chk)

        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        row2.append(spacer)

        add_btn = Gtk.Button(label="Add layer_rule")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_layer_rule)
        row2.append(add_btn)
        card.append(row2)
        root.append(card)

        list_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        list_card.add_css_class("card-box")
        l_title = Gtk.Label(label="Configured layer_rule Entries", xalign=0)
        l_title.add_css_class("category-title")
        list_card.append(l_title)

        self.layer_rules_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        list_card.append(self.layer_rules_list)
        root.append(list_card)

        self._refresh_layers()
        self._refresh_rule_list("layer_rule", self.layer_rules_list)
        scroll.set_child(root)
        return scroll

    def _refresh_layers(self) -> None:
        while child := self.layers_box.get_first_child():
            self.layers_box.remove(child)

        layers = self.ipc.get_layers_data()
        if not layers:
            raw_fallback = self.ipc.get_layers()
            self.layers_box.append(Gtk.Label(label=raw_fallback or "No active layers.", xalign=0))
            return

        for layer in layers:
            namespace = layer.get("namespace") or layer.get("name") or str(layer)
            btn = Gtk.Button(label=namespace)
            btn.connect("clicked", lambda _b, ns=namespace: self.layer_name.set_text(ns))
            self.layers_box.append(btn)

    def _on_add_layer_rule(self, _btn: Gtk.Button) -> None:
        lname = self.layer_name.get_text().strip()
        if not lname:
            return

        parts: list[str] = []

        open_item = self.layer_anim_open.get_selected_item()
        if open_item and open_item.get_string() != "(default)":
            parts.append(f"animation_type_open:{open_item.get_string()}")

        close_item = self.layer_anim_close.get_selected_item()
        if close_item and close_item.get_string() != "(default)":
            parts.append(f"animation_type_close:{close_item.get_string()}")

        if self.layer_no_blur.get_active():
            parts.append("no_blur:1")
        if self.layer_no_anim.get_active():
            parts.append("no_animation:1")
        if self.layer_no_shadow.get_active():
            parts.append("no_shadow:1")
        if self.layer_shield.get_active():
            parts.append("shield_when_capture:1")

        parts.append(f"layer_name:{lname}")

        self.config.append_directive("layer_rule", ",".join(parts))
        self.layer_name.set_text("")
        self._refresh_rule_list("layer_rule", self.layer_rules_list)

    # -------------------------------------------------------------------------
    # Shared rule list renderer
    # -------------------------------------------------------------------------
    def _refresh_rule_list(self, directive: str, container: Gtk.Box) -> None:
        while child := container.get_first_child():
            container.remove(child)

        entries = self.config.get_directives(directive)
        if not entries:
            container.append(Gtk.Label(label=f"No {directive} entries found in config.", xalign=0))
            return

        for val in entries:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            lbl = Gtk.Label(label=f"{directive}={val}", xalign=0, wrap=True)
            lbl.set_hexpand(True)
            lbl.set_selectable(True)

            del_btn = Gtk.Button(label="Delete")
            del_btn.connect("clicked", self._on_delete_rule, directive, val, container)

            row.append(lbl)
            row.append(del_btn)
            container.append(row)

    def _on_delete_rule(
        self,
        _btn: Gtk.Button,
        directive: str,
        val: str,
        container: Gtk.Box,
    ) -> None:
        self.config.remove_directive(directive, val)
        self._refresh_rule_list(directive, container)
