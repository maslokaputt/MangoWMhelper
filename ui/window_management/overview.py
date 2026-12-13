from parser.config import MangoConfig
from parser.ipc import MangoIPC
from ui.widgets import ConfigFormPage


class OverviewPage(ConfigFormPage):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        self.ipc = ipc
        sections = [
            (
                "Standard Overview & Hot Area",
                [
                    {"key": "overview_gap_inner", "type": "int", "default": 5, "range": (0, 1000), "desc": "Gap between overview cards"},
                    {"key": "overview_gap_outer", "type": "int", "default": 30, "range": (0, 1000), "desc": "Gap between card grid and monitor edges"},
                    {"key": "enable_hotarea", "type": "bool", "default": 0, "desc": "Trigger overview when pointer enters screen corner"},
                    {"key": "hotarea_size", "type": "int", "default": 10, "range": (1, 1000), "desc": "Hot-area trigger size in pixels"},
                    {"key": "hotarea_corner", "type": "int", "default": 2, "range": (0, 3), "desc": "Corner: 0 top-left, 1 top-right, 2 bottom-left, 3 bottom-right"},
                    {"key": "hotarea_disable_on_fullscreen", "type": "bool", "default": 1, "desc": "Disable hot area while fullscreen window is focused"},
                ],
            ),
            (
                "Jump Mode & Overcircle",
                [
                    {"key": "jump_labels", "type": "str", "default": "HJKLASDFGQWERTYUIOPZXCVBNM", "desc": "Ordered characters assigned as window hints"},
                    {"key": "overcircle_center_ratio", "type": "float", "default": 0.5, "range": (0.1, 0.9), "desc": "Width of centered focused window in overcircle mode"},
                ],
            ),
            (
                "Workspace Overview",
                [
                    {"key": "workspace_overview_border_width", "type": "int", "default": 2, "range": (0, 100), "desc": "Workspace preview border width"},
                    {"key": "workspace_overview_gap", "type": "int", "default": 5, "range": (0, 1000), "desc": "Gap between workspace preview cards"},
                    {"key": "workspace_overview_drag_threshold", "type": "int", "default": 5, "range": (0, 1000), "desc": "Pointer drag distance threshold"},
                    {"key": "workspace_overview_occupied_keep_seen_tags", "type": "bool", "default": 1, "desc": "Keep seen tags visible in occupied mode"},
                    {"key": "workspace_overview_scroll_direction", "type": "choice", "default": "vertical", "options": ["vertical", "horizontal"], "desc": "Scrolling strip direction"},
                    {"key": "workspace_overview_scroll_ratio", "type": "float", "default": 0.8, "range": (0.1, 1.0), "desc": "Maximum preview size relative to monitor"},
                    {"key": "workspace_overview_drag_scroll_speed", "type": "float", "default": 1.5, "range": (0.1, 10.0), "desc": "Edge-scroll speed while dragging"},
                    {"key": "workspace_overview_focused_dim_opacity", "type": "float", "default": 0.0, "range": (0.0, 1.0), "desc": "Dim opacity on selected workspace"},
                    {"key": "workspace_overview_unfocused_dim_opacity", "type": "float", "default": 0.2, "range": (0.0, 1.0), "desc": "Dim opacity on unselected workspaces"},
                    {"key": "animation_duration_workspace_overview_open", "type": "int", "default": 260, "range": (1, 50000), "desc": "Enter duration (ms)"},
                    {"key": "animation_duration_workspace_overview_close", "type": "int", "default": 260, "range": (1, 50000), "desc": "Exit duration (ms)"},
                    {"key": "animation_duration_workspace_overview_move", "type": "int", "default": 382, "range": (1, 50000), "desc": "Move duration (ms)"},
                    {"key": "animation_curve_workspace_overview_open", "type": "str", "default": "0.333333,1.0,0.666667,1.0", "desc": "Enter curve"},
                    {"key": "animation_curve_workspace_overview_close", "type": "str", "default": "0.333333,1.0,0.666667,1.0", "desc": "Exit curve"},
                    {"key": "animation_curve_workspace_overview_move", "type": "str", "default": "0.26,0.99,0.26,1.0", "desc": "Move curve"},
                ],
            ),
        ]
        super().__init__("Overview, Jump & Overcircle", config, sections)
