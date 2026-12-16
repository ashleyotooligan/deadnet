"""Draw six side-on ASCII sets. Edit the resulting .txt files directly or rebuild here."""
from pathlib import Path
from random import Random

ART = Path(__file__).resolve().parents[1] / "art"
W, H = 101, 37
rng = Random(404)


def put(x, y, text, transparent=False):
    for row, line in enumerate(text.splitlines(), y):
        for col, c in enumerate(line, x):
            if 0 <= row < H and 0 <= col < W and (not transparent or c != " "):
                grid[row][col] = c


def line(x, y, w, c):
    put(x, y, (c * w)[:w])


def box(x, y, w, h, top="=", side="|", fill=" "):
    line(x, y, w, "+" + top * (w - 2) + "+")
    for j in range(1, h - 1):
        put(x, y + j, side + fill * (w - 2) + side)
    line(x, y + h - 1, w, "+" + top * (w - 2) + "+")


def begin(inside=True):
    global grid
    grid = [[rng.choice("                     ..:") for _ in range(W)] for _ in range(H)]
    if not inside:
        return
    line(0, 0, W, "====[ ]==")
    for i in range(4, W, 23):
        put(i, 1, r"""|    |     |
|  .-'     |
|  | .-----'""")
        put(i+2, 4, "[-#####-]")
    for y in range(8, 29, 4):
        for x in range((y % 8) * 2, W, 16):
            put(x, y, ".---'  :  ----.")
    line(0, 29, W, "==")
    line(0, 30, W, "//  ")
    for i in range(4):
        for x in range(0, W, 17):
            put(x + rng.randrange(9), 32+i, rng.choice(["_..", "---", "::::", "==", ".."]))
    line(0, 36, W, "_____.")


def robot(name, x, floor=32):
    sprite = (ART / "robots" / f"{name}.txt").read_text().splitlines()
    for y, row in enumerate(sprite, floor - len(sprite) + 1):
        if row.strip():
            start = len(row) - len(row.lstrip())
            put(x+start-1, y, " " + row.strip() + " ")
    put(x, floor+1, ("[ " + name.upper() + " ]").center(18))


def dump(name):
    (ART / "rooms" / (name + ".txt")).write_text(
        "\n".join("".join(row) for row in grid) + "\n", encoding="ascii")


def rack(x, n):
    box(x, 6, 19, 23, "=", "|", ":")
    for j in range(5):
        y = 7 + j*4
        box(x+1, y, 17, 4, "-")
        put(x+2, y+1, f" {n}{j}  ::  o o * ")
        put(x+2, y+2, " ==  ii  [|||] ")
    put(x+1, 27, "[___]:::::[___]")


begin()
rack(0, 1)
rack(82, 2)
box(30, 2, 41, 5)
put(36, 4, "S W I T C H   / /   0 0 0 1")
put(19, 8, r"""   '------.     _      |   |   |___|           .------'
    '----.|   /   \    |  _|______|__     _    |.----'
  _______||  |  O  |   | |  .--.     |  /   \  ||_________
 |  _____||   \ _ /    | | | () |    | |  O  | ||______   |
 | |      '---._|     /  |  '--'     |  \ _ /  |       |  |
 | |   .--------'    /   |___________|    |    '---.   |  |
 |_|  /      .------'    _|_________|_    '----.    \  |__|""")
box(32, 15, 36, 14)
for i in range(3):
    put(34, 16+4*i, "|| o * o ::::     .----------. ||")
    put(34, 17+4*i, "|| % % % ###%     |  -"+str(i+1)+"-    | ||")
    put(34, 18+4*i, "||_______________ '----------' ||")
put(42, 26, r"""O   O  O  O   O
|   |  |  |   |
|   |  |  '---'
|   |  '----.  __
|   '-------|-'  \__
'-----------'""")
robot("pip", 12)
robot("knell", 68)
dump("exchange")

begin()
for i in range(4):
    x = 2+25*i
    box(x, 6, 22, 23, "=", "|", ":")
    box(x+2, 7, 18, 19, "-")
    put(x+3, 8, " T E L  /  0"+str(i+1))
    line(x+3, 9, 16, "-")
    put(x+4, 11, r"""  ___        _
 /###| .----| |
|#|--' | 123| |
|#|    | 456| |
|#|__  | 789| |
 \###| | *0#| |
  '--' '----'-'
   )     ( O )
   (      ---
   )______/
  ============""")
    if i == 2:
        for j in range(10):
            put(x+4, 11+j, "      ")
        put(x+4, 15, "  (( !")
    put(x+3, 27, " ////  ////  ///")
