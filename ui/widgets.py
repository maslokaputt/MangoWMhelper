import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gtk
from parser.config import MangoConfig


def hex_to_rgba(hex_str: str) -> Gdk.RGBA:
    rgba = Gdk.RGBA()
    clean = hex_str.strip().lower().removeprefix("0x").removeprefix("#")
    if len(clean) == 8:
        r = int(clean[0:2], 16) / 255.0
        g = int(clean[2:4], 16) / 255.0
        b = int(clean[4:6], 16) / 255.0
        a = int(clean[6:8], 16) / 255.0
        rgba.red, rgba.green, rgba.blue, rgba.alpha = r, g, b, a
    elif len(clean) == 6:
        rgba.parse(f"#{clean}")
    else:
        rgba.parse("#cdd6f4")
    return rgba


def rgba_to_mango_hex(rgba: Gdk.RGBA) -> str:
    r = round(rgba.red * 255)
    g = round(rgba.green * 255)
    b = round(rgba.blue * 255)
    a = round(rgba.alpha * 255)
    return f"0x{r:02x}{g:02x}{b:02x}{a:02x}"


class ConfigFormPage(Gtk.Box):
    """Reusable declarative settings page bound to MangoConfig."""

    def __init__(self, title: str, config: MangoConfig, sections: list[tuple[str, list[dict]]]):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.config = config
        self.bindings: dict[str, tuple[str, Gtk.Widget]] = {}

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        lbl = Gtk.Label(label=title, xalign=0)
        lbl.add_css_class("header-title")
        lbl.set_hexpand(True)

        self.feedback_lbl = Gtk.Label(label="")
        self.feedback_lbl.add_css_class("status-bar-label")

        save_btn = Gtk.Button(label="Save to Config")
        save_btn.add_css_class("action-button")
        save_btn.connect("clicked", self._on_save)

        header.append(lbl)
        header.append(self.feedback_lbl)
        header.append(save_btn)
        self.append(header)

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)

        for section_title, fields in sections:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            card.add_css_class("card-box")

            sec_lbl = Gtk.Label(label=section_title, xalign=0)
            sec_lbl.add_css_class("category-title")
            card.append(sec_lbl)

            for field in fields:
                key = field["key"]
                ftype = field["type"]
                default = str(field["default"])
                desc = field.get("desc", "")

                existing = self.config.get_directives(key)
                current_val = existing[-1] if existing else default

                row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)

                text_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
                text_col.set_hexpand(True)
                key_lbl = Gtk.Label(label=key, xalign=0)
                text_col.append(key_lbl)
                if desc:
                    desc_lbl = Gtk.Label(label=desc, xalign=0, wrap=True)
                    desc_lbl.add_css_class("status-bar-label")
                    text_col.append(desc_lbl)

                row.append(text_col)

                widget = self._create_control(ftype, current_val, field)
                self.bindings[key] = (ftype, widget)
                row.append(widget)

                card.append(row)

            body.append(card)

        scroll.set_child(body)
        self.append(scroll)

    def _create_control(self, ftype: str, current_val: str, field: dict) -> Gtk.Widget:
        if ftype == "bool":
            switch = Gtk.Switch()
            switch.set_valign(Gtk.Align.CENTER)
            switch.set_active(current_val.strip() in ("1", "true", "yes"))
            return switch

        if ftype == "int":
            lo, hi = field.get("range", (-9999, 99999))
            adj = Gtk.Adjustment(
                value=float(current_val) if self._is_num(current_val) else float(field["default"]),
                lower=lo,
                upper=hi,
                step_increment=1,
                page_increment=10,
            )
            spin = Gtk.SpinButton(adjustment=adj, climb_rate=1, digits=0)
            spin.set_valign(Gtk.Align.CENTER)
            return spin

        if ftype == "float":
            lo, hi = field.get("range", (0.0, 100.0))
            step = field.get("step", 0.05)
            adj = Gtk.Adjustment(
                value=float(current_val) if self._is_num(current_val) else float(field["default"]),
                lower=lo,
                upper=hi,
                step_increment=step,
                page_increment=0.1,
            )
            spin = Gtk.SpinButton(adjustment=adj, climb_rate=0.1, digits=2)
            spin.set_valign(Gtk.Align.CENTER)
            return spin

        if ftype == "choice":
            options = field.get("options", [])
            dd = Gtk.DropDown.new_from_strings(options)
            dd.set_valign(Gtk.Align.CENTER)
            if current_val in options:
                dd.set_selected(options.index(current_val))
            return dd

        if ftype == "color":
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            box.set_valign(Gtk.Align.CENTER)
            entry = Gtk.Entry()
            entry.set_text(current_val)
            entry.set_width_chars(12)

            dialog = Gtk.ColorDialog(with_alpha=True)
            color_btn = Gtk.ColorDialogButton(dialog=dialog)
            color_btn.set_rgba(hex_to_rgba(current_val))

            color_btn.connect(
                "notify::rgba",
                lambda btn, _pspec, e=entry: e.set_text(rgba_to_mango_hex(btn.get_rgba())),
            )
            entry.connect(
                "changed",
                lambda e, btn=color_btn: btn.set_rgba(hex_to_rgba(e.get_text())),
            )

            box.append(color_btn)
            box.append(entry)
            return box

        entry = Gtk.Entry()
        entry.set_text(current_val)
        entry.set_width_chars(24)
        entry.set_valign(Gtk.Align.CENTER)
        return entry

    def _on_save(self, _btn: Gtk.Button) -> None:
        for key, (ftype, widget) in self.bindings.items():
            val = self._read_value(ftype, widget)
            self.config.set_single_directive(key, val)
        self.feedback_lbl.set_text("Saved to config.conf")

    def _read_value(self, ftype: str, widget: Gtk.Widget) -> str:
        if ftype == "bool":
            assert isinstance(widget, Gtk.Switch)
            return "1" if widget.get_active() else "0"
        if ftype == "int":
            assert isinstance(widget, Gtk.SpinButton)
            return str(int(widget.get_value()))
        if ftype == "float":
            assert isinstance(widget, Gtk.SpinButton)
            return f"{widget.get_value():.2f}".rstrip("0").rstrip(".") or "0"
        if ftype == "choice":
            assert isinstance(widget, Gtk.DropDown)
            item = widget.get_selected_item()
            return item.get_string() if item else ""
        if ftype == "color":
            assert isinstance(widget, Gtk.Box)
            entry = widget.get_last_child()
            assert isinstance(entry, Gtk.Entry)
            return entry.get_text().strip()
        assert isinstance(widget, Gtk.Entry)
        return widget.get_text().strip()

    @staticmethod
    def _is_num(val: str) -> bool:
        try:
            float(val)
            return True
        except ValueError:
            return False
