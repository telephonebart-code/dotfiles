# Guide Hyprland — améliorations appliquées

## 1. Ce qui a été modifié

Fichier modifié : `~/.config/hypr/custom/general.lua`

Sauvegarde disponible : `~/.config/hypr/custom/general.lua.bak`

Changements :

- **Bordure des fenêtres** :
  - fenêtre active : dégradé rose → violet, bien visible ;
  - fenêtre inactive : même teinte mais très discrète.
- **Espacement** : un peu plus d’air autour des fenêtres (`gaps_in = 5`, `gaps_out = 8`).
- **Flou** : réduit à 2 passes et taille 7 pour alléger le GPU Intel HD 620.
- **Pavé tactile** : clic en tapotant et glisser en tapotant activés explicitement.

Aucune erreur de configuration après rechargement.

## 2. Appliquer / recharger

Après une modification de fichier :

```bash
hyprctl reload
```

Vérifier qu’il n’y a pas d’erreur :

```bash
hyprctl configerrors
```

Si la commande n’affiche rien, tout va bien.

## 3. Revenir à l’ancienne version

```bash
cp ~/.config/hypr/custom/general.lua.bak ~/.config/hypr/custom/general.lua
hyprctl reload
```

## 4. Changer la couleur du thème (interface graphique)

Une petite application permet de changer la couleur d’accent de tout le bureau
(barre, bordures Hyprland, widgets Quickshell, terminal Kitty/opencode, btop).

**Ouvrir l’interface :**

- raccourci clavier : `Super + Alt + C` ;
- ou lanceur d’applications → **Couleur du thème** ;
- ou en terminal :

```bash
~/.config/hypr/custom/theme-color/theme_color.py
```

Dans la fenêtre :

1. cliquez sur une **couleur rapide** (rose, violet, bleu, cyan, vert, orange, rouge, jaune) ;
2. ou saisissez un code hexadécimal `#RRGGBB` / utilisez le sélecteur de couleur ;
3. cliquez sur **Appliquer la couleur**.

Le bouton **Couleur du fond d’écran** remet les couleurs générées depuis le fond d’écran.

Son icône personnalisée (palette blanche sur carré arrondi dégradé rose → violet) est installée dans `~/.local/share/icons/hicolor/` :

- `scalable/apps/theme-color.svg` (vectoriel, toutes tailles)
- `512x512/apps/theme-color.png` et tailles 256, 128, 64, 48, 32

**Ce qui est mis à jour automatiquement :**

- `~/.config/hypr/custom/general.lua` : bordures active (dégradé couleur → complémentaire) et inactive ;
- `~/.config/illogical-impulse/config.json` : couleur d’accent Quickshell ;
- palette matugen / `colors.json` (mode sombre) pour les applications ;
- `~/.config/kitty/kitty.conf` : curseur, sélection, onglets, couleur magenta (opencode) ;
- `~/.config/btop/themes/rose.theme` : thème btop.

Chaque fichier modifié est sauvegardé automatiquement en `.bak.ANNEE-MOIS-JOUR-HEURE-MINUTE-SECONDE`.
Hyprland est rechargé tout seul et Kitty se met à jour à chaud.

> **Note btop :** btop ne relit pas son thème à chaud. S’il est déjà ouvert,
> fermez-le et relancez-le pour voir la nouvelle couleur.

### Modifier les couleurs à la main (sans interface)

Dans `~/.config/hypr/custom/general.lua` :

```lua
active_border = { colors = { "rgba(FA25CBff)", "rgba(9F43FBff)" }, angle = 45 },
inactive_border = "rgba(FA25CB33)",
```

- `FA25CB` = rose actuel.
- `9F43FB` = violet/complémentaire actuel.
- Les deux derniers caractères sont la transparence : `ff` = opaque, `33` = très transparent.

Après modification :

```bash
hyprctl reload
```

### Gérer le Bluetooth (interface graphique)

Une application dédiée permet de gérer le Bluetooth :

- raccourci clavier : **`Super + Alt + B`** ;
- ou lanceur d’applications → **Bluetooth** ;
- ou en terminal :

```bash
~/.config/hypr/custom/bluetooth-manager/bluetooth_manager.py
```

Elle permet :

- d’**activer / désactiver** le Bluetooth avec l’interrupteur ;
- de **rechercher des appareils** à proximité (recherche automatique arrêtée après 20 s) ;
- de **connecter / déconnecter** les appareils appairés ;
- d’**appairer** un nouvel appareil ;
- d’afficher le **niveau de batterie** quand l’appareil le transmet.

Son icône personnalisée (rune Bluetooth blanche sur carré arrondi dégradé rose → violet) est installée dans `~/.local/share/icons/hicolor/` :