robot("knell", 16)
robot("moss", 65)
dump("booths")

begin()
for x in (4, 30, 67, 94):
    for j in range(28):
        put(x, j, "|:|")
    for j in (3, 12, 21):
        put(x-1, j, "[===]")
for j in range(4):
    y = 5+j*4
    line(0, y, W, "=")
    line(0, y+1, W, "--")
    for x in (8, 35, 62, 89):
        put(x, y, "[||]")
        put(x, y+1, "[||]")
put(37, 5, r"""        .-========-.
     .-'    ____    '-.
   .'     /      \     '.
  /   .--|   03   |--.   \
 |  .'    \______/    '.  |
 | |  \   |  |  |   /  | |
 | |   \  |  |  |  /   | |
 | |-----.------.----- | |
 | |     | ++++ |      | |
 | |-----'------'------| |
 | |   /  |  |  |  \   | |
 |  '.    |  |  |    .'  |
  \   '--------------'   /
   '.       __         .'
     '-.___________.-'""")
for j in range(24, H):
    for x in range(W):
        put(x, j, rng.choice("  - ~~~.._~"))
for x in (7, 69):
    line(x, 31, 26, "=")
    line(x, 32, 26, "#.")
robot("moss", 10, 30)
robot("hex", 73, 30)
dump("sump")

begin()
for i in range(5):
    x = i*21
    box(x, 6, 18, 24)
    for j in range(4):
        y = 7+5*j
        box(x+1, y, 16, 5, "-")
        put(x+4, y+1, f"[ BOX {i*4+j+1:02} ]")
        put(x+4, y+2, "  '===='")
        put(x+4, y+3, "    o")
put(42, 16, r"""___________________
\  /_/ /_/ /_/ /_/|
 \=---===========\/
 |  .---------.   |
 |  |   ???   |   |
 |  '---------'   |
 |     [===]      |
 '----------------'""")
robot("hex", 10)
robot("folio", 66)
dump("stacks")

begin()
box(29, 0, 43, 16)
for j, row in enumerate(["  ###    #####   ###    ####   ####",
                         " #   #   #    # #   #  #      #    ",
                         " ####    #####  #####   ###    ### ",
                         " #       #  #   #          #      #",
                         " #       #   #   ####  ####   #### "]):
    put(33, j+2, row)
for j in range(4):
    put(32, 9+j, " ---====--     #    :    ----===-- ")
put(29, 14, r""" ,----------------------------------------.
 | ____   _________________________   ___ |
 || -- | |  p r i n t  / 0 0 1 7  | | * ||
 ||____| '------------------------' |___||
 |========================================|
 |   (O)  (O)  (O)  (O)  (O)  (O)  (O)    |
 '---.------------------------------.-----'
     | :::::::::::::::::::::::::::: |
     |  ..      ..  _  _  ..  ..    |
     |   -----        ------        |
     |  --    --  #   --   --       |
     |   ------   #  --------       |
     |   ------        ---          |
     |  -------      --------       |
     |__________ o _________________|""")
for x in (4, 76):
    for j in range(6):
        box(x, 7+3*j, 20, 3, "-")
        put(x+1, 8+3*j, " ==========  # ## ")
robot("bit", 11)
robot("pip", 70)
dump("press")

begin(False)
for j in range(100):
    put(rng.randrange(W), rng.randrange(22), rng.choice(".+*. :"))
for x in range(0, W, 6):
    h = rng.randrange(3, 14)
    box(x, 29-h, 6, h, "-", "|")
    for j in range(h-2):
        put(x+1, 30-h+j, rng.choice(["[]  ", "[][]", "  []", " .  ", "::::"]))
line(0, 29, W, "====[ ]==")
for i in range(1, 10):
    line(48-i, 6+i*2, 1+i*2, "-")
    for j in range(2):
        put(48-i, 7+i*2+j, "/"+(" "*(i-1))+"|"+(" "*(i-1))+"\\")
put(33, 1, r""" .-'                        '-.
(       .-'          '-.       )
 (     (      ()        )     )
  '     '     ||       '     '
       _______##_______
       '------[]------'
             /||\
            / || \ """)
for j in range(17):
    put(32-j*2, 8+j//2, r"\_")
    put(64+j*2, 8+j//2, "_/")
put(43, 26, r"""[ ]======[ ]
|::: O ::: |
|__________|""")
line(0, 35, W, ".:~_-_")
robot("pip", 17)
robot("knell", 66)
dump("roof")

