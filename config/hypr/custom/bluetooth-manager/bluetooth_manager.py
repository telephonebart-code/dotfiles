#!/usr/bin/env python3
"""Interface graphique simple pour gérer le Bluetooth (BlueZ + GTK4/libadwaita)."""
import re
import subprocess
import sys
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402

BLUEZ = "org.bluez"
ADAPTER_IFACE = "org.bluez.Adapter1"
DEVICE_IFACE = "org.bluez.Device1"
BATTERY_IFACE = "org.bluez.Battery1"
PROPS_IFACE = "org.freedesktop.DBus.Properties"
OBJ_MGR_IFACE = "org.freedesktop.DBus.ObjectManager"

DEVICE_ICONS = {
    "audio-headphones": "audio-headphones-symbolic",
    "audio-headset": "audio-headset-symbolic",
    "audio-card": "audio-speakers-symbolic",
    "audio-speakers": "audio-speakers-symbolic",
    "input-keyboard": "input-keyboard-symbolic",
    "input-mouse": "input-mouse-symbolic",
    "input-gaming": "input-gaming-symbolic",
    "phone": "phone-symbolic",
    "computer": "computer-symbolic",
    "video-display": "video-display-symbolic",
    "printer": "printer-symbolic",
    "scanner": "scanner-symbolic",
}


def friendly_error(exc):
    text = str(exc)
    if "org.bluez.Error.Blocked" in text:
        return "Le Bluetooth est bloqué (rfkill)."
    if "org.bluez.Error.NotReady" in text:
        return "L’adaptateur Bluetooth n’est pas prêt."
    if "org.bluez.Error.Authentication" in text:
        return "Authentification refusée ou annulée."
    if "org.bluez.Error.ConnectionAttemptFailed" in text:
        return "Connexion impossible avec cet appareil."
    if "org.bluez.Error.AlreadyConnected" in text:
        return "L’appareil est déjà connecté."
    if "org.bluez.Error.DoesNotExist" in text:
        return "Appareil introuvable."
    if "org.bluez.Error.NotAvailable" in text:
        return "Fonction indisponible pour le moment."
    text = re.sub(r"^GDBus\.Error:org\.[^:]+:\s*", "", text)
    text = text.replace("GDBus.Error:", "").strip()
    return text or "Erreur Bluetooth inconnue."


def clean_bluetoothctl(text):
    text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in reversed(lines):
        if any(word in line.lower() for word in ("failed", "error", "not available", "invalid", "refused", "cancel")):
            return line
    return lines[-1] if lines else ""


_SYSTEM_BUS = None


def system_bus():
    global _SYSTEM_BUS
    if _SYSTEM_BUS is None:
        _SYSTEM_BUS = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    return _SYSTEM_BUS


def dbus_call(path, iface, method, params=None, timeout=20000):
    return system_bus().call_sync(
        BLUEZ, path, iface, method, params, None,
        Gio.DBusCallFlags.NONE, timeout, None,
    )


def dbus_set(path, iface, prop, variant, timeout=20000):
    return system_bus().call_sync(
        BLUEZ, path, PROPS_IFACE, "Set",
        GLib.Variant("(ssv)", (iface, prop, variant)),
        None, Gio.DBusCallFlags.NONE, timeout, None,
    )


def get_managed_objects():
    result = system_bus().call_sync(
        BLUEZ, "/", OBJ_MGR_IFACE, "GetManagedObjects",
        None, None, Gio.DBusCallFlags.NONE, 2000, None,
    )
    return result.unpack()[0]


class BluetoothWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Bluetooth")
        self.set_icon_name("bluetooth-manager")
        self.set_default_size(580, 680)
        self.set_resizable(True)

        self._updating = False
        self._busy = False
        self._pending_power = None
        self._adapter_path = None
        self._adapter = {}
        self._devices = []
        self._last_signature = None
        self._scan_timeout_id = None

        header = Adw.HeaderBar()
        header.set_title_widget(
            Adw.WindowTitle(title="Bluetooth", subtitle="Gérer vos appareils Bluetooth")
        )
        self.refresh_button = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        self.refresh_button.set_tooltip_text("Actualiser")
        self.refresh_button.connect("clicked", lambda *_: self.refresh(force=True))
        header.pack_end(self.refresh_button)
        app_icon = Gtk.Image.new_from_icon_name("bluetooth-manager")
        app_icon.set_pixel_size(22)
        app_icon.set_margin_start(6)
        header.pack_start(app_icon)

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        content.set_margin_top(22)
        content.set_margin_bottom(24)
        content.set_margin_start(24)
        content.set_margin_end(24)

        # Carte d'état Bluetooth
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        card.add_css_class("card")
        card_inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        card_inner.set_margin_top(16)
        card_inner.set_margin_bottom(16)
        card_inner.set_margin_start(16)
        card_inner.set_margin_end(16)

        self.status_icon = Gtk.Image.new_from_icon_name("bluetooth-disabled-symbolic")
        self.status_icon.set_pixel_size(34)
        card_inner.append(self.status_icon)

        status_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        status_text.set_hexpand(True)
        self.title_label = Gtk.Label(label="Bluetooth", xalign=0)
        self.title_label.add_css_class("title-3")
        self.subtitle_label = Gtk.Label(label="Chargement…", xalign=0)
        self.subtitle_label.add_css_class("dim-label")
        self.subtitle_label.set_wrap(True)
        status_text.append(self.title_label)
        status_text.append(self.subtitle_label)
        card_inner.append(status_text)

        self.switch = Gtk.Switch()
        self.switch.set_valign(Gtk.Align.CENTER)
        self.switch.connect("notify::active", self.on_switch_toggled)
        card_inner.append(self.switch)
        card.append(card_inner)
        content.append(card)

        # Barre de recherche
        scan_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.scan_button = Gtk.Button()
        self.scan_button.add_css_class("pill")
        scan_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        scan_box.append(Gtk.Image.new_from_icon_name("system-search-symbolic"))
        self.scan_label = Gtk.Label(label="Rechercher des appareils")
        scan_box.append(self.scan_label)
        self.scan_button.set_child(scan_box)
        self.scan_button.connect("clicked", self.on_scan_clicked)
        scan_row.append(self.scan_button)

        self.spinner = Gtk.Spinner()
        self.spinner.set_visible(False)
        scan_row.append(self.spinner)

        self.scan_status = Gtk.Label(label="", xalign=0)
        self.scan_status.add_css_class("dim-label")
        self.scan_status.set_hexpand(True)
        scan_row.append(self.scan_status)
        content.append(scan_row)

        # Liste des appareils
        devices_title = Gtk.Label(label="Appareils", xalign=0)
        devices_title.add_css_class("heading")
        content.append(devices_title)

        self.devices_list = Gtk.ListBox()
        self.devices_list.set_selection_mode(Gtk.SelectionMode.NONE)
        self.devices_list.add_css_class("boxed-list")
        content.append(self.devices_list)

        self.empty_label = Gtk.Label(
            label="Aucun appareil connu. Activez le Bluetooth puis lancez une recherche.",
            xalign=0.5,
        )
        self.empty_label.add_css_class("dim-label")
        self.empty_label.set_wrap(True)
        self.empty_label.set_margin_top(12)
        content.append(self.empty_label)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(content)

        self.toast_overlay = Adw.ToastOverlay()
        self.toast_overlay.set_child(scrolled)
        toolbar.set_content(self.toast_overlay)
        self.set_content(toolbar)

        self.refresh(force=True)
        GLib.timeout_add(2000, self.refresh)

    # ---------- D-Bus / état ----------
    def refresh(self, force=False, *_args):
        try:
            objects = get_managed_objects()
        except Exception as exc:
            self.subtitle_label.set_label("BlueZ indisponible : " + friendly_error(exc))
            return True

        adapter_path = None
        adapter = {}
        devices = []
        for path, interfaces in objects.items():
            if ADAPTER_IFACE in interfaces:
                adapter_path = path
                adapter = interfaces[ADAPTER_IFACE]
                break
        for path, interfaces in objects.items():
            if DEVICE_IFACE not in interfaces:
                continue
            props = interfaces[DEVICE_IFACE]
            name = props.get("Alias") or props.get("Name") or props.get("Address", "Inconnu")
            address = props.get("Address", "")
            paired = bool(props.get("Paired", False))
            trusted = bool(props.get("Trusted", False))
            connected = bool(props.get("Connected", False))
            if not (paired or trusted or connected or props.get("Name") or props.get("Alias")):
                continue
            # Ignore les appareils sans vrai nom (adresse MAC utilisée comme nom)
            if not (paired or trusted or connected) and (
                name == address or re.fullmatch(r"(?i)([0-9a-f]{2}[-:]){5}[0-9a-f]{2}", name)
            ):
                continue
            battery = None
            if BATTERY_IFACE in interfaces:
                battery = interfaces[BATTERY_IFACE].get("Percentage")
            icon = DEVICE_ICONS.get(props.get("Icon", ""), "bluetooth-symbolic")
            devices.append({
                "path": path,
                "name": name,
                "address": address,
                "paired": paired,
                "trusted": trusted,
                "connected": connected,
                "battery": battery,
                "icon": icon,
            })

        devices.sort(key=lambda d: (
            0 if d["connected"] else 1 if (d["paired"] or d["trusted"]) else 2,
            d["name"].lower(),
        ))
        self._adapter_path = adapter_path
        self._adapter = adapter
        self._devices = devices

        powered = bool(adapter.get("Powered", False))
        discovering = bool(adapter.get("Discovering", False))
        adapter_name = adapter.get("Alias") or adapter.get("Name") or "Adaptateur Bluetooth"

        self._updating = True
        self.switch.set_active(self._pending_power if self._pending_power is not None else powered)
        self.switch.set_sensitive(adapter_path is not None and not self._busy)
        self._updating = False

        if adapter_path is None:
            self.status_icon.set_from_icon_name("bluetooth-disabled-symbolic")
            self.subtitle_label.set_label("Aucun adaptateur Bluetooth détecté.")
            self.scan_button.set_sensitive(False)
        elif powered:
            self.status_icon.set_from_icon_name("bluetooth-active-symbolic")
            self.subtitle_label.set_label(f"{adapter_name} · {adapter.get('Address', '')}")
            self.scan_button.set_sensitive(not self._busy)
        else:
            self.status_icon.set_from_icon_name("bluetooth-disabled-symbolic")
            self.subtitle_label.set_label("Désactivé — activez l’interrupteur pour gérer vos appareils.")
            self.scan_button.set_sensitive(False)

        self.scan_label.set_label("Arrêter la recherche" if discovering else "Rechercher des appareils")
        if discovering:
            self.scan_status.set_label("Recherche en cours…")
            self.spinner.set_visible(True)
            self.spinner.start()
        elif self._busy:
            self.scan_status.set_label("Opération en cours…")
            self.spinner.set_visible(True)
            self.spinner.start()
        else:
            self.scan_status.set_label("")
            self.spinner.stop()
            self.spinner.set_visible(False)

        signature = (adapter_path, powered, discovering, self._busy, tuple(
            (d["path"], d["name"], d["address"], d["paired"], d["trusted"], d["connected"], d["battery"], d["icon"])
            for d in devices
        ))
        if force or signature != self._last_signature:
            self._last_signature = signature
            self._rebuild_devices(powered)
        return True

    def _rebuild_devices(self, powered):
        while True:
            child = self.devices_list.get_first_child()
            if child is None:
                break
            self.devices_list.remove(child)

        if not powered:
            self.devices_list.set_visible(False)
            self.empty_label.set_visible(True)
            self.empty_label.set_label("Activez le Bluetooth pour voir et connecter des appareils.")
            return

        visible_devices = [d for d in self._devices if d["paired"] or d["trusted"] or d["connected"] or d["name"] != "Inconnu"]
        if not visible_devices:
            self.devices_list.set_visible(False)
            self.empty_label.set_visible(True)
            self.empty_label.set_label("Aucun appareil trouvé. Cliquez sur « Rechercher des appareils ».")
            return

        self.devices_list.set_visible(True)
        self.empty_label.set_visible(False)

        for device in visible_devices:
            row = self._make_device_row(device)
            self.devices_list.append(row)

    def _make_device_row(self, device):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        box.set_margin_top(10)
        box.set_margin_bottom(10)
        box.set_margin_start(14)
        box.set_margin_end(14)

        icon = Gtk.Image.new_from_icon_name(device["icon"])
        icon.set_pixel_size(26)
        icon.set_valign(Gtk.Align.CENTER)
        box.append(icon)

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.set_hexpand(True)
        name = Gtk.Label(label=device["name"], xalign=0)
        name.set_ellipsize(3)  # Pango.EllipsizeMode.END
        name.add_css_class("heading")

        if device["connected"]:
            status = "Connecté"
        elif device["paired"]:
            status = "Appairé"
        elif device["trusted"]:
            status = "Approuvé"
        else:
            status = "Disponible"
        subtitle = Gtk.Label(label=f"{status} · {device['address']}", xalign=0)
        subtitle.add_css_class("dim-label")
        subtitle.add_css_class("caption")
        texts.append(name)
        texts.append(subtitle)
        box.append(texts)

        if device["battery"] is not None:
            battery = Gtk.Label(label=f"{device['battery']} %")
            battery.add_css_class("dim-label")
            battery.set_valign(Gtk.Align.CENTER)
            battery.set_tooltip_text("Niveau de batterie")
            box.append(battery)

        if device["connected"]:
            label = "Déconnecter"
            css = None
        elif device["paired"] or device["trusted"]:
            label = "Connecter"
            css = "suggested-action"
        else:
            label = "Appairer"
            css = "suggested-action"

        button = Gtk.Button(label=label)
        button.add_css_class("pill")
        if css:
            button.add_css_class(css)
        button.set_valign(Gtk.Align.CENTER)
        button.set_sensitive(not self._busy)
        button.connect("clicked", self.on_device_action, device)
        box.append(button)

        row = Gtk.ListBoxRow()
        row.set_activatable(False)
        row.set_child(box)
        return row

    # ---------- Actions ----------
    def toast(self, message):
        self.toast_overlay.add_toast(Adw.Toast(title=message, timeout=3))

    def set_busy(self, busy):
        self._busy = busy
        self.refresh_button.set_sensitive(not busy)
        self.refresh(force=True)

    def run_worker(self, func, done_callback):
        def runner():
            try:
                result = func()
                GLib.idle_add(done_callback, True, result)
            except Exception as exc:
                GLib.idle_add(done_callback, False, friendly_error(exc))
        threading.Thread(target=runner, daemon=True).start()

    def on_switch_toggled(self, switch, _pspec):
        if self._updating or self._adapter_path is None:
            return
        active = switch.get_active()
        if self._busy:
            self._updating = True
            switch.set_active(not active)
            self._updating = False
            return
        adapter_path = self._adapter_path
        self._pending_power = active
        self.set_busy(True)

        def work():
            if active:
                unblock = subprocess.run(["rfkill", "unblock", "bluetooth"], capture_output=True, text=True, timeout=5)
                if unblock.returncode != 0:
                    raise RuntimeError("Impossible de débloquer le Bluetooth (rfkill).")
                dbus_set(adapter_path, ADAPTER_IFACE, "Powered", GLib.Variant("b", True))
                return "Bluetooth activé."
            try:
                dbus_call(adapter_path, ADAPTER_IFACE, "StopDiscovery", timeout=3000)
            except Exception:
                pass
            dbus_set(adapter_path, ADAPTER_IFACE, "Powered", GLib.Variant("b", False))
            subprocess.run(["rfkill", "block", "bluetooth"], capture_output=True, text=True, timeout=5)
            return "Bluetooth désactivé."

        def done(ok, message):
            self._pending_power = None
            self.set_busy(False)
            if ok:
                self.toast(message)
            else:
                self.toast("Erreur : " + message)
            return False
        self.run_worker(work, done)

    def on_scan_clicked(self, *_args):
        if self._adapter_path is None or self._busy:
            return
        discovering = bool(self._adapter.get("Discovering", False))
        if not self._adapter.get("Powered", False):
            self.toast("Activez d’abord le Bluetooth.")
            return
        adapter_path = self._adapter_path
        if discovering:
            self._stop_scan(adapter_path, silent=False)
            return

        self.set_busy(True)

        def work():
            dbus_call(adapter_path, ADAPTER_IFACE, "StartDiscovery", timeout=10000)
            return "Recherche lancée…"

        def done(ok, message):
            self.set_busy(False)
            if ok:
                if self._scan_timeout_id:
                    GLib.source_remove(self._scan_timeout_id)
                self._scan_timeout_id = GLib.timeout_add_seconds(20, self._scan_timeout)
                self.toast(message)
            else:
                self.toast("Erreur : " + message)
            return False
        self.run_worker(work, done)

    def _scan_timeout(self):
        self._scan_timeout_id = None
        if self._adapter_path and self._adapter.get("Discovering", False):
            self._stop_scan(self._adapter_path, silent=True)
        return False

    def _stop_scan(self, adapter_path, silent=False):
        self.set_busy(True)

        def work():
            dbus_call(adapter_path, ADAPTER_IFACE, "StopDiscovery", timeout=8000)
            return "Recherche arrêtée."

        def done(ok, message):
            self.set_busy(False)
            if not silent:
                self.toast(message if ok else "Erreur : " + message)
            return False
        self.run_worker(work, done)

    def on_device_action(self, _button, device):
        if self._busy:
            return
        path = device["path"]
        address = device["address"]
        name = device["name"]
        connected = device["connected"]
        paired = device["paired"] or device["trusted"]
        self.set_busy(True)

        def work():
            if connected:
                dbus_call(path, DEVICE_IFACE, "Disconnect", timeout=15000)
                return f"{name} déconnecté."
            if paired:
                dbus_call(path, DEVICE_IFACE, "Connect", timeout=20000)
                return f"{name} connecté."
            # Appairage via bluetoothctl (gère l'agent d'appairage BlueZ)
            proc = subprocess.run(
                ["bluetoothctl", "--timeout", "35", "pair", address],
                capture_output=True, text=True, timeout=50,
            )
            output = proc.stdout + "\n" + proc.stderr
            ok = proc.returncode == 0 or any(
                token in output for token in ("Pairing successful", "AlreadyExists", "Already paired", "Device " + address + " paired")
            )
            if not ok:
                detail = clean_bluetoothctl(output) or "échec de l’appairage"
                raise RuntimeError(detail)
            try:
                dbus_set(path, DEVICE_IFACE, "Trusted", GLib.Variant("b", True), timeout=10000)
            except Exception:
                pass
            try:
                dbus_call(path, DEVICE_IFACE, "Connect", timeout=20000)
            except Exception as exc:
                if "AlreadyConnected" not in str(exc):
                    raise
            return f"{name} appairé et connecté."

        def done(ok, message):
            self.set_busy(False)
            if ok:
                self.toast(message)
            else:
                self.toast("Erreur : " + message)
            return False
        self.run_worker(work, done)


class BluetoothApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.eteled.BluetoothManager", flags=0)

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.PREFER_DARK)
        window = self.props.active_window or BluetoothWindow(self)
        window.present()


if __name__ == "__main__":
    app = BluetoothApp()
    sys.exit(app.run(sys.argv))
