import random

import streamlit as st

import game_config as cfg

###############################################
#
#               GAME STATE
#
################################################


def new_game():
    """Set (or reset) everything except the player's name."""
    st.session_state.update(
        health=cfg.START_HEALTH,
        mana=cfg.START_MANA,
        gold=cfg.START_GOLD,
        place=cfg.START_SCENE,
        visits={cfg.START_SCENE: 1},
        sheep_anger=0,
        sword=False,
        elf_companion=False,
        dragon_hp=cfg.DRAGON_HP,
        game_over=False,
        messages=[],
        effects=[],
    )


def init_state():
    if "place" not in st.session_state:
        st.session_state["name"] = ""
        # increased after every action, refreshes the focus script
        st.session_state["counter"] = 0
        new_game()


def start_game():
    st.session_state["name"] = st.session_state["name_input"].strip() or "Adventurer"
    st.session_state["counter"] += 1


def restart():
    st.session_state["counter"] += 1
    new_game()


def say(text, kind="info"):
    """Queue a message. Kinds: info, success, warning, error."""
    st.session_state["messages"].append((kind, text))


def play(effect):
    """Queue a short animation of the picture, see ascii_art.py."""
    st.session_state["effects"].append(effect)


def hurt(amount):
    st.session_state.health = max(0, st.session_state.health - amount)
    if st.session_state.health == 0:
        st.session_state.game_over = True


def move_to(scene_id):
    state = st.session_state
    state.place = scene_id
    state.visits[scene_id] = state.visits.get(scene_id, 0) + 1

    if scene_id == "caveScene" and state.visits[scene_id] == 1:
        say("You feel exhausted and lose 5 HP", "warning")
        hurt(5)
    if scene_id == "dragonScene":
        if not state.sword:
            say(
                "Dragon uses matrix multiplication and you get hit in the head by loose neuron. "
                "You don't have anything to defend yourself.",
                "error",
            )
            play("fire")
            hurt(state.health)
        elif state.dragon_hp > 0:
            say("Fortunately you have a sword so you can defend yourself from the dragon! Do you wanna fight it?")


###############################################
#
#               ACTION EFFECTS
#
################################################


def pet_sheep():
    state = st.session_state
    state.sheep_anger += 1
    anger = state.sheep_anger
    play("pet")

    if anger <= cfg.SHEEP_PATIENCE:
        gold = random.randint(*cfg.SHEEP_GOLD)
        state.gold += gold
        play("coins")
        say(f"Sheep goes: streeeeaaamlit and gives you {gold} coins", "success")

    if anger == cfg.SHEEP_PATIENCE:
        say(f"Sheep has enough of pets and bites your arm off. You lose {cfg.SHEEP_BITE} HP!", "error")
        play("bite")
        hurt(cfg.SHEEP_BITE)
    elif anger == cfg.SHEEP_PATIENCE - 1:
        say("Sheep is really annoyed and shows its teeth. One more pet may be too much.", "warning")
    elif anger == cfg.SHEEP_PATIENCE - 2:
        say("Sheep is becoming a little bit annoyed", "warning")
    elif anger >= 10:
        say(
            "Sheep states in an unusually low, human voice: "
            "\"Violence is not an answer, but it could be if you don't stop\"",
            "warning",
        )
    elif anger > cfg.SHEEP_PATIENCE:
        say("." * random.randint(3, 20) + "no", "warning")


def buy_sword():
    state = st.session_state
    if state.sword:
        say("You already have a sword. One is enough, even for a product manager.")
    elif state.gold < cfg.SWORD_PRICE:
        say(
            f"You don't have enough money. The sword costs {cfg.SWORD_PRICE} gold and you have {state.gold}. "
            "Maybe someone in the western fields is generous?",
            "warning",
        )
    else:
        state.gold -= cfg.SWORD_PRICE
        state.sword = True
        play("sword")
        say("Acquired sword!", "success")


def fight_dragon():
    state = st.session_state
    if state.dragon_hp <= 0:
        say("DRAGON IS DEAD or at least to you")
        return

    damage = random.randint(*cfg.PLAYER_DAMAGE)
    play("hit")
    say(f"Your matrix multiplication skills are better than dragon's. Dragon loses {damage} HP", "success")

    if state.elf_companion and state.mana >= cfg.ELF_MANA_COST:
        magic = random.randint(*cfg.ELF_DAMAGE)
        state.mana -= cfg.ELF_MANA_COST
        damage += magic
        play("magic")
        say(f"Sorceress turns {cfg.ELF_MANA_COST} of your mana into a spell. Dragon loses {magic} HP more", "success")

    state.dragon_hp = max(0, state.dragon_hp - damage)
    if state.dragon_hp == 0:
        say(
            "DRAGON IS DEAD or at least to you. Who would have guessed that these algebra classes "
            "would be useful after all? The way up is free.",
            "success",
        )
        return

    damage = random.randint(*cfg.DRAGON_DAMAGE)
    play("fire")
    if damage:
        say(f"Dragon hits you back and you lose {damage} HP", "error")
        hurt(damage)
    else:
        say("Dragon tries to hit you back, but misses")


def enter_vault():
    if st.session_state.dragon_hp > 0:
        say("Dragon is still alive. Fight or flight!", "warning")
    else:
        move_to("libraryScene")


def accept_elf():
    if st.session_state.elf_companion:
        say("She is already in your party.")
    else:
        st.session_state.elf_companion = True
        play("joined")
        say("Elf sorceress joined the party! She will use your mana to help you in a fight.", "success")


EFFECTS = {
    ("sheepScene", "pet"): pet_sheep,
    ("sheepScene", "left"): lambda: say("There is nothing there"),
    ("poScene", "buy"): buy_sword,
    ("dragonScene", "fight"): fight_dragon,
    ("dragonScene", "up"): enter_vault,
    ("elfScene", "accept"): accept_elf,
    ("libraryScene", "restart"): new_game,
}


###############################################
#
#       RUNNING ACTIONS (buttons and commands)
#
################################################


def visible_actions():
    """Actions displayed as buttons. The ones that make no sense now are hidden."""
    state = st.session_state
    hidden = {("dragonScene", "up" if state.dragon_hp > 0 else "fight")}
    if state.sword:
        hidden.add(("poScene", "buy"))
    if state.elf_companion:
        hidden.add(("elfScene", "accept"))
    return [
        action
        for action in cfg.SCENES[state.place]["actions"]
        if "label" in action and (state.place, action["id"]) not in hidden
    ]


def run_action(scene_id, action):
    state = st.session_state
    # a quick double tap may send a click from the previous scene, ignore it
    if state.place != scene_id or state.game_over:
        return
    state["counter"] += 1
    state["messages"] = []
    state["effects"] = []
    if "goto" in action:
        move_to(action["goto"])
    else:
        EFFECTS[(scene_id, action["id"])]()


def run_command(scene_id, input_key):
    """Callback of the text input: finds the action that player typed."""
    command = " ".join(st.session_state[input_key].lower().split()).strip(".!")
    st.session_state[input_key] = ""
    if command.startswith("go "):
        command = command[3:]
    if not command:
        return

    for action in cfg.SCENES[scene_id]["actions"]:
        if command == action["id"] or command in action.get("aliases", []):
            run_action(scene_id, action)
            return

    st.session_state["counter"] += 1
    st.session_state["messages"] = []
    st.session_state["effects"] = []
    options = ", ".join(action["id"] for action in visible_actions())
    if command == "help":
        say(f"Potential actions: {options}")
    else:
        say(f"You can't do that here. Potential actions: {options}", "warning")
