#!/usr/bin/env bash
# Restaure la configuration depuis ce dépôt vers ~/.config (avec sauvegardes).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TS="$(date +%Y%m%d-%H%M%S)"

backup_if_exists() {
    local target="$1"
    if [ -e "$target" ]; then
        cp -a "$target" "$target.bak.$TS"
        echo "Sauvegarde : $target.bak.$TS"
    fi
}

mkdir -p "$HOME/.config" "$HOME/.local/share/applications"

for entry in "$HERE"/config/*; do
    name="$(basename "$entry")"
    dest="$HOME/.config/$name"
    if [ -d "$entry" ]; then
        if [ -d "$dest" ]; then
            backup_if_exists "$dest"
        fi
        mkdir -p "$dest"
        cp -a "$entry"/. "$dest"/
    else
        backup_if_exists "$dest"
        cp -a "$entry" "$dest"
    fi
    echo "Restauré : $dest"
done

# Remplace le placeholder /home/UTILISATEUR par le vrai dossier personnel
replace_placeholder() {
    local file="$1"
    if [ -f "$file" ]; then
        sed -i "s#/home/UTILISATEUR#$HOME#g" "$file"
    fi
}

replace_placeholder "$HOME/.config/illogical-impulse/config.json"

for desktop in "$HERE"/local/share/applications/*.desktop; do
    [ -f "$desktop" ] || continue
    dest="$HOME/.local/share/applications/$(basename "$desktop")"
    backup_if_exists "$dest"
    cp -a "$desktop" "$dest"
    replace_placeholder "$dest"
    echo "Restauré : $dest"
done

if [ -d "$HERE/local/share/icons" ]; then
    mkdir -p "$HOME/.local/share/icons"
    cp -a "$HERE/local/share/icons/." "$HOME/.local/share/icons/"
    if command -v gtk-update-icon-cache >/dev/null 2>&1; then
        gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" >/dev/null 2>&1 || true
    fi
    echo "Restauré : icônes dans $HOME/.local/share/icons"
fi

chmod +x "$HOME/.config/hypr/custom/theme-color/theme_color.py" \
         "$HOME/.config/hypr/custom/theme-color/apply_theme.py" \
         "$HOME/.config/hypr/custom/bluetooth-manager/bluetooth_manager.py" 2>/dev/null || true

echo "Terminé. Pensez à régler votre ville dans les réglages météo (remplacée par Paris)."
echo "Rechargez Hyprland avec : hyprctl reload"
