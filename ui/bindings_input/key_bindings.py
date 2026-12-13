import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


DISPATCHERS: list[tuple[str, str, str]] = [
    # System & Execution
    ("spawn", "cmd", "Execute an external command (e.g. foot, rofi -show drun)"),
    ("spawn_shell", "cmd", "Execute shell command (supports pipes |)"),
    ("spawn_on_empty", "cmd,tagmask", "Open command on an empty tag"),
    ("reload_config", "-", "Hot-reload mangoWM configuration"),
    ("load_config_file", "path", "Load configuration from specified file"),
    ("setkeymode", "mode", "Switch active key_mode (e.g. default, resize)"),
    ("switch_keyboard_layout", "[index]", "Cycle or select XKB keyboard layout"),
    ("setoption", "key,value", "Set config option temporarily at runtime"),
    ("quit", "-", "Exit mangoWM compositor"),
    # Window Management
    ("killclient", "[force]", "Close focused window (optional: force for SIGKILL)"),
    ("smartkillclient", "-", "Remove from current tag if multi-tagged, else close"),
    ("togglefloating", "-", "Toggle floating state for focused window"),
    ("toggle_all_floating", "-", "Toggle floating state for all visible windows"),
    ("togglefullscreen", "-", "Toggle fullscreen state"),
    ("togglefakefullscreen", "-", "Toggle constrained fake-fullscreen"),
    ("togglemaximizescreen", "-", "Maximize window while keeping bar/decorations"),
    ("toggleglobal", "-", "Pin window across all tags"),
    ("toggleoverlay", "-", "Toggle top-layer overlay state"),
    ("toggle_render_border", "-", "Toggle window border rendering"),
    ("centerwin", "-", "Center floating window on screen"),
    ("minimized", "-", "Minimize window to standard scratchpad"),
    ("restore_minimized", "-", "Restore window from scratchpad to active tag"),
    ("toggle_scratchpad", "-", "Show or hide standard scratchpad pool"),
    ("toggle_named_scratchpad", "app_id,title,cmd", "Toggle or launch a named scratchpad"),
    ("toggle_special_tag", "-", "Toggle special workspace overlay (Tag 0)"),
    ("tag_special_tag", "-", "Move focused window to/from Tag 0"),
    ("tag_special_silent", "-", "Silently move window to/from Tag 0"),
    # Focus & Movement
    ("focusdir", "left|right|up|down", "Focus window in direction"),
    ("focus_window_or_workspace", "left|right|up|down", "Focus window or jump to adjacent workspace"),
    ("focusstack", "next|prev|stack_next|stack_prev", "Cycle focus in stack"),
    ("focuslast", "-", "Focus previously active window"),
    ("move_client", "left|right|up|down", "Move window one step in direction"),
    ("exchange_client", "left|right|up|down", "Swap window with neighbor"),
    ("exchange_stack_client", "next|prev", "Swap window position in stack"),
    ("zoom", "-", "Swap focused window with Master"),
    ("smartmovewin", "left|right|up|down", "Move floating window by snap distance"),
    ("smartresizewin", "left|right|up|down", "Resize floating window by snap distance"),
    ("movewin", "dx,dy", "Move floating window by pixel offset (e.g. +10,0)"),
    ("resizewin", "dw,dh", "Resize window by pixel delta (e.g. +20,-20)"),
    # Tags & Monitors
    ("view", "mask[,synctag]", "Switch to tag mask (1-9, 1|3, 00 for all, -1 prev)"),
    ("viewtoleft", "[synctag]", "Switch to previous tag"),
    ("viewtoright", "[synctag]", "Switch to next tag"),
    ("view_insert", "prev|next", "View adjacent empty tag or insert new empty tag"),
    ("viewtoleft_have_client", "[synctag]", "View left tag with clients"),
    ("viewtoright_have_client", "[synctag]", "View right tag with clients"),
    ("tag", "mask[,synctag]", "Move focused window to tag mask"),
    ("tagsilent", "mask", "Move window to tag without switching focus"),
    ("tagtoleft", "[synctag]", "Move window to left tag"),
    ("tagtoright", "[synctag]", "Move window to right tag"),
    ("toggletag", "mask", "Toggle tag membership on window"),
    ("toggleview", "mask", "Toggle tag visibility"),
    ("comboview", "mask", "View multiple tags simultaneously"),
    ("focusmon", "left|right|up|down|next|prev|spec", "Focus monitor"),
    ("tagmon", "dir|spec[,keeptag]", "Move window to monitor"),
    # Layouts & Groups
    ("setlayout", "name", "Switch layout (tile, scroller, monocle, grid, etc.)"),
    ("switch_layout", "-", "Cycle through available layouts"),
    ("incnmaster", "+1|-1", "Adjust master window count"),
    ("setmfact", "+0.05|-0.05", "Adjust master area factor"),
    ("set_proportion", "0.1-1.0", "Set scroller window width proportion"),
    ("switch_proportion_preset", "-", "Cycle scroller width presets"),
    ("scroller_stack", "left|right|up|down", "Move window in/out of scroller stack"),
    ("incgaps", "+5|-5", "Adjust gap size"),
    ("togglegaps", "-", "Toggle gaps on/off"),
    ("togglegroupbar", "-", "Toggle group bar on tiled windows"),
    ("groupjoin", "left|right|up|down", "Join window group in direction"),
    ("groupfocus", "prev|next", "Cycle focus within window group"),
    ("groupleave", "-", "Leave current window group"),
    ("dwindle_toggle_split_direction", "-", "Toggle dwindle split direction"),
    # Overview & Switcher
    ("toggleoverview", "[1]", "Toggle standard overview (1 = current tagset)"),
    ("toggleworkspaceoverview", "[all|occupied|scroll_all|scroll_occupied]", "Toggle draggable workspace overview"),
    ("togglejump", "[1]", "Toggle overview with one-key jump hints"),
    ("overcircle", "next|prev|current_next|current_prev", "Open or cycle overcircle view"),
    ("switcher", "next|prev|all_tag_next|all_next", "Open or cycle thumbnail window switcher"),
    # Outputs & Input
    ("toggle_trackpad_enable", "-", "Enable or disable trackpad"),
    ("create_virtual_output", "-", "Create headless virtual monitor"),
    ("destroy_all_virtual_output", "-", "Destroy all virtual monitors"),
    ("sleep_toggle_monitor", "monitor_spec", "Toggle monitor DPMS power state"),
]

