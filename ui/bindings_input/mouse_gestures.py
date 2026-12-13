import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
from parser.config import MangoConfig
from parser.ipc import MangoIPC


class MouseGesturesPage(Gtk.Box):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.config = config
        self.ipc = ipc
        lbl = Gtk.Label(label="Mouse & Trackpad Gestures", xalign=0)
        lbl.add_css_class("header-title")
        self.append(lbl)
