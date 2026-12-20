#!/usr/bin/env python3
"""Applique une couleur d'accent au thème (Quickshell + Hyprland + applications)."""
import colorsys
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HOME = Path.home()
CONFIG = HOME / ".config/illogical-impulse/config.json"
GENERAL = HOME / ".config/hypr/custom/general.lua"
SWITCHWALL = HOME / ".config/quickshell/ii/scripts/colors/switchwall.sh"
COLORS_JSON = HOME / ".local/state/quickshell/user/generated/colors.json"
KITTY_CONF = HOME / ".config/kitty/kitty.conf"
BTOP_THEME = HOME / ".config/btop/themes/rose.theme"
VENV = HOME / ".local/state/quickshell/.venv"


def backup(path: Path):
    if not path.exists():
        return None
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = path.with_name(f"{path.name}.bak.{ts}")
    n = 1
    while dst.exists():
        dst = path.with_name(f"{path.name}.bak.{ts}-{n}")
        n += 1
    shutil.copy2(path, dst)
    return dst


def normalize_color(value: str) -> str:
    color = value.strip().lstrip("#").upper()
    if not re.fullmatch(r"[0-9A-F]{6}", color):
        raise ValueError("Couleur invalide. Format attendu : #RRGGBB (exemple : #FA25CB)")
    return "#" + color


def run_switchwall(color):
    env = os.environ.copy()
    env.setdefault("ILLOGICAL_IMPULSE_VIRTUAL_ENV", str(VENV))
    env.setdefault("XDG_CONFIG_HOME", str(HOME / ".config"))
    env.setdefault("XDG_CACHE_HOME", str(HOME / ".cache"))
    env.setdefault("XDG_STATE_HOME", str(HOME / ".local/state"))
    cmd = ["bash", str(SWITCHWALL), "--color", color if color else "clear", "--mode", "dark", "--noswitch"]
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        raise RuntimeError(
            f"switchwall.sh a échoué (code {proc.returncode}) :\n"
            f"{proc.stderr[-2000:]}\n{proc.stdout[-2000:]}"
        )
    return proc


def read_generated():
    try:
        return json.loads(COLORS_JSON.read_text())
    except Exception:
        return {}


def update_general(first: str, second: str):
    text = GENERAL.read_text()
    active_re = re.compile(r"^([ \t]*active_border[ \t]*=[ \t]*).*$", re.MULTILINE)
    inactive_re = re.compile(r"^([ \t]*inactive_border[ \t]*=[ \t]*).*$", re.MULTILINE)
    if not active_re.search(text) or not inactive_re.search(text):
        raise RuntimeError("Impossible de trouver active_border / inactive_border dans general.lua")
    first_hex = first.lstrip("#").upper()
    second_hex = second.lstrip("#").upper()
    new_active = (
        f'{{ colors = {{ "rgba({first_hex}ff)", '
        f'"rgba({second_hex}ff)" }}, angle = 45 }},'
    )
    new_inactive = f'"rgba({first_hex}33)",'
    text = active_re.sub(lambda m: m.group(1) + new_active, text, count=1)
    text = inactive_re.sub(lambda m: m.group(1) + new_inactive, text, count=1)
    GENERAL.write_text(text)


def update_kitty(primary: str, secondary: str):
    if not KITTY_CONF.exists():
        return
    text = KITTY_CONF.read_text()
    primary = primary.upper()
    secondary = secondary.upper()
    replacements = {
        "cursor": primary,
        "selection_background": primary,
        "selection_foreground": "#0A0A0A",
        "url_color": secondary,
        "active_border_color": primary,
        "inactive_border_color": primary,
        "active_tab_background": primary,
        "active_tab_foreground": "#0A0A0A",
        "color5": primary,
        "color13": secondary,
    }
    lines = text.splitlines()
    seen = set()
    for i, line in enumerate(lines):
        stripped = line.strip()
        for key, value in replacements.items():
            if stripped.startswith(key + " ") or stripped.startswith(key + "\t"):
                lines[i] = f"{key} {value}"
                seen.add(key)
                break
    # Ajoute les clés manquantes à la fin si nécessaire
    for key, value in replacements.items():
        if key not in seen:
            lines.append(f"{key} {value}")
    KITTY_CONF.write_text("\n".join(lines) + "\n")


