"""
Geometric Coloring Book – Procreate-style UI (Flet foundation).

What this provides:
- Home screen (Free vs Paid, choose page, Start Coloring)
- Procreate-inspired coloring workspace:
    - Dark studio theme
    - Top bar with Back + page title
    - Left "Tools & Colors" card:
        * Brush / Eraser / Smudge / Fill tool buttons
        * Color puck
        * Color palette swatches
        * Undo / Redo buttons
    - Center "Coloring Area" showing the selected page
    - Bottom strip with brush size & opacity sliders
    - Download / Save / Load buttons (Free vs Paid behavior)

NOTE:
- This is UI / layout only. There is STILL no actual drawing yet.
  Later you will embed a real canvas (HTML5 or custom control) in the
  "Coloring Area" and wire these tools to it.
"""

import os
import flet as ft


# =========================
#  SHARED APPLICATION STATE
# =========================
class AppState:
    def __init__(self):
        # "home" or "color"
        self.screen = "home"

        # Simulated "paid" flag
        self.is_paid: bool = False

        # Selected coloring page (full file path)
        self.selected_image: str | None = None

        # Dark mode on/off
        self.dark_mode: bool = True  # default to dark like Procreate

        # Brush settings (for UI only right now)
        self.current_color: str = "#F97316"  # nice orange default
        self.brush_size: float = 8.0
        self.brush_opacity: float = 0.8

        # Current tool: "brush", "eraser", "smudge", "fill"
        self.current_tool: str = "brush"


