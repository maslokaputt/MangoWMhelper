from parser.config import MangoConfig
from parser.ipc import MangoIPC
from ui.widgets import ConfigFormPage


class WindowEffectsPage(ConfigFormPage):
    def __init__(self, config: MangoConfig, ipc: MangoIPC):
        self.ipc = ipc
        sections = [
            (
                "Blur",
                [
                    {"key": "blur", "type": "bool", "default": 0, "desc": "Enable blur for transparent windows"},
                    {"key": "blur_layer", "type": "bool", "default": 0, "desc": "Enable blur for layer surfaces (bars/docks)"},
                    {"key": "blur_optimized", "type": "bool", "default": 1, "desc": "Cache wallpaper and blur background (recommended)"},
                    {"key": "blur_params_radius", "type": "int", "default": 5, "range": (0, 64), "desc": "Blur strength radius"},
                    {"key": "blur_params_num_passes", "type": "int", "default": 1, "range": (1, 10), "desc": "Number of blur passes"},
                    {"key": "blur_params_noise", "type": "float", "default": 0.02, "range": (0.0, 1.0), "step": 0.01, "desc": "Blur noise level"},
                    {"key": "blur_params_brightness", "type": "float", "default": 0.9, "range": (0.0, 2.0), "desc": "Blur brightness adjustment"},
                    {"key": "blur_params_contrast", "type": "float", "default": 0.9, "range": (0.0, 2.0), "desc": "Blur contrast adjustment"},
                    {"key": "blur_params_saturation", "type": "float", "default": 1.2, "range": (0.0, 3.0), "desc": "Blur saturation adjustment"},
                ],
            ),
            (
                "Shadows",
                [
                    {"key": "shadows", "type": "bool", "default": 0, "desc": "Enable window shadows"},
                    {"key": "layer_shadows", "type": "bool", "default": 0, "desc": "Enable shadows for layer surfaces"},
                    {"key": "shadow_only_floating", "type": "bool", "default": 1, "desc": "Draw shadows only for floating windows"},
                    {"key": "shadows_size", "type": "int", "default": 10, "range": (0, 100), "desc": "Shadow size"},
                    {"key": "shadows_blur", "type": "int", "default": 15, "range": (0, 100), "desc": "Shadow blur amount"},
                    {"key": "shadows_position_x", "type": "int", "default": 0, "range": (-100, 100), "desc": "Shadow X offset"},
                    {"key": "shadows_position_y", "type": "int", "default": 0, "range": (-100, 100), "desc": "Shadow Y offset"},
                    {"key": "shadows_color", "type": "color", "default": "0x000000ff", "desc": "Shadow color"},
                ],
            ),
            (
                "Opacity & Corner Radius",
                [
                    {"key": "border_radius", "type": "int", "default": 0, "range": (0, 64), "desc": "Window corner radius in pixels"},
                    {"key": "no_radius_when_single", "type": "bool", "default": 0, "desc": "Disable corner radius when only one window is visible"},
                    {"key": "focused_opacity", "type": "float", "default": 1.0, "range": (0.0, 1.0), "desc": "Active window opacity"},
                    {"key": "unfocused_opacity", "type": "float", "default": 1.0, "range": (0.0, 1.0), "desc": "Inactive windows opacity"},
                ],
            ),
            (
                "Dim Overlay",
                [
                    {"key": "dim_enable", "type": "bool", "default": 0, "desc": "Enable translucent dim overlay on windows"},
                    {"key": "dim_focused_color", "type": "color", "default": "0x00000000", "desc": "Dim color for focused window"},
                    {"key": "dim_unfocused_color", "type": "color", "default": "0x00000055", "desc": "Dim color for unfocused windows"},
                ],
            ),
        ]
        super().__init__("Window Effects", config, sections)
