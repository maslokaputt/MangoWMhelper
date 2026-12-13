import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


MODIFIERS = ["SUPER", "CTRL", "ALT", "SHIFT"]

MOUSE_BUTTONS = [
    "btn_left",
    "btn_right",
    "btn_middle",
    "btn_side",
    "btn_extra",
    "btn_forward",
    "btn_back",
    "btn_task",
]

AXIS_DIRECTIONS = ["UP", "DOWN", "LEFT", "RIGHT"]

GESTURE_DIRECTIONS = ["up", "down", "left", "right", "inward", "outward"]
GESTURE_FINGERS = ["2", "3", "4"]

SWITCH_STATES = [
    "lid_on",
    "lid_off",
    "tablet_on",
    "tablet_off",
    "keypad_slide_on",
    "keypad_slide_off",
]

COMMON_COMMANDS = [
    "moveresize",
    "killclient",
    "togglefloating",
    "togglefullscreen",
    "togglemaximizescreen",
    "focusdir",
    "viewtoleft_have_client",
    "viewtoright_have_client",
    "viewprev_have_client",
    "viewnext_have_client",
    "viewtoleft",
    "viewtoright",
    "enterworkspaceoverview",
    "leaveworkspaceoverview",
    "toggleworkspaceoverview",
    "toggleoverview",
    "spawn",
    "setlayout",
    "switch_layout",
]


