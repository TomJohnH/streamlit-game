import json

import streamlit as st
import streamlit.components.v1 as components

import game_def
import game_scenes

# -------------- app config ---------------

st.set_page_config(page_title="StreamlitLand Adventure RPG", page_icon="🐲", layout="wide")

with open("style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ----------------- game ------------------

game_def.init_state()

if st.session_state.name:
    game_scenes.draw_scene()
    screen = st.session_state.place
else:
    game_scenes.start_screen()
    screen = "start"

# This script:
# 1. scrolls to the top when player enters a new scene
# 2. focuses the text input, but only on devices with a mouse. On phones it would open the keyboard
# The counter is required - without a change in the html streamlit would not run the script again

components.html(
    f"""
    <script>
        // action number {st.session_state.counter}
        const page = window.parent;
        const screen = {json.dumps(screen)};
        if (page.streamlitLandScreen !== screen) {{
            page.streamlitLandScreen = screen;
            const main = page.document.querySelector('[data-testid="stMain"]');
            if (main) main.scrollTo(0, 0);
        }}
        if (page.matchMedia("(hover: hover) and (pointer: fine)").matches) {{
            const input = page.document.querySelector("input[type=text]");
            if (input) input.focus({{preventScroll: true}});
        }}
    </script>
    """,
    height=0,
)