- `scalable/apps/bluetooth-manager.svg` (vectoriel, toutes tailles)
- `512x512/apps/bluetooth-manager.png` et tailles 256, 128, 64, 48, 32

Pour la modifier, il suffit d’éditer le fichier SVG puis de le reconvertir avec `rsvg-convert`.

### Déplacer les widgets du bureau

Tous les widgets du bureau sont déplaçables à la souris :

- l’horloge ;
- la pastille météo ;
- la carte météo détaillée ;
- les statistiques du PC (processeur, mémoire, batterie) ;
- le lecteur de musique.

**Comment faire :** maintenir le clic gauche enfoncé sur le widget, le faire glisser, puis relâcher. La position est enregistrée automatiquement et conservée après un redémarrage de Quickshell.

Les positions sont stockées dans :

- `~/.config/illogical-impulse/config.json` pour l’horloge et la pastille météo ;
- `~/.config/illogical-impulse/widget-positions.json` pour la carte météo, les statistiques et la musique.

## 5. Raccourcis utiles

| Raccourci | Action |
|---|---|
| `Super + Alt + C` | Changer la couleur du thème |
| `Super + Alt + B` | Gérer le Bluetooth |
| `Super + Return` | Terminal |
| `Super + E` | Gestionnaire de fichiers |
| `Super + W` | Navigateur |
| `Super + Q` | Fermer la fenêtre |
| `Super + Tab` | Vue d’ensemble |
| `Super + V` | Historique du presse-papiers |
| `Super + J` | Afficher / masquer la barre |
| `Ctrl + Super + T` | Changer le fond d’écran |
| `Super + Shift + S` | Capture d’écran d’une zone |
| `Super + L` | Verrouiller la session |
| `Ctrl + Alt + Suppr` | Menu session |
| `Ctrl + Super + R` | Redémarrer les widgets Quickshell |

## 6. Performances

Votre PC a 3,6 Go de RAM et un GPU Intel HD 620. Le flou a déjà été allégé.

Conseils simples :

- Fermer les onglets Firefox inutilisés (21 processus de contenu étaient ouverts).
- Éviter de lancer plusieurs navigateurs en même temps.
- Mettre à jour le système régulièrement :

```bash
sudo pacman -Syu
```

- Le swap compressé (zram) est déjà actif : c’est bien pour votre machine.

### Pokémon animés du bureau

Pour éviter de redessiner tout le fond d’écran à chaque animation :

- chaque Pokémon s’affiche dans sa propre petite fenêtre de 200×200 (au lieu du fond complet) ;
- les animations utilisent des planches d’images PNG à la place des GIF, avec une horloge commune à 10 images/seconde ;
- le flou inutile de ces petites fenêtres est désactivé (`blur = false` pour `quickshell:pokemon` dans `rules.lua`). Le flou visible de la barre est conservé ;
- l’apparence et les déplacements restent les mêmes, et un clic sur le Pokémon de la barre change toujours de Pokémon.

Pistes non appliquées (à demander avant) : vider les caches (environ 3,8 Go) et installer `earlyoom` (paquet disponible dans `extra`).

## 7. En cas de problème

Voir les erreurs Hyprland :

```bash
hyprctl configerrors
```

Voir les logs récents :

```bash
journalctl --user -b --no-pager | tail -100
```

Redémarrer uniquement les widgets :

```bash
killall qs quickshell
qs -c ii &
```

## 8. Fichiers importants

- Configuration Hyprland : `~/.config/hypr/`
- Réglages personnels : `~/.config/hypr/custom/`
- Interface de couleur : `~/.config/hypr/custom/theme-color/`
  - `theme_color.py` : fenêtre graphique
  - `apply_theme.py` : script qui applique la couleur
- Interface Bluetooth : `~/.config/hypr/custom/bluetooth-manager/bluetooth_manager.py`
- Icône Bluetooth personnalisée : `~/.local/share/icons/hicolor/{scalable,512x512,256x256,128x128,64x64,48x48,32x32}/apps/bluetooth-manager.*`
- Icône Couleur du thème personnalisée : `~/.local/share/icons/hicolor/{scalable,512x512,256x256,128x128,64x64,48x48,32x32}/apps/theme-color.*`
- Lanceurs : `~/.local/share/applications/theme-color.desktop` et `bluetooth-manager.desktop`
- Réglages Quickshell : `~/.config/illogical-impulse/config.json`
- Positions des widgets personnalisés : `~/.config/illogical-impulse/widget-positions.json`
- Thème généré : `~/.local/state/quickshell/user/generated/`
- Thème btop : `~/.config/btop/themes/rose.theme`
- Couleurs Kitty : `~/.config/kitty/kitty.conf`
