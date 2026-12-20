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

if [ -f "$HERE/local/share/applications/theme-color.desktop" ]; then
    dest="$HOME/.local/share/applications/theme-color.desktop"
    backup_if_exists "$dest"
    cp -a "$HERE/local/share/applications/theme-color.desktop" "$dest"
    replace_placeholder "$dest"
    chmod +x "$HOME/.config/hypr/custom/theme-color/theme_color.py" \
             "$HOME/.config/hypr/custom/theme-color/apply_theme.py" 2>/dev/null || true
    echo "Restauré : $dest"
fi

echo "Terminé. Pensez à régler votre ville dans les réglages météo (remplacée par Paris)."
echo "Rechargez Hyprland avec : hyprctl reload"
