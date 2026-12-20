
-- Réglages personnels : ce fichier n'est pas écrasé par les mises à jour du thème.
hl.config({
    input = {
        kb_layout = "fr",
        touchpad = {
            tap_to_click = true,      -- clic en tapotant le pavé tactile
            tap_and_drag = true,      -- glisser en tapotant
            natural_scroll = true,
            disable_while_typing = true,
            clickfinger_behavior = true,
        },
    },
    general = {
        border_size = 2,
        gaps_in = 5,
        gaps_out = 8,
        col = {
            -- Fenêtre active : dégradé rose -> violet, bien visible
            active_border = { colors = { "rgba(25D0D0ff)", "rgba(326EE2ff)" }, angle = 45 },
            -- Fenêtre inactive : même famille de couleur, très discrète
            inactive_border = "rgba(25D0D033)",
        },
    },
    decoration = {
        blur = {
            -- Plus léger pour le GPU Intel HD 620 (moins de chauffe, plus fluide)
            passes = 2,
            size = 7,
        },
    },
})
