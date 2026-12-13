from parser.config import MangoConfig
from parser.ipc import MangoIPC
from ui.widgets import ConfigFormPage


class AnimationsPage(ConfigFormPage):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        self.ipc = ipc
        anim_types = ["zoom", "slide", "fade", "none"]
        sections = [
            (
                "General & Types",
                [
                    {"key": "animations", "type": "bool", "default": 1, "desc": "Enable window animations"},
                    {"key": "layer_animations", "type": "bool", "default": 1, "desc": "Enable layer shell animations"},
                    {"key": "animation_type_open", "type": "choice", "default": "zoom", "options": anim_types, "desc": "Window open animation"},
                    {"key": "animation_type_close", "type": "choice", "default": "slide", "options": anim_types, "desc": "Window close animation"},
                    {"key": "layer_animation_type_open", "type": "choice", "default": "slide", "options": anim_types, "desc": "Layer open animation"},
                    {"key": "layer_animation_type_close", "type": "choice", "default": "slide", "options": anim_types, "desc": "Layer close animation"},
                    {"key": "tag_animation_direction", "type": "int", "default": 1, "range": (0, 1), "desc": "Tag animation direction (1: horizontal, 0: vertical)"},
                ],
            ),
            (
                "Fade & Zoom Ratios",
                [
                    {"key": "animation_fade_in", "type": "bool", "default": 1, "desc": "Enable fade-in effect"},
                    {"key": "animation_fade_out", "type": "bool", "default": 1, "desc": "Enable fade-out effect"},
                    {"key": "fade_in_begin_opacity", "type": "float", "default": 0.5, "range": (0.0, 1.0), "desc": "Starting opacity for fade-in"},
                    {"key": "fade_out_begin_opacity", "type": "float", "default": 0.5, "range": (0.0, 1.0), "desc": "Starting opacity for fade-out"},
                    {"key": "zoom_initial_ratio", "type": "float", "default": 0.4, "range": (0.0, 2.0), "desc": "Initial zoom ratio"},
                    {"key": "zoom_end_ratio", "type": "float", "default": 0.8, "range": (0.0, 2.0), "desc": "End zoom ratio"},
                ],
            ),
            (
                "Durations (ms)",
                [
                    {"key": "animation_duration_move", "type": "int", "default": 500, "range": (0, 10000), "desc": "Move animation duration"},
                    {"key": "animation_duration_open", "type": "int", "default": 400, "range": (0, 10000), "desc": "Open animation duration"},
                    {"key": "animation_duration_tag", "type": "int", "default": 300, "range": (0, 10000), "desc": "Tag switch duration"},
                    {"key": "animation_duration_close", "type": "int", "default": 300, "range": (0, 10000), "desc": "Close animation duration"},
                    {"key": "animation_duration_focus", "type": "int", "default": 0, "range": (0, 10000), "desc": "Focus opacity transition duration"},
                ],
            ),
            (
                "Bezier / Named Curves",
                [
                    {"key": "animation_curve_open", "type": "str", "default": "0.46,1.0,0.29,0.99", "desc": "Open curve (named easing or x1,y1,x2,y2)"},
                    {"key": "animation_curve_move", "type": "str", "default": "0.46,1.0,0.29,0.99", "desc": "Move curve"},
                    {"key": "animation_curve_tag", "type": "str", "default": "0.46,1.0,0.29,0.99", "desc": "Tag curve"},
                    {"key": "animation_curve_close", "type": "str", "default": "0.46,1.0,0.29,0.99", "desc": "Close curve"},
                    {"key": "animation_curve_focus", "type": "str", "default": "0.46,1.0,0.29,0.99", "desc": "Focus curve"},
                    {"key": "animation_curve_opacity_fade_in", "type": "str", "default": "0.46,1.0,0.29,0.99", "desc": "Fade-in opacity curve"},
                    {"key": "animation_curve_opacity_fade_out", "type": "str", "default": "0.5,0.5,0.5,0.5", "desc": "Fade-out opacity curve"},
                ],
            ),
        ]
        super().__init__("Animations & Curves", config, sections)
