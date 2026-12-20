#!/usr/bin/env python3
"""Petite interface pour changer la couleur d'accent du thème."""
import colorsys
import json
import re
import subprocess
import sys
import threading
from pathlib import Path

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

HOME = Path.home()
CONFIG = HOME / ".config/illogical-impulse/config.json"
COLORS_JSON = HOME / ".local/state/quickshell/user/generated/colors.json"
APPLY_SCRIPT = Path(__file__).with_name("apply_theme.py")

PRESETS = [
    ("Rose", "#FA25CB"),
    ("Violet", "#B18CFF"),
    ("Bleu", "#4DA6FF"),
    ("Cyan", "#25D0D0"),
    ("Vert", "#4CD964"),
    ("Orange", "#FF9F0A"),
    ("Rouge", "#FF453A"),
    ("Jaune", "#FFD60A"),
]


def rgba_from_hex(hexcolor: str) -> Gdk.RGBA:
    rgba = Gdk.RGBA()
    rgba.parse(hexcolor)
    return rgba


def hex_from_rgba(rgba: Gdk.RGBA) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        int(round(rgba.red * 255)),
        int(round(rgba.green * 255)),
        int(round(rgba.blue * 255)),
    )


def read_current_color():
    try:
        config = json.loads(CONFIG.read_text())
        accent = config.get("appearance", {}).get("palette", {}).get("accentColor", "")
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", accent or ""):
            return accent.upper(), False
    except Exception:
        pass
    try:
        generated = json.loads(COLORS_JSON.read_text())
        primary = generated.get("primary", "#BEC7D4")
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", primary or ""):
            return primary.upper(), True
    except Exception:
        pass
    return "#BEC7D4", True


def rounded_rect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -3.141592653589793 / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, 3.141592653589793 / 2)
    cr.arc(x + r, y + h - r, r, 3.141592653589793 / 2, 3.141592653589793)
    cr.arc(x + r, y + r, r, 3.141592653589793, 3 * 3.141592653589793 / 2)
    cr.close_path()


class ThemeColorWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Couleur du thème")
        self.set_icon_name("theme-color")
        self.set_default_size(560, 640)
        self.set_resizable(False)
        self._updating = False
        self.busy = False
        self.preset_widgets = {}

        initial_color, using_wallpaper = read_current_color()
        self.current_color = initial_color
        self.using_wallpaper = using_wallpaper

        header = Adw.HeaderBar()
        header.set_title_widget(
            Adw.WindowTitle(
                title="Couleur du thème",
                subtitle="Barre, fenêtres, widgets et applications",
            )
        )
        app_icon = Gtk.Image.new_from_icon_name("theme-color")
        app_icon.set_pixel_size(22)
        app_icon.set_margin_start(6)
        header.pack_start(app_icon)

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        content.set_margin_top(22)
        content.set_margin_bottom(22)
        content.set_margin_start(26)
        content.set_margin_end(26)

        title = Gtk.Label(label="Choisissez votre couleur")
        title.add_css_class("title-1")
        title.set_halign(Gtk.Align.START)
        content.append(title)

        subtitle = Gtk.Label(
            label="La couleur choisie s'applique à la barre, aux bordures des fenêtres, "
            "aux widgets et aux applications (terminal, GTK, Qt)."
        )
        subtitle.add_css_class("dim-label")
        subtitle.set_wrap(True)
        subtitle.set_xalign(0)
        subtitle.set_max_width_chars(56)
        content.append(subtitle)

        self.preview = Gtk.DrawingArea()
        self.preview.set_content_height(112)
        self.preview.set_hexpand(True)
        self.preview.set_draw_func(self.draw_preview)
        content.append(self.preview)

        hex_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.entry = Gtk.Entry()
        self.entry.set_placeholder_text("#FA25CB")
        self.entry.set_max_length(7)
        self.entry.set_alignment(0.5)
        self.entry.set_hexpand(True)
        self.entry.connect("changed", self.on_entry_changed)
        self.entry.connect("activate", self.on_apply_clicked)
        hex_row.append(self.entry)

        dialog = Gtk.ColorDialog()
        dialog.set_title("Choisir une couleur")
        dialog.set_with_alpha(False)
        self.color_button = Gtk.ColorDialogButton()
        self.color_button.set_dialog(dialog)
        self.color_button.set_valign(Gtk.Align.CENTER)
        self.color_button.set_tooltip_text("Ouvrir le sélecteur de couleur")
        self.color_button.connect("notify::rgba", self.on_dialog_color_changed)
        hex_row.append(self.color_button)
        content.append(hex_row)

        presets_label = Gtk.Label(label="Couleurs rapides")
        presets_label.add_css_class("heading")
        presets_label.set_halign(Gtk.Align.START)
        content.append(presets_label)

        presets_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        presets_box.set_halign(Gtk.Align.CENTER)
        presets_box.set_homogeneous(True)
        for name, hexcolor in PRESETS:
            button = Gtk.Button()
            button.set_tooltip_text(name)
            button.set_size_request(44, 44)
            button.add_css_class("preset-button")
            provider = Gtk.CssProvider()
            context = button.get_style_context()
            context.add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            button.connect("clicked", self.on_preset_clicked, hexcolor)
            presets_box.append(button)
            self.preset_widgets[hexcolor.upper()] = (name, button, provider)
        content.append(presets_box)

        self.current_label = Gtk.Label()
        self.current_label.add_css_class("dim-label")
        self.current_label.set_halign(Gtk.Align.START)
        content.append(self.current_label)

        buttons_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        buttons_row.set_margin_top(4)
        self.apply_button = Gtk.Button(label="Appliquer la couleur")
        self.apply_button.add_css_class("suggested-action")
        self.apply_button.add_css_class("pill")
        self.apply_button.set_hexpand(True)
        self.apply_button.connect("clicked", self.on_apply_clicked)
        buttons_row.append(self.apply_button)

        self.reset_button = Gtk.Button(label="Couleur du fond d'écran")
        self.reset_button.add_css_class("pill")
        self.reset_button.set_tooltip_text("Utiliser les couleurs générées depuis le fond d'écran")
        self.reset_button.connect("clicked", self.on_reset_clicked)
        buttons_row.append(self.reset_button)
        content.append(buttons_row)

        status_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.spinner = Gtk.Spinner()
        self.spinner.set_visible(False)
        status_row.append(self.spinner)
        self.status_label = Gtk.Label(label="")
        self.status_label.add_css_class("dim-label")
        self.status_label.set_wrap(True)
        self.status_label.set_xalign(0)
        status_row.append(self.status_label)
        content.append(status_row)

        footer = Gtk.Label(label="Raccourci clavier : Super + Alt + C")
        footer.add_css_class("dim-label")
        footer.set_halign(Gtk.Align.CENTER)
        footer.set_margin_top(4)
        content.append(footer)

        toolbar.set_content(content)
        self.set_content(toolbar)

        self.set_color(self.current_color, source="init")
        self.update_current_label()

    def update_current_label(self):
        if self.using_wallpaper:
            self.current_label.set_label(f"Thème du fond d'écran : {self.current_color}")
        else:
            self.current_label.set_label(f"Couleur actuelle : {self.current_color}")

    def secondary_color(self, hexcolor):
        rgba = rgba_from_hex(hexcolor)
        h, l, s = colorsys.rgb_to_hls(rgba.red, rgba.green, rgba.blue)
        if h >= 295 / 360:
            h2 = (h - 0.12) % 1.0
        else:
            h2 = (h + 0.11) % 1.0
        l2 = min(0.72, max(0.45, l + 0.06))
        s2 = max(0.75, min(1.0, s))
        return colorsys.hls_to_rgb(h2, l2, s2)

    def draw_preview(self, area, cr, width, height):
        rounded_rect(cr, 0, 0, width, height, 20)
        cr.set_source_rgba(0.08, 0.07, 0.09, 1)
        cr.fill()

        rgba = rgba_from_hex(self.current_color)
        r2, g2, b2 = self.secondary_color(self.current_color)
        gradient = cairo.LinearGradient(0, 0, width, height)
        gradient.add_color_stop_rgba(0, rgba.red, rgba.green, rgba.blue, 1)
        gradient.add_color_stop_rgba(1, r2, g2, b2, 1)
        rounded_rect(cr, 2, 2, width - 4, height - 4, 18)
        cr.set_source(gradient)
        cr.fill()

        rounded_rect(cr, 2, 2, width - 4, height - 4, 18)
        cr.set_source_rgba(1, 1, 1, 0.22)
        cr.set_line_width(1.5)
        cr.stroke()

    def update_preset_styles(self, selected_hex):
        for hexcolor, (_name, _button, provider) in self.preset_widgets.items():
            selected = hexcolor == selected_hex
            border = "3px solid #FFFFFF" if selected else "2px solid rgba(255,255,255,0.18)"
            css = (
                "button {"
                f"background-color: {hexcolor};"
                "background-image: none;"
                "min-width: 42px; min-height: 42px;"
                "padding: 0;"
                "border-radius: 9999px;"
                f"border: {border};"
                "box-shadow: none;"
                "}"
                "button:hover { border-color: rgba(255,255,255,0.8); }"
            )
            provider.load_from_string(css)

    def set_color(self, hexcolor, source="user"):
        hexcolor = hexcolor.upper()
        if not re.fullmatch(r"#[0-9A-F]{6}", hexcolor):
            return
        self._updating = True
        self.current_color = hexcolor
        if source != "entry":
            self.entry.set_text(hexcolor)
        if source != "dialog":
            self.color_button.set_rgba(rgba_from_hex(hexcolor))
        self.update_preset_styles(hexcolor)
        self.preview.queue_draw()
        self._updating = False

    def on_entry_changed(self, entry):
        if self._updating:
            return
        text = entry.get_text().strip()
        if not text.startswith("#"):
            text = "#" + text
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", text):
            self.set_color(text.upper(), source="entry")

    def on_dialog_color_changed(self, button, _pspec):
        if self._updating:
            return
        self.set_color(hex_from_rgba(button.get_rgba()), source="dialog")

    def on_preset_clicked(self, _button, hexcolor):
        self.set_color(hexcolor, source="preset")

    def on_apply_clicked(self, *_args):
        if self.busy:
            return
        self.apply_color(self.current_color)

    def on_reset_clicked(self, *_args):
        if self.busy:
            return
        self.apply_color(None)

    def set_busy(self, busy, message=""):
        self.busy = busy
        self.apply_button.set_sensitive(not busy)
        self.reset_button.set_sensitive(not busy)
        self.entry.set_sensitive(not busy)
        self.color_button.set_sensitive(not busy)
        self.spinner.set_visible(busy)
        if busy:
            self.spinner.start()
        else:
            self.spinner.stop()
        self.status_label.remove_css_class("error")
        self.status_label.set_label(message)

    def apply_color(self, color):
        self.set_busy(True, "Application en cours…")
        threading.Thread(target=self._run_apply, args=(color,), daemon=True).start()

    def _run_apply(self, color):
        cmd = [sys.executable, str(APPLY_SCRIPT)]
        cmd.append(color if color else "--reset")
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
            lines = [line for line in proc.stdout.strip().splitlines() if line.strip()]
            result = {}
            if lines:
                try:
                    result = json.loads(lines[-1])
                except json.JSONDecodeError:
                    result = {}
            GLib.idle_add(self._apply_finished, proc.returncode, result, proc.stderr.strip(), color)
        except Exception as exc:
            GLib.idle_add(self._apply_finished, 1, {}, str(exc), color)

    def _apply_finished(self, returncode, result, stderr, requested_color):
        self.set_busy(False, "")
        if returncode == 0 and result.get("ok", False):
            applied = (result.get("color") or requested_color or self.current_color).upper()
            self.using_wallpaper = requested_color is None
            self.set_color(applied, source="applied")
            self.update_current_label()
            self.status_label.set_label("Couleur appliquée avec succès.")
        else:
            detail = result.get("errors") or stderr or "échec de l'application"
            self.status_label.add_css_class("error")
            self.status_label.set_label("Erreur : " + detail)
        return False


class ThemeColorApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.bart.ThemeColor", flags=0)

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.PREFER_DARK)
        window = self.props.active_window or ThemeColorWindow(self)
        window.present()


if __name__ == "__main__":
    app = ThemeColorApp()
    sys.exit(app.run(sys.argv))
