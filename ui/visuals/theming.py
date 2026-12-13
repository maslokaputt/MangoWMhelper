from parser.config import MangoConfig
from parser.ipc import MangoIPC
from ui.widgets import ConfigFormPage


class ThemingPage(ConfigFormPage):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        self.ipc = ipc
        sections = [
            (
                "Dimensions & Gaps",
                [
                    {"key": "border_px", "type": "int", "default": 4, "range": (0, 64), "desc": "Border width in pixels"},
                    {"key": "gap_inner_horizontal", "type": "int", "default": 5, "range": (0, 500), "desc": "Horizontal inner gap"},
                    {"key": "gap_inner_vertical", "type": "int", "default": 5, "range": (0, 500), "desc": "Vertical inner gap"},
                    {"key": "gap_outer_horizontal", "type": "int", "default": 10, "range": (0, 500), "desc": "Horizontal outer gap"},
                    {"key": "gap_outer_vertical", "type": "int", "default": 10, "range": (0, 500), "desc": "Vertical outer gap"},
                ],
            ),
            (
                "Window & State Colors (0xRRGGBBAA)",
                [
                    {"key": "root_color", "type": "color", "default": "0x323232ff", "desc": "Root window background color"},
                    {"key": "border_color", "type": "color", "default": "0x444444ff", "desc": "Inactive window border"},
                    {"key": "focus_color", "type": "color", "default": "0xc66b25ff", "desc": "Active window border"},
                    {"key": "urgent_color", "type": "color", "default": "0xad401fff", "desc": "Urgent window border"},
                    {"key": "drop_color", "type": "color", "default": "0x8fba7c55", "desc": "Drag-to-tile drop zone highlight"},
                    {"key": "split_color", "type": "color", "default": "0xeb441eff", "desc": "Manual dwindle split border"},
                    {"key": "maximized_screen_color", "type": "color", "default": "0x89aa61ff", "desc": "Maximized window border"},
                    {"key": "scratchpad_color", "type": "color", "default": "0x516c93ff", "desc": "Scratchpad window border"},
                    {"key": "global_color", "type": "color", "default": "0xb153a7ff", "desc": "Global window border"},
                    {"key": "overlay_color", "type": "color", "default": "0x14a57cff", "desc": "Overlay window border"},
                ],
            ),
            (
                "Cursor Theme",
                [
                    {"key": "cursor_size", "type": "int", "default": 24, "range": (8, 128), "desc": "Mouse cursor size"},
                    {"key": "cursor_theme", "type": "str", "default": "Adwaita", "desc": "XCursor theme name"},
                ],
            ),
            (
                "Group Bar & Auto Tab Bar",
                [
                    {"key": "always_show_group_bar", "type": "bool", "default": 0, "desc": "Show group bar on every window"},
                    {"key": "group_bar_height", "type": "int", "default": 33, "range": (0, 200), "desc": "Group bar height in px"},
                    {"key": "group_bar_close_button_enable", "type": "bool", "default": 0, "desc": "Show close button on group bar"},
                    {"key": "group_bar_button_color", "type": "color", "default": "0xad401fff", "desc": "Group bar close button color"},
                    {"key": "group_bar_decorate_fg_color", "type": "color", "default": "0xc0caf5ff", "desc": "Group bar text color"},
                    {"key": "group_bar_decorate_bg_color", "type": "color", "default": "0x1d2021ff", "desc": "Group bar background color"},
                    {"key": "tab_bar_height", "type": "int", "default": 33, "range": (0, 200), "desc": "Auto tab bar height"},
                    {"key": "tab_bar_decorate_fg_color", "type": "color", "default": "0xc0caf5ff", "desc": "Tab bar text color"},
                    {"key": "tab_bar_decorate_bg_color", "type": "color", "default": "0x1d2021ff", "desc": "Tab bar background color"},
                    {"key": "tab_bar_decorate_focus_fg_color", "type": "color", "default": "0x7aa2f7ff", "desc": "Tab bar focused text color"},
                ],
            ),
            (
                "Overview Jump Labels & Title Message Bar",
                [
                    {"key": "jump_label_decorate_fg_color", "type": "color", "default": "0xc4939dff", "desc": "Jump hint text color"},
                    {"key": "jump_label_decorate_bg_color", "type": "color", "default": "0x323232ff", "desc": "Jump hint background color"},
                    {"key": "jump_label_decorate_border_color", "type": "color", "default": "0x8baa9bff", "desc": "Jump hint border color"},
                    {"key": "jump_label_decorate_font_desc", "type": "str", "default": "monospace Bold 16", "desc": "Jump hint font description"},
                    {"key": "title_message_bar_height", "type": "int", "default": 52, "range": (0, 300), "desc": "Title message bar height (0 to disable)"},
                    {"key": "title_message_bar_gap", "type": "int", "default": 20, "range": (0, 300), "desc": "Gap below focused card or switcher"},
                    {"key": "title_message_bar_decorate_fg_color", "type": "color", "default": "0xc0caf5ff", "desc": "Title bar text color"},
                    {"key": "title_message_bar_decorate_bg_color", "type": "color", "default": "0x1d2021ff", "desc": "Title bar background color"},
                ],
            ),
        ]
        super().__init__("Theming & Colors", config, sections)