class MouseGesturesPage(Gtk.Box):
    """Interactive manager for mousebind, axisbind, gesturebind, and switchbind."""

    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.config = config
        self.ipc = ipc

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        title = Gtk.Label(label="Mouse, Scroll, Gestures & Switches", xalign=0)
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

        self.sub_stack.add_titled(self._build_mouse_tab(), "mousebind", "Mouse Buttons")
        self.sub_stack.add_titled(self._build_axis_tab(), "axisbind", "Scroll Wheel")
        self.sub_stack.add_titled(self._build_gesture_tab(), "gesturebind", "Touchpad Gestures")
        self.sub_stack.add_titled(self._build_switch_tab(), "switchbind", "Hardware Switches")

        self.append(self.sub_stack)

    # -------------------------------------------------------------------------
    # TAB 1: mousebind
    # -------------------------------------------------------------------------
    def _build_mouse_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("card-box")

        c_title = Gtk.Label(label="Add mousebind (MODIFIERS,BUTTON,COMMAND[,PARAMS])", xalign=0)
        c_title.add_css_class("category-title")
        card.append(c_title)

        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.mouse_mode = Gtk.Entry(placeholder_text="key_mode")
        self.mouse_mode.set_text("default")
        self.mouse_mode.set_width_chars(12)

        self.mouse_mods = self._make_mod_checks(default_super=True)
        for chk in self.mouse_mods.values():
            row1.append(chk)

        self.mouse_btn_dd = Gtk.DropDown.new_from_strings(MOUSE_BUTTONS)
        self.mouse_custom_btn = Gtk.Entry(placeholder_text="or code:273")
        self.mouse_custom_btn.set_width_chars(14)

        row1.insert_child_after(self.mouse_mode, None)
        row1.append(self.mouse_btn_dd)
        row1.append(self.mouse_custom_btn)
        card.append(row1)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.mouse_cmd = Gtk.Entry(placeholder_text="command (e.g. moveresize, killclient)")
        self.mouse_cmd.set_text("moveresize")
        self.mouse_cmd.set_hexpand(True)

        self.mouse_params = Gtk.Entry(placeholder_text="params (e.g. curmove, curresize)")
        self.mouse_params.set_hexpand(True)

        add_btn = Gtk.Button(label="Add mousebind")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_mouse)

        row2.append(self.mouse_cmd)
        row2.append(self.mouse_params)
        row2.append(add_btn)
        card.append(row2)
        root.append(card)

        self.mouse_list = self._make_list_card("Configured mousebind Entries", root)
        self._refresh_list("mousebind", self.mouse_list)

        scroll.set_child(root)
        return scroll

    def _on_add_mouse(self, _btn: Gtk.Button) -> None:
        mode = self.mouse_mode.get_text().strip() or "default"
        mods = self._collect_mods(self.mouse_mods)

        custom_btn = self.mouse_custom_btn.get_text().strip()
        if custom_btn:
            button = custom_btn
        else:
            item = self.mouse_btn_dd.get_selected_item()
            button = item.get_string() if item else "btn_left"

        cmd = self.mouse_cmd.get_text().strip()
        params = self.mouse_params.get_text().strip()
        if not cmd:
            return

        rhs = f"{mods},{button},{cmd},{params}" if params else f"{mods},{button},{cmd}"
        self.config.append_binding(mode, "mousebind", rhs)
        self.mouse_custom_btn.set_text("")
        self.mouse_params.set_text("")
        self._refresh_list("mousebind", self.mouse_list)

    # -------------------------------------------------------------------------
    # TAB 2: axisbind
    # -------------------------------------------------------------------------
    def _build_axis_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        # Timeout option card
        opt_card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        opt_card.add_css_class("card-box")

        opt_lbl = Gtk.Label(label="axis_bind_apply_timeout (ms throttle between wheel triggers):", xalign=0)
        opt_lbl.set_hexpand(True)

        existing_timeout = self.config.get_directives("axis_bind_apply_timeout")
        cur_timeout = float(existing_timeout[-1]) if existing_timeout else 100.0
        adj = Gtk.Adjustment(value=cur_timeout, lower=0, upper=5000, step_increment=10, page_increment=50)
        self.axis_timeout_spin = Gtk.SpinButton(adjustment=adj, climb_rate=1, digits=0)

        save_opt_btn = Gtk.Button(label="Save Timeout")
        save_opt_btn.connect(
            "clicked",
            lambda _: self.config.set_single_directive(
                "axis_bind_apply_timeout", str(int(self.axis_timeout_spin.get_value()))
            ),
        )

        opt_card.append(opt_lbl)
        opt_card.append(self.axis_timeout_spin)
        opt_card.append(save_opt_btn)
        root.append(opt_card)

        # Builder card
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("card-box")

        c_title = Gtk.Label(label="Add axisbind (MODIFIERS,DIRECTION,COMMAND[,PARAMS])", xalign=0)
        c_title.add_css_class("category-title")
        card.append(c_title)

        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.axis_mode = Gtk.Entry(placeholder_text="key_mode")
        self.axis_mode.set_text("default")
        self.axis_mode.set_width_chars(12)
        row1.append(self.axis_mode)

        self.axis_mods = self._make_mod_checks(default_super=True)
        for chk in self.axis_mods.values():
            row1.append(chk)

        self.axis_dir_dd = Gtk.DropDown.new_from_strings(AXIS_DIRECTIONS)
        row1.append(Gtk.Label(label="Direction:"))
        row1.append(self.axis_dir_dd)
        card.append(row1)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.axis_cmd = Gtk.Entry(placeholder_text="command (e.g. viewtoleft_have_client)")
        self.axis_cmd.set_hexpand(True)

        self.axis_params = Gtk.Entry(placeholder_text="params (optional)")
        self.axis_params.set_hexpand(True)

        add_btn = Gtk.Button(label="Add axisbind")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_axis)

        row2.append(self.axis_cmd)
        row2.append(self.axis_params)
        row2.append(add_btn)
        card.append(row2)
        root.append(card)

        self.axis_list = self._make_list_card("Configured axisbind Entries", root)
        self._refresh_list("axisbind", self.axis_list)

        scroll.set_child(root)
        return scroll

    def _on_add_axis(self, _btn: Gtk.Button) -> None:
        mode = self.axis_mode.get_text().strip() or "default"
        mods = self._collect_mods(self.axis_mods)
        dir_item = self.axis_dir_dd.get_selected_item()
        direction = dir_item.get_string() if dir_item else "UP"
        cmd = self.axis_cmd.get_text().strip()
        params = self.axis_params.get_text().strip()
        if not cmd:
            return

        rhs = f"{mods},{direction},{cmd},{params}" if params else f"{mods},{direction},{cmd}"
        self.config.append_binding(mode, "axisbind", rhs)
        self.axis_cmd.set_text("")
        self.axis_params.set_text("")
        self._refresh_list("axisbind", self.axis_list)

    # -------------------------------------------------------------------------
    # TAB 3: gesturebind
    # -------------------------------------------------------------------------
    def _build_gesture_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        # gesture_live toggle card
        live_card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        live_card.add_css_class("card-box")

        live_lbl = Gtk.Label(
            label="gesture_live (Show real-time drag preview while swiping/pinching):",
            xalign=0,
        )
        live_lbl.set_hexpand(True)

        existing_live = self.config.get_directives("gesture_live")
        is_live = (existing_live[-1] if existing_live else "1") in ("1", "true")

        self.gesture_live_switch = Gtk.Switch()
        self.gesture_live_switch.set_valign(Gtk.Align.CENTER)
        self.gesture_live_switch.set_active(is_live)
        self.gesture_live_switch.connect(
            "notify::active",
            lambda sw, _pspec: self.config.set_single_directive(
                "gesture_live", "1" if sw.get_active() else "0"
            ),
        )

        live_card.append(live_lbl)
        live_card.append(self.gesture_live_switch)
        root.append(live_card)

        # Builder card
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("card-box")

        c_title = Gtk.Label(label="Add gesturebind (MODIFIERS,DIRECTION,FINGERS,COMMAND[,PARAMS])", xalign=0)
        c_title.add_css_class("category-title")
        card.append(c_title)

        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.gest_mode = Gtk.Entry(placeholder_text="key_mode")
        self.gest_mode.set_text("default")
        self.gest_mode.set_width_chars(12)
        row1.append(self.gest_mode)

        self.gest_mods = self._make_mod_checks(default_super=False)
        for chk in self.gest_mods.values():
            row1.append(chk)

        self.gest_dir_dd = Gtk.DropDown.new_from_strings(GESTURE_DIRECTIONS)
        self.gest_fingers_dd = Gtk.DropDown.new_from_strings(GESTURE_FINGERS)
        self.gest_fingers_dd.set_selected(2)  # Default 4 fingers

        row1.append(Gtk.Label(label="Dir:"))
        row1.append(self.gest_dir_dd)
        row1.append(Gtk.Label(label="Fingers:"))
        row1.append(self.gest_fingers_dd)
        card.append(row1)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.gest_cmd = Gtk.Entry(placeholder_text="command (e.g. enterworkspaceoverview, focusdir)")
        self.gest_cmd.set_hexpand(True)

        self.gest_params = Gtk.Entry(placeholder_text="params (e.g. all, left, right)")
        self.gest_params.set_hexpand(True)

        add_btn = Gtk.Button(label="Add gesturebind")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_gesture)

        row2.append(self.gest_cmd)
        row2.append(self.gest_params)
        row2.append(add_btn)
        card.append(row2)
        root.append(card)

        self.gesture_list = self._make_list_card("Configured gesturebind Entries", root)
        self._refresh_list("gesturebind", self.gesture_list)

        scroll.set_child(root)
        return scroll

    def _on_add_gesture(self, _btn: Gtk.Button) -> None:
        mode = self.gest_mode.get_text().strip() or "default"
        mods = self._collect_mods(self.gest_mods, none_lower=True)

        dir_item = self.gest_dir_dd.get_selected_item()
        direction = dir_item.get_string() if dir_item else "up"

        fin_item = self.gest_fingers_dd.get_selected_item()
        fingers = fin_item.get_string() if fin_item else "4"

        cmd = self.gest_cmd.get_text().strip()
        params = self.gest_params.get_text().strip()
        if not cmd:
            return

        rhs = f"{mods},{direction},{fingers},{cmd},{params}" if params else f"{mods},{direction},{fingers},{cmd}"
        self.config.append_binding(mode, "gesturebind", rhs)
        self.gest_cmd.set_text("")
        self.gest_params.set_text("")
        self._refresh_list("gesturebind", self.gesture_list)

    # -------------------------------------------------------------------------
    # TAB 4: switchbind
    # -------------------------------------------------------------------------
    def _build_switch_tab(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.add_css_class("card-box")

        c_title = Gtk.Label(label="Add switchbind (SWITCH_STATE,COMMAND[,PARAMETERS])", xalign=0)
        c_title.add_css_class("category-title")
        card.append(c_title)

        note = Gtk.Label(
            label="Tip: For lid_on/lid_off actions, set HandleLidSwitch=ignore in /etc/systemd/logind.conf.",
            xalign=0,
            wrap=True,
        )
        note.add_css_class("status-bar-label")
        card.append(note)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.switch_mode = Gtk.Entry(placeholder_text="key_mode")
        self.switch_mode.set_text("default")
        self.switch_mode.set_width_chars(12)

        self.switch_state_dd = Gtk.DropDown.new_from_strings(SWITCH_STATES)

        self.switch_cmd = Gtk.Entry(placeholder_text="command (e.g. spawn)")
        self.switch_cmd.set_text("spawn")
        self.switch_cmd.set_hexpand(True)

        self.switch_params = Gtk.Entry(placeholder_text="params (e.g. swaylock -f -c 000000)")
        self.switch_params.set_hexpand(True)

        add_btn = Gtk.Button(label="Add switchbind")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_switch)

        row.append(self.switch_mode)
        row.append(self.switch_state_dd)
        row.append(self.switch_cmd)
        row.append(self.switch_params)
        row.append(add_btn)
        card.append(row)
        root.append(card)

        self.switch_list = self._make_list_card("Configured switchbind Entries", root)
        self._refresh_list("switchbind", self.switch_list)

        scroll.set_child(root)
        return scroll

    def _on_add_switch(self, _btn: Gtk.Button) -> None:
        mode = self.switch_mode.get_text().strip() or "default"
        st_item = self.switch_state_dd.get_selected_item()
        state = st_item.get_string() if st_item else "lid_on"

        cmd = self.switch_cmd.get_text().strip()
        params = self.switch_params.get_text().strip()
        if not cmd:
            return

        rhs = f"{state},{cmd},{params}" if params else f"{state},{cmd}"
        self.config.append_binding(mode, "switchbind", rhs)
        self.switch_params.set_text("")
        self._refresh_list("switchbind", self.switch_list)

    # -------------------------------------------------------------------------
    # Shared helpers
    # -------------------------------------------------------------------------
    @staticmethod
    def _make_mod_checks(default_super: bool = True) -> dict[str, Gtk.CheckButton]:
        checks: dict[str, Gtk.CheckButton] = {}
        for mod in MODIFIERS:
            chk = Gtk.CheckButton(label=mod)
            if mod == "SUPER" and default_super:
                chk.set_active(True)
            checks[mod] = chk
        return checks

    @staticmethod
    def _collect_mods(checks: dict[str, Gtk.CheckButton], none_lower: bool = False) -> str:
        active = [m for m, chk in checks.items() if chk.get_active()]
        if active:
            return "+".join(active)
        return "none" if none_lower else "NONE"

    @staticmethod
    def _make_list_card(header_text: str, parent: Gtk.Box) -> Gtk.Box:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card.add_css_class("card-box")
        lbl = Gtk.Label(label=header_text, xalign=0)
        lbl.add_css_class("category-title")
        card.append(lbl)

        list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        card.append(list_box)
        parent.append(card)
        return list_box

    def _refresh_list(self, directive: str, container: Gtk.Box) -> None:
        while child := container.get_first_child():
            container.remove(child)

        entries = self.config.get_input_bindings(directive)
        if not entries:
            container.append(Gtk.Label(label=f"No {directive} entries found in config.", xalign=0))
            return

        for item in entries:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

            mode_badge = Gtk.Label(label=f"[{item['mode']}]")
            mode_badge.add_css_class("category-title")

            raw_lbl = Gtk.Label(label=item["raw"], xalign=0, wrap=True)
            raw_lbl.set_hexpand(True)
            raw_lbl.set_selectable(True)

            del_btn = Gtk.Button(label="Delete")
            del_btn.connect("clicked", self._on_delete_entry, directive, item["raw"], container)

            row.append(mode_badge)
            row.append(raw_lbl)
            row.append(del_btn)
            container.append(row)

    def _on_delete_entry(
        self,
        _btn: Gtk.Button,
        directive: str,
        raw_line: str,
        container: Gtk.Box,
    ) -> None:
        self.config.remove_raw_line(raw_line)
        self._refresh_list(directive, container)