# =========================
#  MAIN ENTRY POINT
# =========================
def main(page: ft.Page):
    page.title = "Geometric Coloring Book"
    page.scroll = "auto"

    state = AppState()

    # ----------------------------------------------------
    #   Theme helper
    # ----------------------------------------------------
    def get_colors():
        if state.dark_mode:
            return {
                "bg": "#020617",          # very dark background
                "panel": "#020617",
                "card": "#020617",
                "tools_card": "#020617",  # tools panel background
                "tools_border": "#1F2937",
                "text": "#F9FAFB",        # almost white
                "muted": "#9CA3AF",       # muted gray
                "divider": "#1F2937",
                "accent": "#F97316",      # orange accent
                "button": "#111827",
            }
        else:
            return {
                "bg": "#F9FAFB",
                "panel": "#F3F4F6",
                "card": "#FFFFFF",
                "tools_card": "#FFFFFF",
                "tools_border": "#D1D5DB",
                "text": "#111827",
                "muted": "#4B5563",
                "divider": "#D1D5DB",
                "accent": "#F97316",
                "button": "#E5E7EB",
            }

    def apply_theme():
        colors = get_colors()
        page.bgcolor = colors["bg"]

    # ----------------------------------------------------
    #   HOME SCREEN
    # ----------------------------------------------------
    def draw_home():
        page.controls.clear()
        apply_theme()
        colors = get_colors()

        # Ensure pages folder exists
        pages_dir = "pages"
        if not os.path.isdir(pages_dir):
            os.makedirs(pages_dir, exist_ok=True)

        all_images = sorted(
            f for f in os.listdir(pages_dir)
            if f.lower().endswith((".png", ".jpg", ".jpeg"))
        )

        # Dark mode switch
        dark_switch = ft.Switch(
            label="Dark mode",
            value=state.dark_mode,
            on_change=dark_toggle_changed,
        )

        header_row = ft.Row(
            [
                ft.Text(
                    "🎨 Geometric Coloring Book",
                    size=26,
                    weight="bold",
                    color=colors["text"],
                ),
                dark_switch,
            ],
            alignment="spaceBetween",
        )

        subtitle = ft.Text(
            "Home. Choose Free vs Paid and a coloring page, then tap Start Coloring.",
            color=colors["muted"],
        )

        # Free vs Paid
        access_label = ft.Text("Access Level", weight="bold", color=colors["text"])

        def on_access_change(e: ft.ControlEvent):
            state.is_paid = (e.control.value == "paid")
            refresh_page_dropdown()

        access_radio = ft.RadioGroup(
            content=ft.Row(
                [
                    ft.Radio(value="free", label="Free"),
                    ft.Radio(value="paid", label="Paid"),
                ],
                spacing=20,
            ),
            value="free",
            on_change=on_access_change,
        )

        # Page dropdown
        def get_available_pages():
            if state.is_paid:
                return all_images
            return all_images[:10]

        page_dropdown = ft.Dropdown(
            label="Choose a coloring page",
            width=350,
        )

        def refresh_page_dropdown():
            options = get_available_pages()
            page_dropdown.options = [ft.dropdown.Option(x) for x in options]
            page_dropdown.value = options[0] if options else None
            page.update()

        refresh_page_dropdown()

        def start_coloring(e: ft.ControlEvent):
            if not page_dropdown.value:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Please choose a page first."), open=True
                )
                page.update()
                return
            state.selected_image = os.path.join("pages", page_dropdown.value)
            state.screen = "color"
            draw_coloring()

        start_button = ft.ElevatedButton(
            "Start Coloring",
            on_click=start_coloring,
            bgcolor=colors["accent"],
            color="#000000",
        )

        home_card = ft.Container(
            bgcolor=colors["panel"],
            padding=20,
            border_radius=16,
            content=ft.Column(
                [
                    ft.Text("Session Setup", size=18, weight="bold", color=colors["text"]),
                    ft.Divider(color=colors["divider"]),
                    access_label,
                    access_radio,
                    page_dropdown,
                    ft.Container(height=10),
                    start_button,
                ],
                spacing=10,
            ),
        )

        page.add(
            ft.Column(
                [
                    header_row,
                    subtitle,
                    ft.Container(height=10),
                    home_card,
                ],
                spacing=20,
            )
        )
        page.update()

    # ----------------------------------------------------
    #   COLORING SCREEN – Procreate-style layout
    # ----------------------------------------------------
    def draw_coloring():
        page.controls.clear()
        apply_theme()
        colors = get_colors()

        if not state.selected_image:
            state.screen = "home"
            draw_home()
            return

        # ------------- top bar (title + back + dark toggle) -------------
        dark_switch = ft.Switch(
            label="Dark",
            value=state.dark_mode,
            on_change=dark_toggle_changed,
        )

        file_name = os.path.basename(state.selected_image)

        def back_to_home(e: ft.ControlEvent):
            state.screen = "home"
            draw_home()

        top_bar = ft.Row(
            [
                ft.ElevatedButton(
                    "◀ Gallery",
                    on_click=back_to_home,
                    bgcolor=colors["button"],
                    color=colors["text"],
                ),
                ft.Text(
                    file_name,
                    size=18,
                    weight="bold",
                    color=colors["text"],
                ),
                ft.Row(
                    [
                        ft.Text("Share", color=colors["muted"]),
                        ft.Text("Actions", color=colors["muted"]),
                        dark_switch,
                    ],
                    spacing=16,
                ),
            ],
            alignment="spaceBetween",
        )

        # ------------- left TOOLS & COLORS card -------------
        # switching tools
        def set_tool(tool: str):
            state.current_tool = tool
            draw_coloring()

        def tool_button(label: str, tool_name: str):
            selected = state.current_tool == tool_name
            return ft.ElevatedButton(
                label,
                on_click=lambda e: set_tool(tool_name),
                bgcolor=(colors["accent"] if selected else colors["button"]),
                color=("#000000" if selected else colors["text"]),
            )

        # color puck (big preview of current color)
        color_puck = ft.Container(
            width=40,
            height=40,
            bgcolor=state.current_color,
            border_radius=20,
            border=ft.border.all(2, colors["divider"]),
        )

        # palette (vertical swatches)
        palette_colors = [
            "#FFFFFF", "#000000",
            "#EF4444", "#F97316", "#FACC15",
            "#22C55E", "#0EA5E9", "#6366F1",
            "#A855F7", "#EC4899",
        ]

        def pick_color(hex_color: str):
            state.current_color = hex_color
            draw_coloring()

        palette_swatches = [
            ft.Container(
                width=24,
                height=24,
                bgcolor=c,
                border_radius=12,
                border=ft.border.all(
                    2, colors["accent"] if c == state.current_color else colors["tools_border"]
                ),
                on_click=lambda e, col=c: pick_color(col),
            )
            for c in palette_colors
        ]

        palette_column = ft.Column(palette_swatches, spacing=6)

        # undo / redo (UI only)
        undo_button = ft.ElevatedButton(
            "Undo",
            bgcolor=colors["button"],
            color=colors["text"],
        )
        redo_button = ft.ElevatedButton(
            "Redo",
            bgcolor=colors["button"],
            color=colors["text"],
        )

        tools_colors_card = ft.Container(
            bgcolor=colors["tools_card"],
            padding=14,
            border_radius=16,
            border=ft.border.all(1, colors["tools_border"]),
            width=200,
            content=ft.Column(
                [
                    ft.Text("Tools & Colors", size=14, weight="bold", color=colors["text"]),
                    ft.Divider(color=colors["divider"]),
                    ft.Text("Tools", size=12, color=colors["muted"]),
                    ft.Row(
                        [
                            tool_button("Brush", "brush"),
                            tool_button("Eraser", "eraser"),
                        ],
                        spacing=8,
                    ),
                    ft.Row(
                        [
                            tool_button("Smudge", "smudge"),
                            tool_button("Fill", "fill"),
                        ],
                        spacing=8,
                    ),
                    ft.Row([undo_button, redo_button], spacing=8),
                    ft.Container(height=10),
                    ft.Text("Color", size=12, color=colors["muted"]),
                    color_puck,
                    ft.Container(height=8),
                    palette_column,
                ],
                spacing=8,
            ),
        )

        # ------------- center coloring area card -------------
        page_image = ft.Image(
            src=state.selected_image,
            width=650,
            height=850,
            fit="contain",
        )

        coloring_card = ft.Container(
            bgcolor=colors["card"],
            border_radius=24,
            padding=20,
            border=ft.border.all(1, colors["divider"]),
            content=ft.Column(
                [
                    ft.Text(
                        "Coloring Area",
                        size=14,
                        weight="bold",
                        color=colors["muted"],
                    ),
                    ft.Container(height=8),
                    page_image,
                ],
                spacing=10,
            ),
        )

        # ------------- bottom brush / opacity strip -------------
        def brush_size_changed(e: ft.ControlEvent):
            state.brush_size = e.control.value

        def opacity_changed(e: ft.ControlEvent):
            state.brush_opacity = e.control.value

        brush_slider = ft.Slider(
            min=1,
            max=40,
            divisions=39,
            value=state.brush_size,
            label="{value}",
            on_change=brush_size_changed,
        )

        opacity_slider = ft.Slider(
            min=0.1,
            max=1.0,
            divisions=9,
            value=state.brush_opacity,
            label="{value}",
            on_change=opacity_changed,
        )

        # Paid-only actions
        def download_click(e: ft.ControlEvent):
            if not state.is_paid:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Downloading is only available in the paid version."),
                    open=True,
                )
                page.update()
                return
            page.snack_bar = ft.SnackBar(
                ft.Text("Download/export would happen here in a paid build."),
                open=True,
            )
            page.update()

        def save_progress(e: ft.ControlEvent):
            if not state.is_paid:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Saving is only available in the paid version."),
                    open=True,
                )
                page.update()
                return
            page.snack_bar = ft.SnackBar(
                ft.Text("Progress saved (placeholder)."),
                open=True,
            )
            page.update()

        def load_progress(e: ft.ControlEvent):
            if not state.is_paid:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Loading is only available in the paid version."),
                    open=True,
                )
                page.update()
                return
            page.snack_bar = ft.SnackBar(
                ft.Text("Progress loaded (placeholder)."),
                open=True,
            )
            page.update()

        bottom_strip = ft.Container(
            bgcolor=colors["panel"],
            padding=12,
            border_radius=16,
            content=ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text("Brush size", color=colors["muted"], size=12),
                            brush_slider,
                        ],
                        spacing=4,
                        expand=True,
                    ),
                    ft.Column(
                        [
                            ft.Text("Opacity", color=colors["muted"], size=12),
                            opacity_slider,
                        ],
                        spacing=4,
                        expand=True,
                    ),
                    ft.Column(
                        [
                            ft.ElevatedButton(
                                "Download", on_click=download_click,
                                bgcolor=colors["button"], color=colors["text"]
                            ),
                            ft.ElevatedButton(
                                "Save", on_click=save_progress,
                                bgcolor=colors["button"], color=colors["text"]
                            ),
                            ft.ElevatedButton(
                                "Load", on_click=load_progress,
                                bgcolor=colors["button"], color=colors["text"]
                            ),
                        ],
                        spacing=6,
                    ),
                ],
                spacing=16,
            ),
        )

        # ------------- main layout: top bar, row, bottom strip -------------
        main_row = ft.Row(
            [
                tools_colors_card,
                coloring_card,
            ],
            spacing=24,
        )

        page.add(
            ft.Column(
                [
                    top_bar,
                    ft.Container(height=12),
                    main_row,
                    ft.Container(height=12),
                    bottom_strip,
                ],
                spacing=10,
            )
        )
        page.update()

    # ----------------------------------------------------
    #   Dark mode toggle (shared)
    # ----------------------------------------------------
    def dark_toggle_changed(e: ft.ControlEvent):
        state.dark_mode = e.control.value
        if state.screen == "home":
            draw_home()
        else:
            draw_coloring()

    # Start on Home
    draw_home()


# =========================
#  RUN THE APP
# =========================
if __name__ == "__main__":
    ft.app(target=main)
