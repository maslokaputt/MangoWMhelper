# ruff: noqa: I001
import sys
from pathlib import Path
import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gtk

from ui.window import MainWindow


def load_css() -> None:
    css_path = Path(__file__).resolve().parent / "assets" / "style.css"
    if css_path.exists():
        provider = Gtk.CssProvider()
        provider.load_from_path(str(css_path))
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )


def on_activate(app: Gtk.Application) -> None:
    load_css()
    win = MainWindow(app)
    win.present()


if __name__ == "__main__":
    app = Gtk.Application(application_id="pl.maslovibes.mangowmhelper")
    app.connect("activate", on_activate)
    sys.exit(app.run(sys.argv))