def derive_secondary(primary: str) -> str:
    """Couleur complémentaire pour le dégradé (rose -> violet, bleu -> indigo...)."""
    color = primary.lstrip("#")
    r, g, b = (int(color[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if h >= 295 / 360:
        h2 = (h - 0.12) % 1.0
    else:
        h2 = (h + 0.11) % 1.0
    l2 = min(0.72, max(0.45, l + 0.06))
    s2 = max(0.75, min(1.0, s))
    r2, g2, b2 = colorsys.hls_to_rgb(h2, l2, s2)
    return "#{:02X}{:02X}{:02X}".format(
        int(round(r2 * 255)), int(round(g2 * 255)), int(round(b2 * 255))
    )


def update_btop(primary: str, secondary: str):
    if not BTOP_THEME.exists():
        return
    primary = primary.upper()
    lines = BTOP_THEME.read_text().splitlines()
    out = []
    for line in lines:
        m = re.match(r'^(\s*theme\[([a-z_]+)\]\s*=\s*)"?#[0-9A-Fa-f]{6}"?(.*)$', line)
        if m and m.group(2) not in ("main_bg", "selected_fg"):
            out.append(f'{m.group(1)}"{primary}"{m.group(3)}')
        else:
            out.append(line)
    BTOP_THEME.write_text("\n".join(out) + "\n")


def reload_apps():
    # Kitty recharge sa configuration à chaud (kitten watch_conf).
    # btop ne relit pas son fichier de thème à chaud : il faut le relancer
    # manuellement pour voir la nouvelle couleur (on ne touche pas aux sessions).
    subprocess.run(["pkill", "-USR1", "-x", "kitty"], capture_output=True)


def apply(color_arg: str):
    reset = color_arg in ("--reset", "reset", "clear")
    color = None if reset else normalize_color(color_arg)

    backup_config = backup(CONFIG)
    backup_general = backup(GENERAL)
    backup_kitty = backup(KITTY_CONF)
    backup_btop = backup(BTOP_THEME)

    run_switchwall(color)
    generated = read_generated()

    if reset:
        first = generated.get("primary") or "#BEC7D4"
        applied = first
    else:
        first = color
        applied = color
    second = derive_secondary(first)

    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", first):
        first = "#BEC7D4"
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", second):
        second = first

    update_general(first, second)
    update_kitty(first, second)
    update_btop(first, second)
    reload_apps()

    subprocess.run(["hyprctl", "reload"], capture_output=True, text=True)
    time.sleep(0.5)
    errors = subprocess.run(["hyprctl", "configerrors"], capture_output=True, text=True).stdout.strip()

    message = "Thème du fond d'écran appliqué" if reset else f"Couleur appliquée : {applied}"
    subprocess.run(
        ["notify-send", "-a", "Couleur du thème", "Thème mis à jour", message],
        capture_output=True,
    )

    result = {
        "ok": not errors,
        "color": applied.upper(),
        "first": first.upper(),
        "second": second.upper(),
        "errors": errors,
        "backups": [str(p) if p else None for p in (backup_config, backup_general, backup_kitty, backup_btop)],
    }
    print(json.dumps(result, ensure_ascii=False))
    if errors:
        print(errors, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            print("Usage: apply_theme.py <#RRGGBB> | --reset", file=sys.stderr)
            sys.exit(2)
        sys.exit(apply(sys.argv[1]))
    except Exception as exc:
        subprocess.run(
            ["notify-send", "-a", "Couleur du thème", "-u", "critical", "Erreur", str(exc)],
            capture_output=True,
        )
        print(str(exc), file=sys.stderr)
        sys.exit(1)
