import base64
import html

import streamlit as st

import ascii_art
import game_config as cfg
import game_def

###############################################
#
#               SCREEN ELEMENTS
#
#  Every scene is drawn by the same code, the content comes from game_config.SCENES
#
################################################


def start_screen():
    st.title("Welcome to StreamlitLand, adventurer!")
    with st.form("start_form", border=False):
        st.text_input("State your name", key="name_input", max_chars=30, placeholder="Adventurer")
        st.form_submit_button(
            "⚔️ Start the game", on_click=game_def.start_game, type="primary", use_container_width=True
        )
    st.caption("Create your own adventure visit [GitHub](https://github.com/TomJohnH/streamlit-dungeon)")


def status_bar():
    state = st.session_state
    stats = [("❤️", "Health", state.health), ("💙", "Mana", state.mana), ("💰", "Gold", state.gold)]
    items = "".join(f'<span title="{name}">{icon} {value}</span>' for icon, name, value in stats)
    if state.sword:
        items += '<span title="Sword equipped">🗡️</span>'
    if state.elf_companion:
        items += '<span title="Elf sorceress is with you">🧝‍♀️</span>'
    with st.container(key="status"):
        st.markdown(f'<div class="status-bar">{items}</div>', unsafe_allow_html=True)


@st.cache_data
def image_as_url(path):
    # lets us use a local image inside html
    with open(path, "rb") as f:
        return "data:image/gif;base64," + base64.b64encode(f.read()).decode()


def story(scene, returning):
    cat = f'<img src="{image_as_url(cfg.CAT_IMAGE)}" class="image" alt="">'
    if returning:
        body = f"<p>{scene['return_text']}</p>"
    else:
        # name is typed by the player so it has to be escaped
        body = f"<p>{scene['lead'].format(name=html.escape(st.session_state.name))}</p>"
        if "rest" in scene:
            # full text on computers, "read more" on phones - switched in style.css
            body += f'<p class="rest-desktop">{scene["rest"]}</p>'
            body += f'<details class="rest-phone"><summary>Read more</summary><p>{scene["rest"]}</p></details>'
    title = f'<div class="scene-title">{scene["title"]}</div>'
    st.markdown(f'<div class="fantasy-container">{cat}{title}{body}</div>', unsafe_allow_html=True)


def dragon_health():
    hp = st.session_state.dragon_hp
    st.markdown(
        f'<div class="enemy">🐉 Dragon {hp} / {cfg.DRAGON_HP}'
        f'<div class="enemy-bar"><div style="width:{100 * hp / cfg.DRAGON_HP:.0f}%"></div></div></div>',
        unsafe_allow_html=True,
    )


def messages():
    boxes = {"info": st.info, "success": st.success, "warning": st.warning, "error": st.error}
    with st.container(key="messages"):
        for kind, text in st.session_state["messages"]:
            boxes[kind](text)


def action_buttons(scene_id):
    with st.container(key="actions"):
        for action in game_def.visible_actions():
            st.button(
                action["label"],
                key=f"{scene_id}_{action['id']}",
                on_click=game_def.run_action,
                args=(scene_id, action),
                use_container_width=True,
            )


def command_input(scene_id):
    key = f"{scene_id}_command"
    st.text_input(
        "Or type a command",
        key=key,
        placeholder='for example "help"',
        on_change=game_def.run_command,
        args=(scene_id, key),
    )


def game_credits():
    st.success("Thank you for playing StreamlitLand Adventure RPG!")
    st.info("If you liked the game you can like ❤️ the community post and share it 🙂")
    st.caption("Credits: Created by @TomJohn. Top players: knight @Courtland_Goldengate")


###############################################
#
#               SCENE
#
################################################


def draw_scene():
    state = st.session_state
    scene_id = state.place
    scene = cfg.SCENES[scene_id]

    # sorceress repeats her story until she joins the party
    known = state.elf_companion if scene_id == "elfScene" else state.visits[scene_id] > 1
    returning = known and "return_text" in scene

    status_bar()

    # on phones the right column goes below the left one
    col1, col2 = st.columns(2, gap="medium")
    with col1:
        if scene_id in ascii_art.SCENES:
            st.html(ascii_art.picture(scene_id))
        else:
            st.image(scene["image"], use_container_width=True)

        if scene_id == "dragonScene" and state.sword:
            dragon_health()

        if state.game_over:
            messages()
            st.error("Unfortunately this is where your adventure ends. But could you have done something differently?")
            st.button("🔄 Try again", on_click=game_def.restart, type="primary", use_container_width=True)
        else:
            # messages are below the buttons, so the buttons never move
            action_buttons(scene_id)
            messages()

    with col2:
        story(scene, returning)
        if scene_id == "libraryScene":
            st.snow()
            game_credits()
        elif not state.game_over:
            command_input(scene_id)
            audio = scene.get("return_audio") if returning else scene.get("audio")
            if audio:
                st.audio(audio, format="audio/mpeg")
