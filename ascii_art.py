# ASCII pictures. A scene listed in SCENES (bottom of the file) is drawn instead of its image.
#
# A picture is a grid of 44 x 16 characters built from layers. A layer is a piece of text
# with a position and css classes, the classes (colours, animations) are defined in style.css.
# Streamlit draws the picture once, everything that moves is animated by the browser.
#
# Symmetrical things are drawn as a left half only, mirrored() adds the right one.

import html
import math

import streamlit as st

import game_config as cfg

WIDTH = 44
LINE_HEIGHT = 1.1  # the same value is used in style.css

MIRROR = str.maketrans("/\\()<>`'", "\\/)(><'`")


def mirrored(half):
    """Draw the right side of a picture from the left one (22 characters wide)."""
    lines = [line.ljust(WIDTH // 2) for line in half.strip("\n").split("\n")]
    return "\n".join((line + line[::-1].translate(MIRROR)).rstrip() for line in lines)


def sprite(text):
    """Remove line breaks that are there only to make the drawing readable in the code."""
    return text.strip("\n")


def layer(text, css, x=0, y=0, delay=0):
    # browsers and streamlit remove empty lines from the beginning, so we move the layer instead
    lines = text.split("\n")
    while not lines[0].strip():
        lines.pop(0)
        y += 1
    text = "\n".join(lines)
    style = f"left:{x}ch;top:{y * LINE_HEIGHT:.2f}em;animation-delay:{delay}s"
    return f'<pre class="{css}" style="{style}">{html.escape(text)}</pre>'


def group(layers, css):
    return f'<div class="layer-group {css}">{"".join(layers)}</div>'


def picture(scene_id):
    """Html of the current picture. Effects are short animations queued by game_def.play()."""
    description, content = SCENES[scene_id](st.session_state["effects"])
    # html has to change after every action, otherwise the browser would not replay animations
    return (
        f'<div class="ascii-frame" role="img" aria-label="{html.escape(description)}" '
        f'data-action="{st.session_state["counter"]}"><div class="ascii">{content}</div></div>'
    )


###############################################
#
#               SHEEP
#
################################################

SHEEP_WOOL = mirrored(r"""
            .-~~-.-~~~
          (
         (    .-~~~~~~
      __(   /'
     \__ `-|
        `-.|
          (|
         (  \
        (    `-.______
         (
          `-._.-~-._.-
            ||   ||
            ""   ""
""")

SHEEP_CURLS = mirrored(r"""

           @%&@@%&@%@&
          @&%@
         %@&



          @&
         &@%@
          %@&@%@&%@@&%
""")

SHEEP_EYES = {
    "calm": mirrored("                (o)"),
    "closed": mirrored("                `-'"),
    "annoyed": mirrored("               `-.\n                (-)"),
    "angry": mirrored("               `-._\n                (@)"),
}

SHEEP_MOUTHS = {
    "calm": mirrored("                     \\\n                    `-"),
    "annoyed": mirrored("                     \\\n                    --"),
    "teeth": mirrored("                     \\\n                  |VVV"),
    "angry": mirrored("                     \\\n                   .--"),
    "bite": mirrored("                 .----\n                 |VVVV\n                 |^^^^"),
}

GRASS = [
    r" \|/ ,  \|,   ./  \|/  , \|  ,|/ .  \|/ , |/",
    r" ,|/ .  ,|/   .|  ,|/  . ,|  .|, \  ,|/ . |,",
]


def sheep(effects):
    anger = st.session_state.sheep_anger
    if "bite" in effects:
        mood, eyes, mouth = "bites you", "angry", "bite"
    elif anger >= cfg.SHEEP_PATIENCE:
        mood, eyes, mouth = "is furious", "angry", "angry"
    elif anger == cfg.SHEEP_PATIENCE - 1:
        mood, eyes, mouth = "shows its teeth", "angry", "teeth"
    elif anger == cfg.SHEEP_PATIENCE - 2:
        mood, eyes, mouth = "is annoyed", "annoyed", "annoyed"
    else:
        mood, eyes, mouth = "is calm", "calm", "calm"

    body = [layer(SHEEP_CURLS, "curls", y=2), layer(SHEEP_WOOL, "wool", y=1)]
    if eyes == "calm":
        body.append(layer(SHEEP_EYES["calm"], "sheep-eyes eyes-open", y=5))
        body.append(layer(SHEEP_EYES["closed"], "sheep-eyes eyes-closed", y=5))
    else:
        body.append(layer(SHEEP_EYES[eyes], f"sheep-eyes {eyes}", y=4))
    body.append(layer(SHEEP_MOUTHS[mouth], f"sheep-mouth {mouth}", y=6 if mouth == "bite" else 7))

    movement = "lunge" if "bite" in effects else "bounce" if "pet" in effects else "breathe"
    content = [
        layer(text, "firefly", x, y, delay)
        for text, x, y, delay in [(".", 2, 2, 0), ("*", 5, 8, 1.2), (".", 1, 11, 2.1), ("*", 40, 1, 0.6), (".", 37, 10, 1.7), ("+", 42, 7, 2.6)]
    ]
    content.append(group(body, movement))
    content.append(layer(GRASS[0], "grass grass-a", y=14))
    content.append(layer(GRASS[1], "grass grass-b", y=14))
    content.append(layer("~^~" * 14 + "~^", "ground", y=15))
    if "coins" in effects:
        content += [layer("$", "coin", x, 6, delay) for x, delay in [(6, 0), (10, 0.25), (33, 0.1), (37, 0.35)]]
    return f"A woolly sheep in a meadow. It {mood}.", "".join(content)


###############################################
#
#               DRAGON
#
################################################

DRAGON_HEAD = mirrored(r"""
    ,
    |\
    | \\           ___
     \ \\      _.-'
      \ \\_.--'   /\
       '._   __   \ \|
         /  /  `-._\ \
        |  |       \ |
         \  `~~~~~~' |
          `\        /
            \   .  / _
             \   `(_/
             |`V--V-vv
""")

DRAGON_JAW = mirrored(r"""
              \ ^  ^ ^
               `-.____
""")

DRAGON_FIRE = mirrored(r"""
              )(*)()(
            (*)( )(*)(
          )(  )(*)( )(*
""")


def matrix(outline, first_row, holes):
    """Fill the inside of a drawing with zeros and ones, except for the holes."""
    rows = []
    for y, line in enumerate(outline.split("\n")):
        start = len(line) - len(line.lstrip())
        rows.append(
            "".join(
                str((x * 7 + y * 5 + x * y) % 3 % 2)
                if char == " " and y >= first_row and x > start and (x, y) not in holes
                else " "
                for x, char in enumerate(line)
            )
        )
    return "\n".join(rows)


# rows above the eyebrows are empty space between the horns
DRAGON_EYE_HOLES = {(x, 7) for x in (13, 14, 15, 28, 29, 30)}
DRAGON_MATRIX = matrix(DRAGON_HEAD, 5, DRAGON_EYE_HOLES)

# the dragon is a neural network: nodes go dark when it loses health
NEURONS = [(1, 6), (5, 8), (1, 10), (6, 11), (2, 13), (8, 14)]
SYNAPSES = r"""
  `.
    `.
    .'
  .'
   `-.
   .-'
  '-.
     `-
"""


def dragon(effects):
    health = st.session_state.dragon_hp / cfg.DRAGON_HP
    alive = health > 0

    nodes = [(x, y) for x, y in NEURONS] + [(WIDTH - 1 - x, y) for x, y in NEURONS]
    lit = math.ceil(len(nodes) * health)
    content = [layer(mirrored(SYNAPSES), "synapses", y=6)]
    for i, (x, y) in enumerate(nodes):
        content.append(layer("O" if i < lit else ".", "neuron" if i < lit else "neuron off", x, y, i * 0.3))

    body = [layer(DRAGON_MATRIX, "matrix"), layer(DRAGON_HEAD, "scales")]
    if alive:
        body.append(layer(mirrored("             <|>"), "dragon-eyes", y=7))
    else:
        body.append(layer(mirrored("             x_x"), "dragon-eyes off", y=7))
    if "fire" in effects:
        body.append(layer(DRAGON_JAW, "scales jaw-opens", y=13))
        body.append(layer(DRAGON_FIRE, "fire", y=13))
    else:
        body.append(layer(DRAGON_JAW, "scales" + (" jaw" if alive else ""), y=13))

    movement = "breathe" if alive else "dead"
    if "hit" in effects:
        movement += " shake"
    content.append(group([group(body, movement)], ""))

    if "hit" in effects:
        content += [layer("/", "slash", 30 - 2 * i, 2 + i, i * 0.02) for i in range(10)]
    if "magic" in effects:
        content += [
            layer(text, "magic", x, y, delay)
            for text, x, y, delay in [("*", 12, 3, 0.2), ("+", 31, 5, 0.3), ("*", 22, 8, 0.4), ("+", 14, 10, 0.5), ("*", 29, 11, 0.35)]
        ]
    state = "breathes fire at you" if "fire" in effects else "stares at you" if alive else "is dead"
    return f"Head of a horned dragon made of a neural network. It {state}.", "".join(content)


def sprinkle(css, items):
    """Many small layers at once, items are (text, x, y, delay)."""
    return [layer(text, css, x, y, delay) for text, x, y, delay in items]


###############################################
#
#               FOREST CROSSROADS
#
################################################

TREE_BIG = sprite(r"""
    ^
   /^\
  /^^^\
   /^\
  /^^^\
 /^^^^^\
  /^^^\
 /^^^^^\
/^^^^^^^\
""")

TREE_SMALL = sprite(r"""
  ^
 /^\
/^^^\
""")

SIGNPOST = sprite(r"""
 .--------||
<  FIELDS ||
 `--------||--------.
          ||  CAVES  >
          ||--------'
          ||
          ||
""")


def forest(effects):
    content = [layer(".-.\n ) )\n`-'", "moon", 20, 1)]
    content += sprinkle("firefly", [(".", 13, 0, 0), ("*", 28, 1, 1.1), (".", 33, 0, 2), (".", 9, 2, 1.6)])
    for x, delay in [(10, 0), (15, -2), (24, -1), (29, -3)]:
        content.append(layer(TREE_SMALL, "tree far", x, 3, delay))
        content.append(layer("|", "trunk far", x + 2, 6))
    for x, delay in [(0, -1), (35, -2.5)]:
        content.append(layer(TREE_BIG, "tree", x, 3, delay))
        content.append(layer("| |\n|_|", "trunk", x + 3, 12))
    content.append(layer(SIGNPOST, "wood", 11, 7))
    content.append(layer(" /   :   \\\n/    :    \\", "path", 17, 14))
    content.append(layer(GRASS[0][:17], "grass grass-a", 0, 14))
    content.append(layer(GRASS[1][:17], "grass grass-b", 0, 14))
    content.append(layer(GRASS[0][27:], "grass grass-a", 28, 14))
    content.append(layer(GRASS[1][27:], "grass grass-b", 28, 14))
    content += sprinkle("firefly", [("*", 13, 12, 0.5), (".", 27, 13, 1.4), ("*", 31, 12, 2.3), (".", 17, 13, 1.9)])
    return "Forest crossroads at night. A signpost points to the fields and to the caves.", "".join(content)


###############################################
#
#               CAVE
#
################################################

CAVE_ROCK = mirrored(r"""
               _.-^~~-
          _.-^~   .   _
       .-'   .  _    '
     .'  _   .-~~~~~~~~
    /  .   .'
   /  '  ./
  / .   '|
 |    .  |
 |  '    |
 | .   . |
 |   '  /|
 |  .  / |
 | '  |  |
/    .|   \
""")

CAVE_STALACTITES = mirrored(r"""
             V v  \|
             '    '
""")


def cave(effects):
    content = [layer(CAVE_ROCK, "rock"), layer(CAVE_STALACTITES, "rock", y=4)]
    content.append(layer("::\n::\n..", "glimmer", 21, 4))
    content += sprinkle("drip", [("'", 14, 6, 0), ("'", 29, 6, 1.7)])
    # if you stare into the abyss...
    content.append(layer(" .-----.  .-----.\n(  (@)  )(  (@)  )\n `-----'  `-----'", "abyss", 13, 8))
    content += sprinkle("eyes-in-dark", [("o o", 12, 12, 0), ("o o", 28, 12, 1.3), ("..", 21, 13, 2.2)])
    content.append(layer("/\\^.^/\\", "bat", 18, 7))
    content.append(layer("~-" * 11 + "~", "ground-rock", 11, 14))
    return "Entrance to a dark cave. Something inside stares back at you.", "".join(content)


###############################################
#
#               PRODUCT MANAGER
#
################################################

MANAGER = sprite(r"""
    .-----.
   /~~~~~~~\
   |       |
    \  _  /
  .--`---'--.
 /  /     \  \
|  |  P M  |  |
 \_|_______|_/
 (_____|_____)
""")

FLAMES = [
    sprite(r"""
      (
    )  )
   ( (  )
  ) )( ( (
 (_(__)_)_)
"""),
    sprite(r"""
     )
    ( (
   )  ) )
  ( ()  (
 (_)_(_)_)
"""),
]

SWORD = sprite(r"""
 ^
| |
| |
| |
| |
""")


def campfire(effects):
    has_sword = st.session_state.sword
    words = "keep left to find exit" if has_sword else "30 gold feels right..."
    content = sprinkle("firefly", [(".", 30, 1, 0), ("*", 36, 0, 1.2), (".", 41, 3, 2.1), (".", 33, 3, 0.7)])
    content.append(layer(f".{'-' * 24}.\n| {words} |\n`-----v{'-' * 18}'", "speech", 2, 1))
    content.append(layer(MANAGER, "manager", 2, 5))
    content.append(layer("o - o", "manager-eyes eyes-open", 7, 7))
    content.append(layer("- - -", "manager-eyes eyes-closed", 7, 7))
    content.append(layer(FLAMES[0], "flame grass-a", 20, 8))
    content.append(layer(FLAMES[1], "flame flame-b grass-b", 20, 8))
    content.append(layer("=>===X===<=", "wood", 20, 13))
    content += sprinkle("spark", [("*", 23, 8, 0), (".", 26, 8, 0.6), ("'", 28, 8, 1.1), (".", 22, 8, 1.5)])
    if not has_sword or "sword" in effects:
        taken = " taken" if has_sword else ""
        sword = [layer(SWORD, "blade", 36, 6), layer("--=+=--", "hilt", 34, 11), layer("#\no", "hilt", 37, 12)]
        content.append(group(sword, "sword" + taken))
    content.append(layer("_.-" * 14 + "_.", "ground-rock", 0, 14))
    return f'Product manager sits by a campfire and says: "{words}"', "".join(content)


###############################################
#
#               SOUTH PATH
#
################################################

CANOPY = mirrored(r"""
%&@%&%@&%@&@%&%@&%&
&%@&%&@%&%@&%&@%&'
@&%&@%&@%&'&%@&'
'&%@&%'`%&' `'
""")

TRUNKS = mirrored(r"""
 |  . |   ||
 | '  |   ||
 |  ' |   ||
 | .  |   ||
 |  . |  /__\
 | '  |
 |  ' |
 | .  |
/ .  ' \
""")

PATH = mirrored(r"""
                     /
                   .'
                  /
                .'
               /
             .'   .
            /
          .'    .
""")

SHADOW = sprite(r"""
 .-.
(:::)
 :::
 / \
""")


def south_path(effects):
    content = [layer(CANOPY, "leaves"), layer(TRUNKS, "trunk", y=4), layer(PATH, "path", y=8)]
    content.append(layer("*", "wisp", 21, 6))
    content.append(layer(SHADOW, "shadow", 9, 8))
    content += sprinkle("eyes-in-dark", [("o o", 13, 5, 0), ("o o", 28, 6, 1.5), ("..", 15, 8, 2.5)])
    content += sprinkle("leaf", [("&", 10, 4, 0), ("%", 17, 3, 2.2), ("&", 27, 3, 1.1), ("%", 33, 4, 3.4)])
    for x in (0, 35):
        content.append(layer(",|/ .  ,|", "grass grass-a", x, 14, 0))
        content.append(layer("\\|, . \\| ", "grass grass-b", x, 14, 0))
    return "A path between tall trees. Shadows move in the dark and a light glows far away.", "".join(content)


###############################################
#
#               ELF SORCERESS
#
################################################

ELF_HAIR = mirrored(r"""
                 .-~~~
              .-~((()(
            .~(()((~~~
           /(()~'
           (()
           ((


         (()(
        (()((
        ()((()(
       (()((()(
       ()((()((
      (()((()
      ()((
""")

ELF_FACE = mirrored(r"""
      ,       /
      |`-._   |
       \ ` `-.|
        `-._ (|
              \
               \
                `.
                  `-._
                   |
""")

ELF_DRESS = mirrored(r"""
                _.-|
           .-~'`    \
          /   .   *  `
""")

ELF_EYES = {
    "open": mirrored("                (O)"),
    "closed": mirrored("                `-'"),
}


def elf(effects):
    joined = st.session_state.elf_companion
    content = [
        layer(ELF_HAIR, "hair"),
        layer(ELF_FACE, "skin", y=4),
        layer(ELF_DRESS, "dress", y=13),
        layer(mirrored("                   --<"), "tiara", y=3),
        layer(mirrored("                .--"), "hair", y=5),
        layer(ELF_EYES["open"], "elf-eyes eyes-open", y=6),
        layer(ELF_EYES["closed"], "elf-eyes eyes-closed", y=6),
        layer("..", "skin", 21, 8),
        layer(mirrored("                   `._") if joined else mirrored("                    `-"), "lips", y=9),
    ]
    content += sprinkle(
        "rune",
        [("*", 2, 13, 0), ("+", 4, 9, 1.4), (".", 1, 6, 2.6), ("+", 41, 12, 0.8), ("*", 39, 8, 2), (".", 42, 5, 3.1)],
    )
    if "joined" in effects:
        content += sprinkle(
            "magic",
            [("*", 5, 3, 0), ("+", 10, 1, 0.15), ("*", 33, 1, 0.3), ("+", 38, 3, 0.45), ("*", 4, 11, 0.3), ("*", 39, 11, 0.1)],
        )
        content += sprinkle("heart", [("<3", 3, 9, 0), ("<3", 39, 9, 0.3)])
    state = "smiles, she is your companion" if joined else "looks straight into your soul"
    return f"A red-haired elf sorceress with pointed ears. She {state}.", "".join(content)


###############################################
#
#               LIBRARY
#
################################################

SHELF = "\n".join(["============="] + ["||         ||", "||         ||", "||=========||"] * 5)
BOOK_SHAPES = "H|I#|[H]|I=H|#I"


def books(color, x, seed):
    """All books of one color from a bookshelf, every third line is a board."""
    rows = []
    for shelf in range(5):
        row = ""
        for slot in range(9):
            shape = BOOK_SHAPES[(slot * 4 + shelf * 7 + seed) % len(BOOK_SHAPES)]
            row += shape if (slot * 3 + shelf + seed) % 4 == color else " "
        rows += [row, row, ""]
    return layer("\n".join(rows), f"book-{color}", x, 1)


OPEN_BOOK = mirrored(r"""
               _.--._
              |      `
              |      |
              |      |
              |_.--._|
               `-----\
""")

BOOK_TEXT = mirrored(r"""
                ~~~~
                ~~~
                ~~~~
""")

PEDESTAL = mirrored(r"""
                  )
                  |
                __|___
               |______
""")


def library(effects):
    content = []
    for x, seed in [(0, 0), (31, 2)]:
        content.append(layer(SHELF, "wood", x, 0))
        content += [books(color, x + 2, seed) for color in range(4)]
    content.append(layer("st.docs()", "book-title", 17, 3))
    content.append(layer(mirrored("               \\  \\  |"), "rays", y=5))
    content.append(layer(OPEN_BOOK, "open-book", y=6))
    content.append(layer(BOOK_TEXT, "book-title", y=7))
    content.append(layer(PEDESTAL, "rock", y=12))
    content += sprinkle(
        "rune", [("*", 15, 5, 0), (".", 19, 5, 1.1), ("+", 23, 5, 2.2), ("*", 28, 5, 0.7), (".", 26, 5, 2.9)]
    )
    return "A library hidden in the dragon vault. An open book glows between the shelves.", "".join(content)


SCENES = {
    "introScene": forest,
    "sheepScene": sheep,
    "caveScene": cave,
    "poScene": campfire,
    "dragonScene": dragon,
    "southpathScene": south_path,
    "elfScene": elf,
    "libraryScene": library,
}
