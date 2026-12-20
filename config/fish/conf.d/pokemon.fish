set pokemons charizard shiny-charizard rayquaza lugia blastoise venusaur
set pokemon_choisi $pokemons[(random 1 6)]
if not set -q TMUX
    tmux kill-session -t rice 2>/dev/null
    if test $pokemon_choisi = shiny-charizard
        tmux new-session -d -s rice "pokemon-colorscripts -n charizard --no-title -s; exec fish"
    else
        tmux new-session -d -s rice "pokemon-colorscripts -n $pokemon_choisi --no-title; exec fish"
    end
    tmux split-window -h -p 33 -t rice "btop"
    tmux attach -t rice
    exit
end