FLAG_OPTIONS: list[tuple[str, str]] = [
    ("l", "Locked (works when screen is locked)"),
    ("s", "Keysym (match keysym instead of keycode)"),
    ("r", "Release (trigger on key release)"),
    ("p", "Pass (pass key event through to client)"),
    ("c", "Conflict (allow shared keybind conflict)"),
    ("n", "No-repeat (fire once per press, ignore hold repeat)"),
]

MODIFIER_OPTIONS = ["SUPER", "CTRL", "ALT", "SHIFT"]


class KeyBindingsPage(Gtk.Box):
    """Interactive keybinding & key_mode editor for mangoWM."""

    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.config = config
        self.ipc = ipc

        # Header + Live Keymode Switcher
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        title = Gtk.Label(label="Key Bindings & Modes", xalign=0)
        title.add_css_class("header-title")
        title.set_hexpand(True)

        self.active_mode_lbl = Gtk.Label(label="Active Mode: default")
        self.active_mode_lbl.add_css_class("category-title")

        reset_mode_btn = Gtk.Button(label="Switch to default")
        reset_mode_btn.connect("clicked", lambda _: self.ipc.dispatch("setkeymode,default"))

        header.append(title)
        header.append(self.active_mode_lbl)
        header.append(reset_mode_btn)
        self.append(header)

        # Builder Card
        builder = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        builder.add_css_class("card-box")

        b_title = Gtk.Label(label="Add New Key Binding", xalign=0)
        b_title.add_css_class("category-title")
        builder.append(b_title)

        # Row 1: Mode + Modifiers + Key
        row1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        self.mode_entry = Gtk.Entry(placeholder_text="key_mode (default, common, resize)")
        self.mode_entry.set_text("default")
        self.mode_entry.set_width_chars(16)

        self.mod_checks: dict[str, Gtk.CheckButton] = {}
        mods_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        for mod in MODIFIER_OPTIONS:
            chk = Gtk.CheckButton(label=mod)
            if mod == "SUPER":
                chk.set_active(True)
            self.mod_checks[mod] = chk
            mods_box.append(chk)

        self.extra_mod_entry = Gtk.Entry(placeholder_text="custom mod (e.g. code:133)")
        self.extra_mod_entry.set_width_chars(14)

        self.key_entry = Gtk.Entry(placeholder_text="KEY (e.g. Return, Q, code:24)")
        self.key_entry.set_hexpand(True)

        row1.append(Gtk.Label(label="Mode:"))
        row1.append(self.mode_entry)
        row1.append(mods_box)
        row1.append(self.extra_mod_entry)
        row1.append(self.key_entry)
        builder.append(row1)

        # Row 2: Dispatcher dropdown + Parameters + Add button
        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        cmd_labels = [f"{cmd}  ({param})" if param != "-" else cmd for cmd, param, _ in DISPATCHERS]
        self.cmd_dropdown = Gtk.DropDown.new_from_strings(cmd_labels)
        self.cmd_dropdown.connect("notify::selected", self._on_cmd_changed)

        self.params_entry = Gtk.Entry(placeholder_text="Parameters (optional)")
        self.params_entry.set_hexpand(True)

        add_btn = Gtk.Button(label="Add Binding")
        add_btn.add_css_class("action-button")
        add_btn.connect("clicked", self._on_add_binding)

        row2.append(Gtk.Label(label="Command:"))
        row2.append(self.cmd_dropdown)
        row2.append(self.params_entry)
        row2.append(add_btn)
        builder.append(row2)

        # Row 3: Flags + Dispatcher hint
        row3 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.flag_checks: dict[str, Gtk.CheckButton] = {}
        for flag_char, tooltip in FLAG_OPTIONS:
            chk = Gtk.CheckButton(label=f"-{flag_char}")
            chk.set_tooltip_text(tooltip)
            self.flag_checks[flag_char] = chk
            row3.append(chk)

        self.hint_lbl = Gtk.Label(label="", xalign=1, wrap=True)
        self.hint_lbl.add_css_class("status-bar-label")
        self.hint_lbl.set_hexpand(True)
        row3.append(self.hint_lbl)
        builder.append(row3)

        self.append(builder)

        # Filter & List Card
        list_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        list_card.add_css_class("card-box")
        list_card.set_vexpand(True)

        filter_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        l_title = Gtk.Label(label="Configured Bindings", xalign=0)
        l_title.add_css_class("category-title")
        l_title.set_hexpand(True)

        self.search_entry = Gtk.SearchEntry(placeholder_text="Filter by mode, key, or command...")
        self.search_entry.set_width_chars(28)
        self.search_entry.connect("search-changed", lambda _: self._refresh_list())

        filter_row.append(l_title)
        filter_row.append(self.search_entry)
        list_card.append(filter_row)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        self.binds_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        scroll.set_child(self.binds_box)
        list_card.append(scroll)
        self.append(list_card)

        self._on_cmd_changed(self.cmd_dropdown, None)
        self._refresh_list()

        cur_mode = self.ipc.get_keymode()
        if cur_mode:
            self.active_mode_lbl.set_text(f"Active Mode: {cur_mode}")
        self.ipc.watch_async(
            "keymode",
            lambda m: self.active_mode_lbl.set_text(f"Active Mode: {m}"),
        )

    def _on_cmd_changed(self, dropdown: Gtk.DropDown, _pspec) -> None:
        idx = dropdown.get_selected()
        if 0 <= idx < len(DISPATCHERS):
            _cmd, param, desc = DISPATCHERS[idx]
            self.hint_lbl.set_text(desc)
            if param == "-":
                self.params_entry.set_placeholder_text("No parameters required")
            else:
                self.params_entry.set_placeholder_text(f"Params: {param}")

    def _on_add_binding(self, _btn: Gtk.Button) -> None:
        key = self.key_entry.get_text().strip()
        if not key:
            return

        mode = self.mode_entry.get_text().strip() or "default"

        mods: list[str] = [m for m, chk in self.mod_checks.items() if chk.get_active()]
        extra_mod = self.extra_mod_entry.get_text().strip()
        if extra_mod:
            mods.append(extra_mod)
        mod_str = "+".join(mods) if mods else "NONE"

        flags = "".join(ch for ch, chk in self.flag_checks.items() if chk.get_active())
        lhs = f"bind{flags}"

        idx = self.cmd_dropdown.get_selected()
        cmd = DISPATCHERS[idx][0] if 0 <= idx < len(DISPATCHERS) else "spawn"
        params = self.params_entry.get_text().strip()

        rhs = f"{mod_str},{key},{cmd},{params}" if params else f"{mod_str},{key},{cmd}"
        self.config.append_binding(mode, lhs, rhs)

        self.key_entry.set_text("")
        self.params_entry.set_text("")
        for chk in self.flag_checks.values():
            chk.set_active(False)

        self._refresh_list()

    def _refresh_list(self) -> None:
        while child := self.binds_box.get_first_child():
            self.binds_box.remove(child)

        query = self.search_entry.get_text().strip().lower()
        bindings = self.config.get_bindings()

        filtered = [
            b for b in bindings
            if not query or query in b["raw"].lower() or query in b["mode"].lower()
        ]

        if not filtered:
            self.binds_box.append(Gtk.Label(label="No matching key bindings found.", xalign=0))
            return

        for item in filtered:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

            mode_badge = Gtk.Label(label=f"[{item['mode']}]")
            mode_badge.add_css_class("category-title")

            raw_lbl = Gtk.Label(label=item["raw"], xalign=0, wrap=True)
            raw_lbl.set_hexpand(True)
            raw_lbl.set_selectable(True)

            test_btn = Gtk.Button(label="Run")
            test_btn.set_tooltip_text("Trigger this command immediately via IPC")
            dispatch_arg = (
                f"{item['command']},{item['params']}"
                if item["params"]
                else item["command"]
            )
            test_btn.connect("clicked", lambda _b, arg=dispatch_arg: self.ipc.dispatch(arg))

            del_btn = Gtk.Button(label="Delete")
            del_btn.connect("clicked", self._on_delete_binding, item["raw"])

            row.append(mode_badge)
            row.append(raw_lbl)
            row.append(test_btn)
            row.append(del_btn)
            self.binds_box.append(row)

    def _on_delete_binding(self, _btn: Gtk.Button, raw_line: str) -> None:
        self.config.remove_raw_line(raw_line)
        self._refresh_list()
