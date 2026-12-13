import getpass
from pathlib import Path
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

from parser.config import MangoConfig
from parser.ipc import MangoIPC
from ui.bindings_input.key_bindings import KeyBindingsPage
from ui.bindings_input.mouse_gestures import MouseGesturesPage
from ui.visuals.animations import AnimationsPage
from ui.visuals.status_bar import StatusBarPage
from ui.visuals.theming import ThemingPage
from ui.visuals.window_effects import WindowEffectsPage
from ui.window_management.layouts import LayoutsPage
from ui.window_management.overview import OverviewPage
from ui.window_management.rules import RulesPage
from ui.window_management.scratchpad import ScratchpadPage


def get_system_username() -> str:
    try:
        return getpass.getuser()
    except Exception:
        return "user"


def get_user_avatar(username: str, fallback_path: Path) -> Gtk.Image:
    candidates = [
        Path.home() / ".face",
        Path.home() / ".face.icon",
        Path(f"/var/lib/AccountsService/icons/{username}"),
        fallback_path,
    ]

    for path in candidates:
        if path.is_file():
            img = Gtk.Image.new_from_file(str(path))
            img.set_pixel_size(48)
            img.add_css_class("user-avatar")
            img.set_overflow(Gtk.Overflow.HIDDEN)
            return img

    img = Gtk.Image.new_from_icon_name("avatar-default-symbolic")
    img.set_pixel_size(48)
    return img


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app, title="MangoWM Helper")
        self.set_default_size(1100, 680)

        self.ipc = MangoIPC()
        self.config = MangoConfig()
        self.nav_buttons: list[Gtk.Button] = []

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        root.set_margin_top(16)
        root.set_margin_bottom(16)
        root.set_margin_start(16)
        root.set_margin_end(16)

        # Left column (User header + Categorized navigation + Reload action)
        left_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        left_col.set_size_request(270, -1)

        username = get_system_username()
        fallback_avatar = Path(__file__).resolve().parent.parent / "assets" / "avatar.png"

        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        header_box.set_margin_start(6)
        header_box.set_margin_bottom(4)

        avatar = get_user_avatar(username, fallback_avatar)
        greeting = Gtk.Label(label=f"Hi, {username}.")
        greeting.add_css_class("header-title")

        header_box.append(avatar)
        header_box.append(greeting)
        left_col.append(header_box)
        left_col.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_vexpand(True)

        nav_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        nav_box.add_css_class("sidebar-box")

        # Right panel (View stack + live status bar)
        right_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        right_col.set_hexpand(True)
        right_col.set_vexpand(True)

        self.stack = Gtk.Stack()
        self.stack.add_css_class("content-panel")
        self.stack.set_hexpand(True)
        self.stack.set_vexpand(True)
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)

        categories = [
            (
                "Visuals",
                "applications-graphics-symbolic",
                [
                    ("theming", "Theming", ThemingPage(self.config, self.ipc)),
                    ("status_bar", "Status Bar", StatusBarPage(self.config, self.ipc)),
                    ("window_effects", "Window Effects", WindowEffectsPage(self.config, self.ipc)),
                    ("animations", "Animations", AnimationsPage(self.config, self.ipc)),
                ],
            ),
            (
                "Window Management",
                "preferences-system-windows-symbolic",
                [
                    ("layouts", "Layouts", LayoutsPage(self.config, self.ipc)),
                    ("rules", "Rules", RulesPage(self.config, self.ipc)),
                    ("overview", "Overview", OverviewPage(self.config, self.ipc)),
                    ("scratchpad", "Scratchpad", ScratchpadPage(self.config, self.ipc)),
                ],
            ),
            (
                "Bindings & Input",
                "input-keyboard-symbolic",
                [
                    ("key_bindings", "Key Bindings", KeyBindingsPage(self.config, self.ipc)),
                    ("mouse_gestures", "Mouse & Gestures", MouseGesturesPage(self.config, self.ipc)),
                ],
            ),
        ]

        first_btn = None

        for cat_title, cat_icon, items in categories:
            expander = Gtk.Expander(expanded=True)
            expander_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            icon = Gtk.Image.new_from_icon_name(cat_icon)
            icon.set_pixel_size(16)
            lbl = Gtk.Label(label=cat_title)
            lbl.add_css_class("category-title")
            expander_header.append(icon)
            expander_header.append(lbl)
            expander.set_label_widget(expander_header)

            items_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            items_box.set_margin_top(6)

            for page_id, item_label, page_widget in items:
                self.stack.add_named(page_widget, page_id)

                btn = Gtk.Button()
                btn_lbl = Gtk.Label(label=item_label, xalign=0)
                btn.set_child(btn_lbl)
                btn.add_css_class("nav-button")
                btn.connect("clicked", self._on_nav_clicked, page_id)

                if first_btn is None:
                    first_btn = btn

                self.nav_buttons.append(btn)
                items_box.append(btn)

            expander.set_child(items_box)
            nav_box.append(expander)

        if first_btn:
            first_btn.add_css_class("active")

        scroll.set_child(nav_box)
        left_col.append(scroll)

        reload_btn = Gtk.Button(label="Apply & Reload Config")
        reload_btn.add_css_class("action-button")
        reload_btn.connect("clicked", self._on_reload_clicked)
        left_col.append(reload_btn)

        # Bottom live IPC status bar
        status_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        status_box.set_margin_start(4)
        status_box.set_margin_end(4)

        self.status_label = Gtk.Label(label="IPC: Ready", xalign=0)
        self.status_label.add_css_class("status-bar-label")
        self.status_label.set_hexpand(True)

        self.live_badge = Gtk.Label(label="Keymode: default")
        self.live_badge.add_css_class("status-bar-label")

        status_box.append(self.status_label)
        status_box.append(self.live_badge)

        right_col.append(self.stack)
        right_col.append(status_box)

        root.append(left_col)
        root.append(right_col)
        self.set_child(root)

        self._init_live_streams()

    def _init_live_streams(self) -> None:
        keymode = self.ipc.get_keymode()
        if keymode:
            self.live_badge.set_text(f"Keymode: {keymode}")

        self.ipc.watch_async(
            "keymode",
            lambda event: self.live_badge.set_text(f"Keymode: {event}"),
        )

    def _on_nav_clicked(self, button: Gtk.Button, page_id: str) -> None:
        self.stack.set_visible_child_name(page_id)
        for btn in self.nav_buttons:
            btn.remove_css_class("active")
        button.add_css_class("active")

    def _on_reload_clicked(self, _button: Gtk.Button) -> None:
        ok, msg = self.ipc.reload_config(self.config.config_path)
        prefix = "OK" if ok else "ERROR"
        self.status_label.set_text(f"[{prefix}] {msg}")
