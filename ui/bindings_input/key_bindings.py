import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


class KeyBindingsPage(Gtk.Box):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.config = config
        self.ipc = ipc

        title = Gtk.Label(label="Key Bindings", xalign=0)
        title.add_css_class("header-title")
        self.append(title)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card.add_css_class("card-box")

        binds = self.config.get_directives("bind")
        lbl = Gtk.Label(
            label="\n".join(binds) if binds else "No bind directives found in config.",
            xalign=0,
            yalign=0,
            wrap=True,
        )
        lbl.set_selectable(True)
        card.append(lbl)

        scroll.set_child(card)
        self.append(scroll)
