# MangoWM Helper

A lightweight, native **GTK4** configuration manager and live IPC control panel for the **[mangoWM](https://github.com/DreamMaoMao/mangowm)** Wayland compositor, built with Python and PyGObject.

![MangoWM Helper Preview](assets/preview.png)

## Features

- **Modular `source=` Config Support:** Automatically parses `~/.config/mango/config.conf` along with all recursively included `source=` files (such as `colors.conf`, `binds.conf`, `windowrules.conf`, etc.), updating directives in-place without duplicating entries.
- **Visuals & Styling:**
  - **Theming:** Interactive `0xRRGGBBAA` color pickers and controls for borders, inner/outer gaps, state-specific colors, cursor theme, group bars, auto tab bars, jump labels, and title message bars.
  - **Window Effects:** Blur parameters, drop shadows, corner radius, window opacity, and dim overlays.
  - **Animations:** Open/close transitions for windows and layer surfaces, fade/zoom ratios, durations, and custom cubic-bezier / named easing curves.
  - **Status Bar:** One-click `exec_once` setup for `mangobar` or `waybar` alongside a Waybar module reference.
- **Window Management:**
  - **Layouts & Monitors:** Live layout switcher and real-time monitor overview (resolution, scale, transform, active tags) powered by `mmsg` IPC.
  - **Rules Manager:** Visual rule builders for `window_rule`, `tag_rule`, and `layer_rule` with live IPC client and layer-surface pickers for instant autofill.
  - **Overview & Scratchpad:** Settings for standard overview hot-areas, jump mode hints, overcircle ratio, workspace overview scrolling, scratchpad sizing, and Tag 0 (special workspace).
- **Bindings & Input:**
  - **Key Bindings:** Full support for binding flags (`-l`, `-s`, `-r`, `-p`, `-c`, `-n`), `key_mode` submaps, dispatcher search, and instant IPC action testing (`Run`).
  - **Mouse & Gestures:** Dedicated tabs for `mousebind`, `axisbind` (with `axis_bind_apply_timeout`), `gesturebind` (with `gesture_live` preview toggle), and hardware `switchbind` events.
- **Safe Hot-Reload:** Validates configuration syntax via `mango -p` and checks runtime error logs before triggering `mmsg dispatch reload_config`.

## Dependencies

- `mangowm` (provides `mango` and `mmsg` binaries)
- `python` (>= 3.10)
- `python-gobject`
- `gtk4`

## Installation

### Arch Linux / CachyOS (via `makepkg`)

```bash
git clone https://github.com/maslokaputt/MangoWMhelper.git
cd MangoWMhelper
makepkg -si
```
**Yay (once when published)**
```bash
yay -S mangowmhelper-git
```

## Or run it directly from source
```bash
git clone https://github.com/maslokaputt/MangoWMhelper.git
cd MangoWMhelper
./build.sh
```
(you also can run whole thing by downloading it from releases and using `./MangoWM\ Helper `)
Then, you can launch it from your app launcher.
## Project structure
```
MangoWMhelper/

├── main.py                  # GTK4 application entry point and CSS loader

├── PKGBUILD                 # Arch Linux package build script

├── mangowmhelper.desktop    # Desktop launcher entry

├── assets/

│   └── style.css            # Catppuccin-inspired GTK4 stylesheet

├── parser/

│   ├── config.py            # Recursive config.conf & source= parser/writer

│   └── ipc.py               # mmsg IPC wrapper, JSON state queries & watch streams

└── ui/
    
    ├── window.py            # Main sidebar navigation and IPC status bar
    
    ├── widgets.py           # Declarative form controls and RGBA hex pickers
    
    ├── visuals/             # Theming, Status Bar, Window Effects, Animations
   
    ├── window_management/   # Layouts, Rules, Overview, Scratchpad 
    
    └── bindings_input/      # Key Bindings, Mouse & Gestures
```
## License

**This project is licensed under the MIT License. See the LICENSE file for details.**
