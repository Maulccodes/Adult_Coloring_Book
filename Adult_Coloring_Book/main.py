"""
Foundation Flet coloring-book app that runs with your current Flet (0.28.3).

What this version does:
- Home screen:
    - Choose Free vs Paid (simulated)
    - Choose a generated coloring page (from ./pages folder)
    - Start Coloring
- Coloring screen:
    - Shows the selected page large on screen
    - Shows controls for brush/color (UI only, not active yet)
    - Shows Download / Save / Load buttons with Free vs Paid behavior

What this version does NOT do yet:
- No in-app drawing (no pointer events, to stay compatible with your Flet build).
  You will later:
    - either upgrade Flet and use Canvas pointer events,
    - or embed an HTML5 canvas via WebView / custom control.

This gives you a clean architecture that can later be turned into
a mobile app (App Store / Google Play) using Flet packaging tools.
"""

import os
import flet as ft


# =========================
#  SHARED APPLICATION STATE
# =========================
class AppState:
    """Holds state for the current session/user."""

    def __init__(self):
        # Simulated: is this user on the paid plan?
        self.is_paid: bool = False

        # Full path to currently selected coloring page (PNG/JPG in ./pages)
        self.selected_image: str | None = None


# =========================
#  MAIN ENTRY POINT
# =========================
def main(page: ft.Page):
    """
    Flet entrypoint.
    This function is called to build the UI for this app window / session.
    """

    page.title = "Geometric Coloring Book"
    page.bgcolor = "#FFFFFF"
    page.scroll = "auto"

    # One AppState instance per session
    state = AppState()

    # ---------- Routing between screens ----------

    def route_change(route: ft.RouteChangeEvent):
        """
        Called whenever page.go('/some-route') is executed.
        We clear and rebuild the View stack based on page.route.
        """
        page.views.clear()

        if page.route == "/":
            # Home screen (menu)
            page.views.append(home_view(page, state))

        elif page.route == "/color":
            # Coloring screen (page viewer + controls)
            if state.selected_image is None:
                # No page chosen? Go back home.
                page.go("/")
                return
            page.views.append(coloring_view(page, state))

        page.update()

    def view_pop(view: ft.ViewPopEvent):
        """
        Called when the user taps the OS-level Back button (Android)
        or the app bar back arrow. We navigate to the previous view.
        """
        if len(page.views) > 1:
            page.views.pop()
            page.go(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    # Start on home screen
    page.go("/")


# =========================
#  HOME VIEW (MENU)
# =========================
def home_view(page: ft.Page, state: AppState) -> ft.View:
    """
    Home / menu screen:
      - Choose Free vs Paid (simulated)
      - Select a coloring page from ./pages
      - Tap 'Start Coloring' to go to /color
    """

    # Find available coloring pages
    pages_dir = "pages"
    if not os.path.isdir(pages_dir):
        os.makedirs(pages_dir, exist_ok=True)

    all_images = sorted(
        f for f in os.listdir(pages_dir)
        if f.lower().endswith((".png", ".jpg", ".jpeg"))
    )

    # ----- Free vs Paid toggle -----
    access_label = ft.Text("Access Level:", weight="bold")

    def on_access_change(e: ft.ControlEvent):
        # Update state and refresh which pages are available
        state.is_paid = (e.control.value == "paid")
        refresh_page_dropdown()

    access_radio = ft.RadioGroup(
        content=ft.Row(
            [
                ft.Radio(value="free", label="Free"),
                ft.Radio(value="paid", label="Paid"),
            ]
        ),
        value="free",  # default
        on_change=on_access_change,
    )

    # ----- Page dropdown -----
    def get_available_pages() -> list[str]:
        """
        Free users: first 10 pages.
        Paid users: all pages.
        """
        if state.is_paid:
            return all_images
        return all_images[:10]

    page_dropdown = ft.Dropdown(
        label="Choose a coloring page",
        width=300,
    )

    def refresh_page_dropdown():
        options = get_available_pages()
        page_dropdown.options = [ft.dropdown.Option(x) for x in options]
        page_dropdown.value = options[0] if options else None
        page.update()

    # Initial dropdown fill
    refresh_page_dropdown()

    # ----- Start Coloring button -----
    def start_coloring(e: ft.ControlEvent):
        if not page_dropdown.value:
            page.snack_bar = ft.SnackBar(
                ft.Text("Please choose a page first."), open=True
            )
            page.update()
            return

        # Save the chosen image path in state
        state.selected_image = os.path.join("pages", page_dropdown.value)

        # Navigate to coloring view
        page.go("/color")

    start_button = ft.ElevatedButton("Start Coloring", on_click=start_coloring)

    # ----- Layout for Home view -----
    content = ft.Column(
        [
            ft.Text("🎨 Geometric Coloring Book", size=24, weight="bold"),
            ft.Text(
                "This is the home screen. Later, you can add login, "
                "subscriptions, profile, etc. Here we just simulate Free vs Paid."
            ),
            ft.Divider(),
            access_label,
            access_radio,
            page_dropdown,
            start_button,
        ],
        spacing=20,
    )

    return ft.View(
        route="/",
        controls=[content],
        padding=20,
    )


# =========================
#  COLORING VIEW (PAGE VIEWER)
# =========================
def coloring_view(page: ft.Page, state: AppState) -> ft.View:
    """
    Coloring screen:
      - Shows selected coloring page.
      - Shows brush/color controls (UI only for now).
      - Shows Download / Save / Load buttons with Free/Paid behavior.

    Later, you will:
      - Replace the static image area with a real drawing surface,
        for example:
          * Flet Canvas with pointer events (when your Flet version supports it), or
          * an embedded HTML5 canvas via WebView and JavaScript, or
          * a custom Flutter control if you go deeper.
    """

    # ----- UI-only brush & color controls -----
    color_input = ft.TextField(
        label="Color (hex)",
        value="#000000",
        width=120,
        hint_text="#000000",
    )

    brush_slider = ft.Slider(
        min=1,
        max=20,
        divisions=19,
        value=4,
        label="{value}",
    )

    # ----- Image viewer area -----
    # This just displays the chosen page. No drawing yet.
    page_image = ft.Image(
        src=state.selected_image,
        width=600,
        height=800,
        fit="contain",
    )

    # OPTIONAL: Later, wrap this Image + a custom drawing layer inside
    #           a special control (Canvas / WebView) to support coloring.

    # ----- Button handlers -----

    def back_to_home(e: ft.ControlEvent):
        page.go("/")

    def download_click(e: ft.ControlEvent):
        """
        Paid-only feature entry point.
        Eventually: export the colored page as PNG/JPEG.
        """
        if not state.is_paid:
            page.snack_bar = ft.SnackBar(
                ft.Text("Downloading is only available in the paid version."),
                open=True,
            )
            page.update()
            return

        # TODO: Implement real export (flatten drawing + background).
        page.snack_bar = ft.SnackBar(
            ft.Text("Download would happen here in a paid build."),
            open=True,
        )
        page.update()

    def save_progress(e: ft.ControlEvent):
        """
        Paid-only feature entry point.
        Eventually: save user strokes to local storage / cloud.
        """
        if not state.is_paid:
            page.snack_bar = ft.SnackBar(
                ft.Text("Saving progress is only available in the paid version."),
                open=True,
            )
            page.update()
            return

        # TODO: Serialize coloring data (strokes, layers, etc.) and persist it.
        page.snack_bar = ft.SnackBar(
            ft.Text("Progress saved (placeholder)."),
            open=True,
        )
        page.update()

    def load_progress(e: ft.ControlEvent):
        """
        Paid-only feature entry point.
        Eventually: load strokes from storage and redraw them.
        """
        if not state.is_paid:
            page.snack_bar = ft.SnackBar(
                ft.Text("Loading progress is only available in the paid version."),
                open=True,
            )
            page.update()
            return

        # TODO: Load saved data and reconstruct drawing overlay.
        page.snack_bar = ft.SnackBar(
            ft.Text("Progress loaded (placeholder)."),
            open=True,
        )
        page.update()

    # ----- Toolbar at top -----
    tools_row = ft.Row(
        [
            ft.Text("Brush:", weight="bold"),
            brush_slider,
            color_input,
            ft.ElevatedButton("Download", on_click=download_click),
            ft.ElevatedButton("Save Progress", on_click=save_progress),
            ft.ElevatedButton("Load Progress", on_click=load_progress),
            ft.ElevatedButton("Back", on_click=back_to_home),
        ],
        wrap=True,
        spacing=10,
    )

    # ----- Layout for Coloring view -----
    content = ft.Column(
        [
            ft.Text("Coloring Mode", size=20, weight="bold"),
            tools_row,
            ft.Container(
                content=page_image,
                alignment=ft.alignment.center,
                expand=True,
            ),
        ],
        expand=True,
        spacing=10,
    )

    return ft.View(
        route="/color",
        controls=[content],
        padding=10,
    )


# =========================
#  RUN THE APP
# =========================
if __name__ == "__main__":
    # This launches the Flet app:
    # - Desktop window when run locally
    # - Can be packaged into mobile apps later
    ft.app(target=main)
