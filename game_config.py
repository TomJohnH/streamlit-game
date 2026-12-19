# All scene texts and actions live here. To add a room, add an entry to SCENES.
#
# Scene fields:
#   title        name displayed under the picture
#   image        picture, used only if the scene has no drawing in ascii_art.SCENES
#   audio        narration (optional)
#   lead         beginning of the story, always visible
#   rest         remaining part of the story, folded on phones (optional)
#   return_text  shorter text used when player already knows the place (optional)
#   return_audio narration for return_text (optional)
#   actions      things player can do, every action is both a button and a command
#
# Action fields:
#   id       name of the action, also works as a typed command
#   label    text on the button, leave it out to make the action "typed only"
#   aliases  other commands that trigger the same action
#   goto     scene to move to. Actions without "goto" are handled in game_def.EFFECTS

START_SCENE = "introScene"

START_HEALTH = 100
START_MANA = 80
START_GOLD = 5

SWORD_PRICE = 30
# four safe pets always give enough gold for the sword, the fifth one is pure greed
SHEEP_GOLD = (7, 9)
SHEEP_PATIENCE = 5
SHEEP_BITE = 50

DRAGON_HP = 40
PLAYER_DAMAGE = (5, 10)
DRAGON_DAMAGE = (0, 8)
ELF_DAMAGE = (3, 6)
ELF_MANA_COST = 10

CAT_IMAGE = "images/cat.gif"

