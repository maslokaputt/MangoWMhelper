import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


class LayoutsPage(Gtk.Box):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self.config = config
        self.ipc = ipc

        title = Gtk.Label(label="Layouts & Monitors", xalign=0)
        title.add_css_class("header-title")
        self.append(title)

        layouts_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layouts_card.add_css_class("card-box")

        l_title = Gtk.Label(label="Switch Active Layout (Live IPC)", xalign=0)
        l_title.add_css_class("category-title")
        layouts_card.append(l_title)

        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        layouts = self.ipc.get_layouts_data()
        cols = 3

        for idx, layout in enumerate(layouts):
            symbol = layout.get("symbol", "?")
            name = layout.get("name", "unknown")
            btn = Gtk.Button(label=f"[{symbol}] {name}")
            btn.connect("clicked", self._on_layout_selected, symbol)
            grid.attach(btn, idx % cols, idx // cols, 1, 1)

        layouts_card.append(grid)
        self.append(layouts_card)

        m_header = Gtk.Label(label="Connected Monitors", xalign=0)
        m_header.add_css_class("category-title")
        self.append(m_header)

        self.monitors_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.append(self.monitors_box)

        self._render_monitors()
        self.ipc.watch_async("all-monitors", lambda _: self._render_monitors())

    def _on_layout_selected(self, _button: Gtk.Button, symbol: str) -> None:
        self.ipc.dispatch(f"setlayout,{symbol}")
        self._render_monitors()

    def _render_monitors(self) -> None:
        while child := self.monitors_box.get_first_child():
            self.monitors_box.remove(child)

        monitors = self.ipc.get_monitors_data()
        if not monitors:
            empty = Gtk.Label(label="No monitors reported by IPC.", xalign=0)
            self.monitors_box.append(empty)
            return

        for mon in monitors:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            card.add_css_class("card-box")

            name = mon.get("name", "Unknown")
            active = mon.get("active", False)
            status_tag = "FOCUSED" if active else "IDLE"

            top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            name_lbl = Gtk.Label(label=f"{name}  •  {status_tag}", xalign=0)
            name_lbl.add_css_class("header-title")
            name_lbl.set_hexpand(True)

            layout_sym = mon.get("layout_symbol", "?")
            layout_badge = Gtk.Label(label=f"Layout: {layout_sym}")
            layout_badge.add_css_class("category-title")

            top_row.append(name_lbl)
            top_row.append(layout_badge)
            card.append(top_row)

            w = mon.get("width", 0)
            h = mon.get("height", 0)
            x = mon.get("x", 0)
            y = mon.get("y", 0)
            scale = mon.get("scale", 1)
            transform = mon.get("transform", "normal")
            active_tags = ", ".join(str(t) for t in mon.get("active_tags", [])) or "none"

            details = (
                f"Resolution: {w}x{h} @ ({x}, {y})   |   "
                f"Scale: {scale}x   |   Transform: {transform}   |   "
                f"Active Tags: [{active_tags}]"
            )
            details_lbl = Gtk.Label(label=details, xalign=0)
            details_lbl.add_css_class("status-bar-label")
            card.append(details_lbl)

            self.monitors_box.append(card)
