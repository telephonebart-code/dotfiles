# Dotfiles — Hyprland / Quickshell (linuxbart)

Sauvegarde de ma configuration de bureau (rice) sous Hyprland + Quickshell (illogical-impulse).

## Contenu

- `config/hypr/` : configuration Hyprland complète + réglages personnels (`custom/`) + thème de couleurs
- `config/quickshell/ii/` : widgets, barre, thème Quickshell (couleurs dynamiques)
- `config/illogical-impulse/config.json` : réglages du shell
- `config/matugen/` : génération des couleurs
- `config/kitty/` : terminal Kitty
- `config/btop/` : thème btop
- `config/fish/`, `config/zshrc.d/` : shell
- `config/fuzzel/`, `config/wlogout/`, `config/gtk-4.0/`, `config/cava/` : autres réglages
- `local/share/applications/theme-color.desktop` : lanceur de l'interface « Couleur du thème »
- `docs/GUIDE-HYPRLAND.md` : guide utilisateur (réglages, raccourcis, interface de couleur)
- `restore.sh` : script pour recopier cette configuration sur un PC (avec sauvegardes `.bak`)

## Non inclus volontairement

- Navigateurs (Firefox, Opera, Vesktop, Deezer…) : trop lourds et contiennent des données privées
- `~/.config/opencode/service.json` : contient un mot de passe
- Historiques de commandes, caches, fichiers `.bak`, `__pycache__` et `fish_variables`
- Clés privées / tokens

## Infos personnelles nettoyées

Pour pouvoir publier ce dépôt en **Public** sans exposer d'informations privées :

- l'e-mail de l'auteur du commit a été remplacé par un e-mail GitHub anonyme ;
- la ville de la météo a été remplacée par `Paris` (à changer dans les réglages) ;
- les chemins personnels `/home/...` ont été remplacés par `/home/UTILISATEUR/...`
  (le script `restore.sh` les remplace automatiquement par votre vrai dossier personnel).

## Envoyer sur GitHub

1. Créez un nouveau dépôt sur <https://github.com/new> (par exemple `dotfiles`).
   Vous pouvez le mettre en **Public** pour que tout le monde le voie.
2. Dans un terminal :

```bash
cd ~/linuxbart/dotfiles
git remote add origin https://github.com/VOTRE_NOM/dotfiles.git
git push -u origin main
```

Remplacez `VOTRE_NOM` par votre nom d'utilisateur GitHub.
GitHub demandera un mot de passe ou un jeton d'accès personnel (PAT) pour s'authentifier.

## Restaurer sur un autre PC

```bash
cd ~/linuxbart/dotfiles
./restore.sh
```

Le script sauvegarde d'abord les fichiers existants en `.bak.AAAA-MM-JJ-HHMMSS`, puis copie la configuration.