SCENES = {
    "introScene": {
        "title": "Enchanted forest",
        "image": "images/intro.png",
        "audio": "audio/intro.mp3",
        "lead": "Welcome, {name}, to a fantastical realm of mystery and wonder. The path that brought you here has been long and winding - the decisions you've made throughout your life have led you here.",
        "rest": "Now is the time to choose your path with caution and care, for the fate of this realm is in your hands. From the mystical fields of the west, to the dark caves of the east, this world awaits your exploration. But beware, for dangerous creatures and ancient magic lurk around every corner. May fortune be on your side as you embark on this journey.",
        "return_text": "You are back at the enchanted forest. Fields lie to the west, caves to the east, and a path leads south.",
        "actions": [
            {"id": "west", "label": "⬅️ West: fields", "aliases": ["left"], "goto": "sheepScene"},
            {"id": "east", "label": "➡️ East: caves", "aliases": ["right"], "goto": "caveScene"},
            {"id": "south", "label": "⬇️ South: forest path", "aliases": ["down"], "goto": "southpathScene"},
        ],
    },
    "sheepScene": {
        "title": "Magical sheep",
        "image": "images/sheep.jpg",
        "audio": "audio/sheep.mp3",
        "lead": "You see a sheep grazing in a grassy meadow. A gentle mist hangs in the air, and a mystical glow surrounds the area. As you approach the sheep, you notice a magical aura emanating from it. Go on, try to pet it.",
        "actions": [
            {"id": "pet", "label": "🐑 Pet the sheep"},
            {"id": "back", "label": "↩️ Back to the forest", "aliases": ["right", "east"], "goto": "introScene"},
            {"id": "left", "aliases": ["west"]},
        ],
    },
    "caveScene": {
        "title": "Dark cave",
        "image": "images/cave.jpg",
        "audio": "audio/cave.mp3",
        "lead": "After walking for 2 hours through the enchanted forest, you stumble across a mysterious cave. Legends say that if you stare into the abyss, the abyss will stare back at you.",
        "rest": "A faint glimmer of light seems to be emanating from the depths of the cave. An eerie chill runs down your spine as you walk closer, but you can't help but be curious of the unknown. Are you brave enough to enter the depths of this mysterious cave, despite the fear of the unknown darkness?",
        "return_text": "You are back at the cave. The light still glimmers somewhere above.",
        "actions": [
            {"id": "up", "label": "⬆️ Up: towards the light", "goto": "poScene"},
            {"id": "back", "label": "↩️ Back to the forest", "aliases": ["west"], "goto": "introScene"},
        ],
    },
    "poScene": {
        "title": "Product manager's hideout",
        "image": "images/po.jpg",
        "audio": "audio/po.mp3",
        "lead": "In the dark, you see a young man. He was once a renowned product manager, who worked diligently to make the world a better place. But one day, he was attempting to add comments to Jira, when suddenly, something went wrong and his work didn't save.",
        "rest": "As a result, he was cursed to sell swords in a mystical land, far away from his home. He mutters that the price of 30 gold feels right, and then he offers a warning - if you go right, you will meet a dangerous dragon. He reminds you to keep left if you want to find the exit.",
        "actions": [
            {"id": "buy", "label": f"🗡️ Buy sword ({SWORD_PRICE} gold)", "aliases": ["buy sword", "sword"]},
            {"id": "left", "label": "⬅️ Left", "goto": "dragonScene"},
            {"id": "back", "label": "↩️ Back to the cave", "aliases": ["right", "down"], "goto": "caveScene"},
        ],
    },
    "dragonScene": {
        "title": "Dragon's lair",
        "image": "images/NNdragon.png",
        "audio": "audio/dragon.mp3",
        "lead": "Oh no! PM was wrong about going left! It's a Neural Network AI Deep Learning Big Data Generated Dragon! (NNADLBDGD)",
        "actions": [
            {"id": "fight", "label": "⚔️ Fight", "aliases": ["attack"]},
            {"id": "up", "label": "⬆️ Up: dragon vault"},
            {"id": "back", "label": "↩️ Retreat", "aliases": ["flight", "run"], "goto": "poScene"},
        ],
    },
    "southpathScene": {
        "title": "South path",
        "image": "images/southpath_small.png",
        "audio": "audio/south.mp3",
        "lead": "As you embark on your journey, you find yourself walking south through the enchanted forest. The air is thick with magic, and the trees tower above you like guardians of the land.",
        "rest": "The forest floor is soft and cushioned with fallen leaves and moss, and the rustling of leaves and chirping of creatures fill the air. Every step you take feels like you're entering deeper into a world of mystery and wonder. The further you venture, the more you begin to sense that you are not alone. Shadows dart between trees, and the occasional eerie howl sends shivers down your spine. This enchanted forest is full of secrets waiting to be uncovered, and you are determined to find them all.",
        "actions": [
            {"id": "south", "label": "⬇️ South: go deeper", "aliases": ["down"], "goto": "elfScene"},
            {"id": "back", "label": "↩️ Back to the crossroads", "aliases": ["north", "up"], "goto": "introScene"},
        ],
    },
    "elfScene": {
        "title": "Elf sorceress",
        "image": "images/elf.png",
        "audio": "audio/elf1.mp3",
        "lead": "As you journey through the fantastical land, you come across a red-haired elf sorceress. She is poised and graceful, with piercing blue eyes that seem to look straight into your soul. She offers to assist you on your journey, and you can feel that her magic could prove invaluable.",
        "rest": "Her movements are fluid and almost dance-like, as she casts spell after spell with ease. Her power is palpable, and it is clear that she is not someone to be trifled with. She speaks to you in a voice that is both musical and commanding, and you can tell that she is a being of great wisdom and knowledge. She tells you that she has been watching you, and that she senses that you are destined for great things.",
        "return_text": 'Sorceress says: "We should go back."',
        "return_audio": "audio/elf2.mp3",
        "actions": [
            {"id": "accept", "label": "🤝 Accept her help", "aliases": ["yes"]},
            {"id": "back", "label": "↩️ Back north", "aliases": ["north", "up"], "goto": "southpathScene"},
        ],
    },
    "libraryScene": {
        "title": "Dragon vault",
        "image": "images/library.jpg",
        "lead": "Congratulations {name}! You enter the dragon vault, but instead of gold, you find a Streamlit documentation library! All the power is now in your hands.",
        "rest": "Would you make the documentation available for others? Or keep it only for yourself and make the sickest app in the world? The possibilities offered by Streamlit amaze you. One man once said that with great power comes great responsibility (he was talking to a spider, but whatever). Use your new power wisely.",
        "actions": [{"id": "restart", "label": "🔄 Play again"}],
    },
}
