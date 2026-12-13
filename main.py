# ruff: noqa: I001
import importlib.resources
import sys
import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gtk

from ui.window import MainWindow


def load_css() -> None:
    try:
        css_bytes = importlib.resources.files("assets").joinpath("style.css").read_bytes()
        provider = Gtk.CssProvider()
        provider.load_from_data(css_bytes)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
    except Exception:
        pass


def on_activate(app: Gtk.Application) -> None:
    load_css()
    win = MainWindow(app)
    win.present()


def main() -> int:
    app = Gtk.Application(application_id="pl.maslovibes.mangowmhelper")
    app.connect("activate", on_activate)
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
