from parser.config import MangoConfig
from parser.ipc import MangoIPC
from ui.widgets import ConfigFormPage


class ScratchpadPage(ConfigFormPage):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        self.ipc = ipc
        sections = [
            (
                "Standard & Named Scratchpad Sizing",
                [
                    {"key": "scratchpad_width_ratio", "type": "float", "default": 0.8, "range": (0.0, 1.0), "desc": "Default width ratio relative to screen (0 disables)"},
                    {"key": "scratchpad_height_ratio", "type": "float", "default": 0.9, "range": (0.0, 1.0), "desc": "Default height ratio relative to screen (0 disables)"},
                    {"key": "scratchpad_color", "type": "color", "default": "0x516c93ff", "desc": "Scratchpad window border color"},
                ],
            ),
            (
                "Special Workspace (Tag 0)",
                [
                    {"key": "special_dim", "type": "float", "default": 0.5, "range": (0.0, 1.0), "desc": "Background dim level when Tag 0 is active"},
                    {"key": "special_gap_inner_horizontal", "type": "int", "default": 10, "range": (0, 500), "desc": "Inner horizontal gap on Tag 0"},
                    {"key": "special_gap_inner_vertical", "type": "int", "default": 10, "range": (0, 500), "desc": "Inner vertical gap on Tag 0"},
                    {"key": "special_gap_outer_horizontal", "type": "int", "default": 20, "range": (0, 500), "desc": "Outer horizontal gap on Tag 0"},
                    {"key": "special_gap_outer_vertical", "type": "int", "default": 20, "range": (0, 500), "desc": "Outer vertical gap on Tag 0"},
                    {"key": "special_tag_cross_monitor", "type": "bool", "default": 0, "desc": "Gather special tag windows from all monitors on active monitor"},
                ],
            ),
        ]
        super().__init__("Scratchpad & Special Workspace", config, sections)
