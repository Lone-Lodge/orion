"""Those one meets in Darkwood: the robbers, the men of the host, and what comes out of the rot with its king. The bodies are free models by others
(names and licences in kits/horde/README.md); the bones, the weapons, the roots and the colours are laid on here."""
import numpy as np

import figures as F
from figures import FOUND, INDEX, NAMES, Figure, branch, mix, rough as uneven, step, strands
from found import Found, Piece, as_a_sword, boned, ends_of, held_by, in_hand, islands, turn_to


def of_found(library, name, tall, where, change, most, seed=5, without=(), firmly={}, only=None, aside=0., aims={}, wide={}, fine={}, beside=(), **more):
    """A figure in the body `name`. `firmly`: what of it one bone holds alone, by the name of its material."""
    f = Figure(library, {}, seed); f.moss, f.heart, f.heart_size = -2, np.zeros(3), 0
    body = Found(f"{FOUND}/figures/{name}.glb", tall, without, most=most, beside=tuple(firmly) + beside, fine=fine, **more); body.v[:, 0] += aside * tall
    boned(f, body, where, wide, aims); holds = held_by(body.v, body.t, NAMES, f.here, ends_of(f), f.wide, only=only)[0]
    for i, n in enumerate(body.names):
        for word, bone in firmly.items():
            if word in n: holds[np.unique(body.t[body.m == i])] = np.eye(len(NAMES))[INDEX[bone]]
    f.pieces.append(Piece(body, holds, change)); return f


def thicker(f, word, bone, much):
    """What it holds is made for a smaller hand."""
    p = f.pieces[0]; i = p.f.names.index(next(n for n in p.f.names if word in n)); mine = np.unique(p.t[p.f.m == i]); p.v[mine] = f.at(bone) + (p.v[mine] - f.at(bone)) * much; return f


def apart(tall, *line, behind=0.):
    """Arms that hang close by the body: what is outside of `line`, height and how far out in parts of the height, is theirs, and what is inside is not.
    `behind`: how much more of it is theirs the further back it is, for one who holds his arms behind him."""
    line = np.array(sorted(line)) * tall; arms = np.array([n[:-2] in ("arm", "fore", "hand", "grip", "curl") for n in NAMES])

    def only(v, d):
        low = v[:, 1] < line[-1, 0]; out = np.abs(v[:, 0]) - behind * (v[:, 2] + .055 * tall) > np.interp(v[:, 1], line[:, 0], line[:, 1], left=9)
        d[np.ix_(low & out, ~arms)] = 99; d[np.ix_(low & ~out, arms)] = 99
    return only


def dulled(c, much, dark, tint=(1, 1, 1)):
    grey = c.mean(1, keepdims=True); return (grey + (c - grey) * much) * dark * np.array(tint)


def with_sword(f, long, dark=.6):
    r = f.rest[INDEX["grip_r"]] + [0, -.028, 0]; sword = as_a_sword(Found(f"{FOUND}/figures/sword.glb", 1.), r, long)

    def worn(P, of, c, rough, metal, glow):
        rust = step(.50, .72, uneven(P * [1, 1, .6], 26)); return mix(c * dark, np.array([.20, .11, .07]), rust * .7), np.clip(rough + .25 * rust, .3, 1), metal * (1 - .8 * rust), glow
    f.pieces.append(Piece(sword, in_hand(f, sword), worn)); return f


def robber(library):
    """One of those who wait by the road, in what he took from those who came: a dented helm with mail over the mouth, plates of leather and a worn sword."""
    where = {"hips": (0, .53, .010), "waist": (0, .59, .012), "belly": (0, .65, .010), "chest": (0, .71, .005), "neck": (0, .845, .0), "head": (0, .885, .005), "shoulder": (.020, .82, -.005), "arm": (.112, .795, -.010), "fore": (.176, .655, -.010),
             "hand": (.226, .505, .015), "grip": (.240, .455, .032), "curl": (.236, .42, .036), "thigh": (.052, .515, .0), "shin": (.068, .285, -.008), "foot": (.085, .055, -.035), "toes": (.092, .02, .035)}

    def change(P, of, c, rough, metal, glow):
        mud = step(.60, .05, P[:, 1]) * (.3 + uneven(P, 8)); return mix(dulled(c, .75, .72) * (1 - .42 * np.clip(metal, 0, 1))[:, None], np.array([.20, .165, .125]), np.clip(mud, 0, .8)), np.clip(rough + .12, .3, 1), metal, glow
    return with_sword(of_found(library, "guard", 1.80, where, change, 17000, only=below_the_knee(1.80)), .92)


HELM_TALL, HELM_AT = .300, (.0, .108, .022)


def brute(library):
    """The one who leads them: a rusty helm, a shoulder of hardened leather and a broad axe."""
    from found import turn_to
    where = {"hips": (.010, .525, -.02), "waist": (.010, .585, -.025), "belly": (.010, .645, -.03), "chest": (.010, .715, -.04), "neck": (.010, .835, -.045), "head": (.013, .875, -.028), "shoulder": (.022, .815, -.045),
             "arm_l": (.120, .800, -.050), "fore_l": (.155, .650, -.035), "hand_l": (.182, .490, -.010), "grip_l": (.184, .455, .005), "curl_l": (.180, .430, .012),
             "arm_r": (.105, .800, -.050), "fore_r": (.165, .665, -.010), "hand_r": (.172, .790, .072), "grip_r": (.150, .838, .092), "curl_r": (.135, .845, .100),
             "thigh_l": (.068, .50, -.02), "thigh_r": (.048, .50, -.02), "shin_l": (.088, .27, -.045), "shin_r": (.063, .27, -.045), "foot_l": (.100, .06, -.065), "foot_r": (.070, .06, -.065), "toes_l": (.112, .02, .0), "toes_r": (.105, .02, .0)}
    axe = Found(f"{FOUND}/figures/viking.glb", 1., only=("01___",)); v = axe.v - axe.v.mean(0); way = np.linalg.svd(v[::3], full_matrices=False)[2][0]
    # The blade is behind his shoulder, and is to come before him.
    if way[2] > 0: way = -way

    def change(P, of, c, rough, metal, glow):
        skin = np.char.startswith(of.astype(str), "08"); mud = step(.60, .05, P[:, 1]) * (.3 + uneven(P, 8))
        c = np.where(skin[:, None], dulled(c, .9, 1.25), dulled(c, .8, 1.35)); return mix(c, np.array([.20, .165, .125]), np.clip(mud, 0, .8)), np.where(skin, .55, np.clip(rough + .12, .3, 1)), metal, glow
    f = thicker(of_found(library, "viking", 1.86, where, change, 18000, without=("02___",), firmly={"01___": "hand_r"}, aims={"_r": way}, fine={"08": 3}), "01___", "grip_r", 1.3)
    # A helm he took from one of the host, too large for most and right for him.
    helm = Found(f"{FOUND}/figures/saxon.glb", HELM_TALL, only=("Helmet",), most=5000); low, high = helm.v.min(0), helm.v.max(0); helm.v = (helm.v - (low + high) / 2) + f.at("head") + np.array(HELM_AT)

    def battered(P, of, c, rough, metal, glow):
        rust = step(.45, .70, uneven(P, 20)); return mix(dulled(c, .5, .40), np.array([.17, .10, .065]), rust * .7), np.clip(rough + .2 + .2 * rust, .4, 1), metal * (1 - .7 * rust), glow
    f.pieces.append(Piece(helm, np.tile(np.eye(len(NAMES))[INDEX["head"]], (len(helm.v), 1)), battered)); return f


SAXON = {"hips": (0, .53, .0), "waist": (0, .59, .0), "belly": (0, .65, .0), "chest": (0, .72, -.01), "neck": (0, .835, -.012), "head": (0, .875, .005), "shoulder": (.025, .82, -.012), "arm": (.110, .82, -.012), "fore": (.245, .817, -.014), "hand": (.375, .815, -.010),
         "grip": (.435, .815, -.004), "curl": (.455, .80, .010), "thigh": (.048, .51, .0), "shin": (.050, .27, .0), "foot": (.045, .06, -.020), "toes": (.047, .02, .050)}
MEN_TALL = 1.78


def on_shield(P, c, kind):
    """The front of a round shield as its owner has painted it, long ago: in quarters, with a cross, or in stripes. Where blows have come the wood is bare."""
    mid = (P.min(0) + P.max(0)) / 2; y, z = (P[:, 1] - mid[1]), (P[:, 2] - mid[2]); wide = max(np.abs(y).max(), 1e-6); y, z = y / wide, z / wide
    red, bone, coal, ochre, green = (np.array(x) for x in ((.35, .125, .095), (.54, .49, .40), (.13, .125, .13), (.45, .345, .19), (.165, .205, .16)))
    if kind == 0: on = (y * z > 0); one, two = red, bone
    elif kind == 1: on = (np.abs(y) < .16) | (np.abs(z) < .16); one, two = bone, coal
    else: on = np.sin((y + z) * 5.2) > 0; one, two = ochre, green
    paint = np.where(on[:, None], one, two); grain = c.mean(1, keepdims=True) / max(c.mean(), 1e-6)
    cuts = step(.012, .004, np.abs(np.sin(z * 7 + y * 2.3 + kind) * .5 + np.sin(y * 5 - z * 3.1 + 2 * kind) * .5)) * step(.45, .55, uneven(P, 6))
    bare = np.clip(step(.58, .74, uneven(P, 13, 4)) + step(.80, 1.02, np.hypot(y, z)) * uneven(P, 30) * 1.3 + cuts, 0, 1)
    return mix(paint * (.55 + .45 * grain), dulled(c, .5, .55), bare * .85)


def man_of_the_host(P, of, c, rough, metal, glow, kind):
    """Homespun, leather and dull iron, and mud to the knee. The tunic is grey here, and takes the colour its wearer has."""
    of = of.astype(str); has = lambda *w: np.any([np.char.startswith(of, x) for x in w], 0)[:, None]
    legs = ((.35, .55, (1, .95, .88)), (.2, .42, (1.05, .92, .74)), (.15, .56, (.97, .96, .90)))[kind]
    c = np.where(has("Tunic"), .30 + .75 * c.mean(1, keepdims=True), np.where(has("Trousers"), dulled(c, *legs), np.where(has("Shield"), dulled(c, .7, .6), np.where(has("Helmet", "Sword"), dulled(c, .6, .62), np.where(has("Head", "Hands"), dulled(c, .9, .85), dulled(c, .6, .55))))))
    board = has("Shield")[:, 0] & (metal < .5)
    if board.sum() > 9: c[board] = on_shield(P[board], c[board], kind); rough = np.where(board, .86, rough)
    if kind == 2:
        # He lost his helm, or never had one: cropped hair, and no razor since the autumn.
        head, y, z = has("Head")[:, 0], P[:, 1], P[:, 2]; fuzz = (.55 + .9 * uneven(P * [1, .4, 1], 130))[:, None]
        chin = head * step(1.655, 1.625, y) * step(1.545, 1.575, y) * step(.02, .05, z) * (.45 + .55 * uneven(P, 90)); crop = head * step(1.700, 1.725, y - .55 * np.clip(z - .015, 0, 1) - .35 * np.clip(-z, 0, .06)) * (.75 + .25 * uneven(P, 60))
        c = mix(c, np.array([.17, .105, .065]) * fuzz, np.maximum(chin * .84, crop * .92)); rough = np.maximum(rough, .85 * np.maximum(chin, crop))
    iron = metal * step(.52, .72, uneven(P, 22)); c = mix(c, np.array([.15, .085, .05]), iron * .6); metal = metal * (1 - .6 * iron)
    mud = step(.62, .05, P[:, 1]) * (.25 + uneven(P, 8)); return mix(c, np.array([.22, .18, .14]), np.clip(mud, 0, .8)), np.clip(np.maximum(rough + .08, .55 * iron + .3), .34, 1), metal, glow


def soldier(library, far=False, kind=0):
    """One of the host: a helm, a tunic in his lord's colour, a round shield and a sword. `kind` 0 has a guard for the nose, and 2 a bare head and a beard."""
    def beside(v, d):
        # The shirt hangs from the body, and no arm takes it along.
        for i, n in enumerate(NAMES):
            if n[:-2] in ("arm", "fore", "hand", "grip", "curl"): d[v[:, 1] < 1.25, i] = 99
    f = of_found(library, "saxon", MEN_TALL, SAXON, lambda *a: man_of_the_host(*a, kind), 3600 if far else 26000, fine={} if far else {"Head": 2.5, "Eyes": 4, "Hands": .8, "Trousers": .7},
                 without=("Teeth",) + (("Eyes", "Dagger", "Dag_", "Scabbard1") if far else ()) + (("Helmet", "Chain_mail") if kind == 2 else ()), firmly={"Shield": "hand_l", "Sword_07": "hand_r"}, only=beside)
    f.pieces[0].dyed = "Tunic"
    return f


def below_the_knee(tall):
    """The straps of a greave are its shin's alone, or they stand out like straws when the knee bends."""
    def only(v, d):
        for i, n in enumerate(NAMES):
            if n.startswith("thigh"): d[v[:, 1] < .278 * tall, i] = 99
            if n[:-2] in ("foot", "toes"): d[v[:, 1] > .085 * tall, i] = 99
    return only


def footman(library, far=False):
    """Another of the host: plates of leather over a tunic, mail before his mouth, and a shield with a cross."""
    where = {"hips": (0, .53, .010), "waist": (0, .59, .012), "belly": (0, .65, .010), "chest": (0, .71, .005), "neck": (0, .845, .0), "head": (0, .885, .005), "shoulder": (.020, .82, -.005), "arm": (.112, .795, -.010), "fore": (.176, .655, -.010),
             "hand": (.226, .505, .015), "grip": (.240, .455, .032), "curl": (.236, .42, .036), "thigh": (.052, .515, .0), "shin": (.068, .285, -.008), "foot": (.085, .055, -.035), "toes": (.092, .02, .035)}

    def change(P, of, c, rough, metal, glow):
        c = np.where((of == "Tunic")[:, None], .22 + .55 * c.mean(1, keepdims=True), dulled(c, .5, .92, (1, .94, .86))); iron = metal * step(.50, .70, uneven(P, 22))
        # Farther off his greaves are only painted on.
        if far: c = mix(c, np.array([.105, .078, .058]) * (.6 + .8 * uneven(P * [6, 1, 6], 9))[:, None], step(.52, .49, P[:, 1]) * step(.30, .34, P[:, 1]))
        mud = step(.62, .05, P[:, 1]) * (.25 + uneven(P, 8)); c = mix(c * (1 - .30 * np.clip(metal, 0, 1))[:, None], np.array([.15, .085, .05]), iron * .6)
        return mix(c, np.array([.22, .18, .14]), np.clip(mud, 0, .8)), np.clip(rough + .12, .34, 1), metal * (1 - .6 * iron), glow
    f = of_found(library, "guard", 1.80, where, change, 4600 if far else 17000, fine={"_0": 2.2, "_5": 1.5, "_4": .4} if far else {}, only=below_the_knee(1.80))
    if far:
        # So few triangles make splinters of the straps of his greaves: the boots alone are left.
        own = f.pieces[0].f; where_ = islands(own.v, own.t)[own.t[:, 0]]; low = np.array([own.v[own.t[where_ == i]][..., 1].min() if n else 9 for i, n in enumerate(np.bincount(where_))])
        own.keeps(~np.array([n.endswith("_5") for n in own.names])[own.m] | (low[where_] < .05))
    # What hangs below his belt is of cloth, and dyed.
    body = f.pieces[0].f; middle = body.v[body.t].mean(1); piece = islands(body.v, body.t)[body.t[:, 0]]; high = np.array([middle[piece == i][:, 1].max() if n else 0 for i, n in enumerate(np.bincount(piece))])
    skirt = (body.m == next(i for i, n in enumerate(body.names) if n.endswith("_0"))) & (high[piece] < 1.16) & (middle[:, 1] > .6) & (np.abs(middle[:, 0]) < .24)
    body.sheets.append(body.sheets[next(i for i, n in enumerate(body.names) if n.endswith("_0"))]); body.names.append("Tunic"); body.m = np.where(skirt, len(body.names) - 1, body.m); f.pieces[0].dyed = "Tunic"
    with_sword(f, .92)
    shield = Found(f"{FOUND}/figures/saxon.glb", MEN_TALL, without=("Teeth",), beside=("Shield", "Sword_07"), most=9000 if far else 60000); shield.keeps(np.array(["Shield" in n for n in shield.names])[shield.m])
    shield.v = shield.v - np.array(SAXON["hand"]) * MEN_TALL + f.rest[INDEX["hand_l"]]
    f.pieces.append(Piece(shield, in_hand(f, shield, "hand_l"), lambda *a: man_of_the_host(*a, 1))); return f


def rooted(f, crown, many=5, thick=1.):
    """What has the dead walk: roots that wind through them, and dead branches out of back and head."""
    f.moss, f.heart, f.heart_size, f.wet = -.10, f.at("chest"), 1., 1.
    c, e = f.at("chest"), f.at("head"); back = f.wide[INDEX["chest"]]
    strands(f, "bark", ["hips", "waist", "belly", "chest", ("neck", f.at("neck"))], many, np.array([.80, .80, .78, .80, .70]) * back, np.array([.012, .014, .015, .015, .010]) * thick, 1.1, .5, .01, .25)
    for s, side in (("l", 1), ("r", -1)):
        a = f.at(f"arm_{s}")
        for i in range(3): branch(f, f"shoulder_{s}" if i == 0 else f"arm_{s}", a + [side * (.02 * i - .04), .03, -.03 - .01 * i], [side * .5, 1, -.7 + .2 * i], .14 + .10 * f.r.random(), .013 * thick, 1)
    for i in range(3): branch(f, "chest", c + [.05 * (i - 1), .06 * i - .02, -back * .6], [.4 * (i - 1), .8, -1], .16 + .08 * f.r.random(), .014 * thick, 1)
    for i in range(crown):
        a = -1.6 + 3.2 * i / max(crown - 1, 1); branch(f, "head", e + [.055 * np.sin(a), .15, .0 - .03 * np.cos(a)], [np.sin(a) * .8, 1, -.5], .16 + .12 * f.r.random(), .013 * thick, 1)
    return f


def of_the_rot(tint, much, dark, rough_up=.12, red=.30):
    """Skin that has lain in the moss: pale and green above, dark below, and only the open flesh still red."""
    def change(P, of, c, rough, metal, glow):
        raw = np.clip((c[:, 0] - c[:, 1]) / np.maximum(c[:, 0], .05) - red, 0, 1)[:, None] * 1.6
        grey = c.mean(1, keepdims=True); grey = grey / (1 + 1.1 * grey); dead = grey * np.array(tint); moss = step(.56, .74, uneven(P, 7, 4))[:, None]
        c = (dead * (1 - raw * much) + c * .6 * raw * much) * dark; c = c * (1 - .55 * moss) + grey * np.array([.52, .62, .30]) * .55 * moss
        return c, np.clip(rough + rough_up + .3 * moss[:, 0], .3, 1), metal * 0, glow
    return change


def rotling(library):
    """A man once, whom the roots have on his feet again."""
    where = {"hips": (0, .50, -.020), "waist": (0, .56, -.022), "belly": (-.002, .62, -.025), "chest": (-.005, .69, -.025), "neck": (-.025, .825, .0), "head": (-.040, .865, .030), "shoulder_l": (.015, .785, -.02), "shoulder_r": (.045, .775, -.025),
             "arm_l": (.112, .77, -.030), "fore_l": (.170, .60, -.030), "hand_l": (.200, .485, .008), "grip_l": (.205, .44, .024), "curl_l": (.200, .412, .026),
             "arm_r": (.145, .755, -.045), "fore_r": (.192, .565, -.085), "hand_r": (.192, .435, -.070), "grip_r": (.183, .39, -.068), "curl_r": (.168, .358, -.066), "thigh": (.060, .455, -.015), "shin": (.105, .255, -.015), "foot": (.118, .055, -.040), "toes": (.140, .015, .008)}
    return rooted(of_found(library, "undead", 1.80, where, of_the_rot((.98, 1.0, .88), .8, 1.15), 0, only=apart(1.80, (.74, .105), (.60, .135), (.45, .150), (.30, .140))), 5)


def gnarl(library):
    """What was a stag and a man: bone and horn above, and arms that reach the ground."""
    where = {"hips": (0, .455, -.085), "waist": (0, .495, -.100), "belly": (0, .545, -.095), "chest": (0, .61, -.085), "neck": (0, .715, -.055), "head": (0, .765, .005), "shoulder": (.030, .695, -.085), "arm": (.095, .69, -.080), "fore": (.200, .535, -.060), "hand": (.295, .360, -.005),
             "grip": (.322, .315, .010), "curl": (.340, .280, .018), "thigh": (.065, .43, -.075), "shin": (.080, .285, .0), "foot": (.090, .065, -.070), "toes": (.092, .02, -.020)}
    f = of_found(library, "wendigo", 2.15, where, of_the_rot((.95, .98, .86), .5, 1.0), 0, only=apart(2.15, (.66, .105), (.50, .150), (.30, .230), (.24, .22)), wide={"belly": .06, "waist": .05})
    return rooted(f, 0, 3, 1.4)


def reed(library):
    """The one that runs: hoofs, horns that wind, and skin that has burst."""
    where = {"hips": (0, .53, .020), "waist": (0, .59, .030), "belly": (0, .65, .030), "chest": (0, .71, .020), "neck": (0, .82, -.010), "head": (0, .87, .010), "shoulder": (.030, .785, -.020), "arm": (.112, .772, -.025), "fore": (.152, .620, -.045), "hand": (.173, .510, -.012),
             "grip": (.180, .470, .002), "curl": (.172, .435, .008), "thigh": (.062, .49, .025), "shin": (.095, .335, .040), "foot": (.125, .080, -.050), "toes": (.130, .03, -.010)}
    return rooted(of_found(library, "hybrid", 2.05, where, of_the_rot((1.0, .98, .90), .8, 1.5, .2), 14000, only=apart(2.05, (.74, .10), (.60, .115), (.50, .135), (.38, .130))), 0, 3)


def king(library):
    """The one they all come from. What is open in his breast burns, and so do his eyes."""
    where = {"hips": (0, .52, -.025), "waist": (0, .58, -.030), "belly": (0, .64, -.035), "chest": (0, .71, -.040), "neck": (0, .825, -.040), "head": (0, .865, -.015), "shoulder": (.030, .795, -.050),
             "arm_l": (.105, .780, -.055), "fore_l": (.152, .610, -.100), "hand_l": (.197, .505, -.100), "grip_l": (.212, .465, -.090), "curl_l": (.222, .445, -.080),
             "arm_r": (.100, .770, -.055), "fore_r": (.250, .705, -.060), "hand_r": (.385, .665, -.050), "grip_r": (.430, .645, -.050), "curl_r": (.450, .650, -.045),
             "thigh_l": (.065, .50, -.045), "thigh_r": (.060, .50, -.015), "shin_l": (.070, .300, -.070), "shin_r": (.092, .305, .040), "foot_l": (.068, .070, -.125), "foot_r": (.092, .070, .030), "toes_l": (.088, .02, -.050), "toes_r": (.105, .02, .120)}

    def change(P, of, c, rough, metal, glow):
        red = np.clip((c[:, 0] - 1.6 * c[:, 1]) * 5, 0, 1); hot = red * step(.05, .25, c[:, 0]) * step(1.05, 1.25, P[:, 1]) * step(.30, .22, np.abs(P[:, 0]))
        c = dulled(c, .8, 1.35, (1, .98, .90)); return mix(c, np.array([1., .36, .08]), hot * .9), np.clip(rough + .05, .4, 1), metal, hot * .8
    f = of_found(library, "demon", 2.25, where, change, 34000, without=("Glass",), aside=-.11, firmly={"SufferingAxe": "hand_r"}, only=apart(2.25, (.80, .135), (.74, .112), (.60, .112), (.42, .160), behind=.8))
    # The axe of the left hand stays in the left.
    p = f.pieces[0]; i = p.f.names.index("SufferingAxe"); mine = np.unique(p.t[p.f.m == i]); mine = mine[p.v[mine, 0] > 0]; p.holds[mine] = np.eye(len(NAMES))[INDEX["hand_l"]]
    return f


def headless(f, word, above):
    """The head goes: one of the living faces of the orb `people` comes in its place. What is of `word` and higher than `above` is taken away."""
    b = f.pieces[0].f; mine = np.array([word in n for n in b.names])[b.m]; high = b.v[b.t][..., 1].min(1) > above
    b.keeps(~(mine & high)); return f


def in_use(much, dark, wet=.08, tint=(1, 1, 1), grain=0.):
    """Clothes one has slept in: greyer and darker, with mud from the hem and up, and dust where cloth and leather have been worn smooth. `grain`: how much of the small marks of wear are seen close up."""
    def change(P, of, c, rough, metal, glow):
        worn = step(.52, .70, uneven(P, 16, 4))[:, None]; mud = np.clip(step(.70, .05, P[:, 1]) * (.3 + uneven(P, 8)), 0, .85)
        if grain: fine = uneven(P, 190) + .5 * uneven(P, 430) - .75; c = c * (1 + grain * fine)[:, None]; rough = rough + .35 * grain * fine; worn = np.maximum(worn, step(.66, .78, uneven(P * [1, .35, 1], 70, 3))[:, None] * grain * 1.5)
        c = dulled(c, much, dark, tint); c = c * (1 - .25 * worn) + c.mean(1, keepdims=True) * 1.5 * .25 * worn; return mix(c, np.array([.15, .118, .085]), mud), np.clip(rough + wet, .34, 1), metal, glow
    return change


def hunter(library):
    """One who sits by a fire of theirs: leather in plates, wool and rough fur, and boots that are wound."""
    where = {"hips": (.010, .525, -.02), "waist": (.010, .585, -.025), "belly": (.010, .645, -.03), "chest": (.010, .715, -.04), "neck": (.010, .835, -.045), "head": (.013, .875, -.028), "shoulder": (.022, .815, -.045),
             "arm_l": (.120, .800, -.050), "fore_l": (.155, .650, -.035), "hand_l": (.182, .490, -.010), "grip_l": (.184, .455, .005), "curl_l": (.180, .430, .012),
             "arm_r": (.105, .800, -.050), "fore_r": (.165, .665, -.010), "hand_r": (.172, .790, .072), "grip_r": (.150, .838, .092), "curl_r": (.135, .845, .100),
             "thigh_l": (.068, .50, -.02), "thigh_r": (.048, .50, -.02), "shin_l": (.088, .27, -.045), "shin_r": (.063, .27, -.045), "foot_l": (.100, .06, -.065), "foot_r": (.070, .06, -.065), "toes_l": (.112, .02, .0), "toes_r": (.105, .02, .0)}
    return headless(of_found(library, "viking", 1.80, where, in_use(.95, 1.7, tint=(1.10, 1., .88), grain=.45), 26000, without=("01___", "02___"), fine={"08": 2}), "08", 1.80 * .815)


def mailed(library):
    """One of the host with his helm off: mail to the knees, and a tunic over it in the colour of his lord."""
    where = {"hips": (0, .53, .0), "waist": (0, .59, .0), "belly": (0, .65, .0), "chest": (0, .72, -.01), "neck": (0, .835, -.012), "head": (0, .875, .005), "shoulder": (.025, .82, -.012), "arm": (.110, .82, -.012), "fore": (.245, .817, -.014), "hand": (.375, .815, -.010),
             "grip": (.435, .815, -.004), "curl": (.455, .80, .010), "thigh": (.048, .51, .0), "shin": (.050, .27, .0), "foot": (.045, .06, -.020), "toes": (.047, .02, .050)}

    def beside(v, d):
        for i, n in enumerate(NAMES):
            if n[:-2] in ("arm", "fore", "hand", "grip", "curl"): d[v[:, 1] < 1.25, i] = 99

    def change(P, of, c, rough, metal, glow):
        a = in_use(.55, .6)(P, of, c, rough, metal, glow); cloth = np.char.startswith(of.astype(str), "Tunic")[:, None]; return (np.where(cloth, .22 + .7 * c.mean(1, keepdims=True), a[0]),) + a[1:]
    f = of_found(library, "saxon", 1.78, where, change, 30000, without=("Teeth", "Eyes"), firmly={"Shield": "hand_l", "Sword_07": "hand_r"}, only=beside)
    b = f.pieces[0].f; gone = np.array([any(w in n for w in ("Shield", "Sword_07", "Helmet", "Head")) for n in b.names])[b.m]; b.keeps(~gone)
    f.pieces[0].dyed = "Tunic"; return f


def with_hands(f, size=1., deep=.02):
    """Hands for a body that was made with empty sleeves: those of the host, turned as its own arms point. `deep` is how far up the sleeve they begin."""
    for s, side in ((1, "l"), (-1, "r")):
        h = Found(f"{FOUND}/figures/saxon.glb", 1.78, beside=("Sword", "Shield")); mine = np.array(["Hands" in n for n in h.names])[h.m]; h.keeps(mine & (h.v[h.t][..., 0].min(1) * s > .10 if s > 0 else h.v[h.t][..., 0].max(1) < -.10))
        used, h.t = np.unique(h.t, return_inverse=True); h.v = h.v[used]; h.t = h.t.reshape(-1, 3); at = np.abs(h.v[:, 0]); wrist = h.v[np.abs(at - .675) < .012].mean(0); h.keeps(at[h.t].max(1) > .66)
        way = f.at("grip_" + side) - f.at("hand_" + side); way = way / np.linalg.norm(way); turn = turn_to(np.array([s, 0., 0.]), way); far = (at - .675) * size
        h.v = (h.v - wrist) * size @ turn.T + f.at("hand_" + side) - way * deep; h.n = h.n @ turn.T
        holds = np.zeros((len(h.v), len(NAMES))); a, b = step(.05, .09, far), step(.09, .13, far); holds[:, INDEX["hand_" + side]] = 1 - a; holds[:, INDEX["grip_" + side]] = a * (1 - b); holds[:, INDEX["curl_" + side]] = a * b
        f.pieces.append(Piece(h, holds, in_use(.9, 1.)))
    return f


def wanderer(library):
    """A wise one from the woods: a mantle of thick fur over leather and wool, with small things that hang from the belt."""
    k = 1 / .725
    where = {a: (x, y * k, z) for a, (x, y, z) in {"hips": (0, .425, .030), "waist": (0, .47, .030), "belly": (0, .52, .030), "chest": (0, .58, .025), "neck": (0, .70, .012), "head": (0, .745, .022), "shoulder": (.020, .685, .012), "arm": (.105, .665, .012), "fore": (.165, .575, .004),
             "hand": (.224, .484, .0), "grip": (.244, .4695, .003), "curl": (.259, .458, .006), "thigh": (.052, .41, .025), "shin": (.060, .22, .018), "foot": (.066, .045, .005), "toes": (.078, .012, .070)}.items()}
    where = {a: (x * k, y, z * k) for a, (x, y, z) in where.items()}
    return with_hands(headless(of_found(library, "druid", 1.47, where, in_use(.7, .95), 0, without=("Staff",), beside=("Head",)), "Head", 1.30))


def mask(f, name, tall, at, tilt, tone, glow, sockets, size, most=5000, across=False):
    """The skull of a beast, tied on over a face, and what burns behind it. `at`: where its middle is from the joint of the head. `sockets`: where the eyes burn from there."""
    s = Found(f"{FOUND}/figures/{name}.glb", 1., most=most, weld=True); v = s.v - (s.v.min(0) + s.v.max(0)) / 2; n = s.n
    if across: v, n = v[:, [2, 1, 0]] * [-1, 1, 1], n[..., [2, 1, 0]] * [-1, 1, 1]
    v = v * tall / np.ptp(v, 0).max(); a, b = np.cos(tilt), np.sin(tilt); R = np.array([[1, 0, 0], [0, a, -b], [0, b, a]]); s.v = v @ R.T + f.here[INDEX["head"]] + at; s.n = n @ R.T

    def bone(P, of, c, rough, metal, burns):
        grey = c.mean(1, keepdims=True); low = step(.30, .62, uneven(P, 11, 4)); soot = step(.52, .74, uneven(P + 5, 17, 4))
        c = mix(grey * np.array(tone), grey * np.array(tone) * [.42, .34, .27], low * .75); return mix(c, np.array([.030, .024, .021]), soot * .55), np.clip(rough * 0 + .62 + .2 * soot, .3, 1), metal * 0, burns
    f.pieces.append(Piece(s, np.tile(np.eye(len(NAMES))[INDEX["head"]], (len(s.v), 1)), bone))
    # An eye is a coal: a crust with fire in its cracks.
    u, w = np.meshgrid(np.linspace(0, 2 * np.pi, 13), np.linspace(0, np.pi, 8)); ball = np.stack([np.sin(w) * np.cos(u), np.cos(w), np.sin(w) * np.sin(u)], -1).reshape(-1, 3) * size
    i = np.arange(13 * 8).reshape(8, 13); q, r, t, y = (x.reshape(-1) for x in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); faces = np.concatenate([np.stack([q, r, t], 1), np.stack([q, t, y], 1)])
    burning = {"colour": np.ones((4, 4, 3), "f4") * np.array(glow, "f4"), "facing": None, "rough": 1., "metal": 0.}

    def coal(P, of, c, rough, metal, burns):
        hot = step(.50, .74, uneven(P, 2.2 / size, 3)) * .85 + .10; return c * (.04 + .96 * hot[:, None]), rough, metal, hot
    for x, y, z in sockets:
        for side in (1, -1):
            e = Found.sheet(ball + f.here[INDEX["head"]] + [side * x, y, z], faces, np.stack([u, w], -1).reshape(-1, 2) / 7, burning)
            f.pieces.append(Piece(e, np.tile(np.eye(len(NAMES))[INDEX["head"]], (len(ball), 1)), coal))
    return f


def tufts(f, many, where, way, long, wide, dark, pale, seed=9, stands=.30):
    """Rough hair in locks, on what is found. `where` says how thick it grows at a point with its facing, `way` which way it falls and `long` how far. A lock is four strands
    that part at the end, and no two are alike."""
    p = f.pieces[0]; b = p.f; r = np.random.default_rng(seed); tri = b.v[b.t]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(nn, axis=1); nn /= np.maximum(area, 1e-12)[:, None]
    thick = area * where(tri.mean(1), nn); pick = r.choice(len(tri), many, p=thick / thick.sum()); w = r.dirichlet([1, 1, 1], many); P = (tri[pick] * w[..., None]).sum(1); N = nn[pick]; held = (p.holds[b.t[pick]] * w[..., None]).sum(1)
    V, T, U, H = [], [], [], []; y = np.linspace(0, 1, 4)[:, None]
    for q, n, d, l, h in zip(P, N, way(P, N), long(P), held):
        l = l * (.55 + .75 * r.random()); d = d + r.normal(size=3) * .22; d /= np.linalg.norm(d); side = np.cross(d, n); side /= np.linalg.norm(side) + 1e-9; w0 = wide * (.6 + .8 * r.random())
        for k in (-1.4, -.5, .5, 1.4):
            out = n * (.012 + l * stands * np.sin(y * 2.0) * (.5 + .7 * r.random())); bend = side * (k * w0 * .55 + (k * .16 + r.normal() * .10) * l * y ** 1.7); c = q - n * .012 + d * y * l * (1 - .18 * abs(k) * r.random()) + out + bend + [0, -1, 0] * y ** 2 * l * .18
            u = w0 * (1 - y ** 1.6) * .42 + .0007; o = len(V) * 8; V.append(np.concatenate([c - side * u, c + side * u])); i = np.arange(3); t = np.concatenate([np.stack([i, 4 + i, 5 + i], 1), np.stack([i, 5 + i, 1 + i], 1)])
            v = V[-1]; T.append((t if (np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) @ n).sum() > 0 else t[:, ::-1]) + o); x0 = .01 + .93 * r.random(); U.append(np.concatenate([np.concatenate([x0 + 0 * y + e, .02 + .96 * y], 1) for e in (0, .045)])); H.append(np.tile(h, (8, 1)))
    a, d = np.meshgrid(np.arange(512) / 512, np.arange(128) / 127); hairs = uneven(np.stack([a * 170, d * 2.5, a * 0], -1).reshape(-1, 3), 1., 3).reshape(a.shape); locks = uneven(np.stack([a * 9, d, a * 0 + 4], -1).reshape(-1, 3), 1., 2).reshape(a.shape)
    c = np.clip(hairs * 2.2 - .85 + .35 * d + .9 * (locks - .5), 0, 1)[..., None]; x = np.concatenate([np.cos(hairs * 9)[..., None] * .22, 0 * c, 1 + 0 * c], -1); x /= np.linalg.norm(x, axis=-1, keepdims=True)
    picture = {"colour": (np.array(dark) * (1 - c) + np.array(pale) * c).astype("f4"), "facing": (x * .5 + .5).astype("f4"), "rough": .80, "metal": 0.}
    f.pieces.append(Piece(Found.sheet(np.concatenate(V), np.concatenate(T), np.concatenate(U), picture), np.concatenate(H))); return f


def hulk(library):
    """The heavy one: a man and a half tall, grey as ash, with the skull of an ox for a face, a mantle of rough fur and a whole trunk for a club."""
    tall = 2.45
    where = {"hips": (0, .47, .010), "waist": (0, .54, .005), "belly": (0, .61, .0), "chest": (0, .69, .0), "neck": (0, .83, .040), "head": (0, .88, .070), "shoulder": (.030, .80, .0), "arm": (.160, .80, -.010), "fore": (.360, .79, -.010),
             "hand": (.590, .785, .0), "grip": (.650, .780, .0), "curl": (.690, .775, .0), "thigh": (.065, .45, .0), "shin": (.070, .23, -.015), "foot": (.070, .045, -.030), "toes": (.070, .015, .070)}

    def change(P, of, c, rough, metal, glow):
        grey = c.mean(1, keepdims=True); iron = np.char.endswith(of.astype(str), ".001")[:, None]
        # Ash is rubbed into the hide, and dark lines are drawn over it with two fingers.
        lines = step(.80, .93, np.sin(P[:, 1] * 38 + 5 * uneven(P, 3) + 2.5 * np.abs(P[:, 0]) * 6)) * step(.42, .58, uneven(P + 3, 4)); ash = step(.45, .75, uneven(P, 6, 4))
        hide = grey * mix(np.array([1.25, 1.10, 1.06]), np.array([2.5, 2.6, 2.7]), ash); hide = mix(hide, np.array([.028, .022, .024]), lines * .8)
        mud = np.clip(step(.80, .05, P[:, 1]) * (.3 + uneven(P, 8)), 0, .8)
        return mix(np.where(iron, dulled(c, .4, .8), hide), np.array([.13, .10, .075]), mud), np.where(iron[:, 0], np.clip(rough + .1, .4, 1), .84 - .10 * (1 - ash)), metal * iron[:, 0], glow
    f = of_found(library, "heavy", tall, where, change, 0, without=("Icos", "material_0"), as_bound=True)
    top, mid = f.here[INDEX["neck"]], f.here[INDEX["chest"]]
    # A pelt over neck, shoulders and back, longest between the shoulders.
    high = lambda P: P[:, 1] - top[1]
    tufts(f, 2000, lambda P, n: (1 - step(.24, .14, np.abs(P[:, 0])) * step(mid[2] - .02, mid[2] + .06, P[:, 2])) * step(-.52, -.30, high(P) - .30 * np.abs(P[:, 0]) * (P[:, 2] > mid[2]) - .10 * (P[:, 2] > mid[2])) * step(.68, .50, np.abs(P[:, 0])) * step(.20, .10, high(P)),
          lambda P, n: n * .28 + np.stack([.25 * np.sign(P[:, 0]), -1 + 0 * P[:, 0], -.25 * (P[:, 2] < mid[2])], 1), lambda P: .15 + .15 * step(-.45, .0, high(P)), .011, (.030, .026, .024), (.27, .215, .165))
    b = f.pieces[0].f; face = b.v[b.t]; b.keeps(~((face[..., 1].min(1) > f.here[INDEX["head"]][1] - .02) & (face[..., 2].min(1) > f.here[INDEX["head"]][2] + .06)))
    mask(f, "oxskull", .78, [0, .050, .150], -.22, (1.35, 1.24, 1.04), (.80, .085, .008), [(.108, .112, .132)], .021)
    # The trunk: thick at its far end, with what is left of its branches, and iron round it.
    g = f.at("grip_r") + [0, -.045, 0]; f.moss, r = .05, f.r
    f.add("bark", .012, [("hand_r", g + [0, 0, z], w, w * .94) for z, w in ((-.42, .050), (-.15, .043), (.15, .048), (.55, .072), (.95, .105), (1.30, .128), (1.50, .124), (1.60, .108), (1.63, .060))])
    for i in range(9):
        a = i * 2.4; out = np.array([np.cos(a), np.sin(a), .5]); z = .62 + i * .11; branch(f, "hand_r", g + out * [.07, .07, 0] + [0, 0, z], out, .10 + .09 * r.random(), .020, 0)
    # The end is broken off, in splinters.
    for i in range(7):
        a = i * .9 + .4; e = np.array([np.cos(a), np.sin(a), 0]) * (.030 + .045 * r.random()); f.add("bark", .004, [("hand_r", g + e + [0, 0, 1.52], .030, .024), ("hand_r", g + e * 1.1 + [0, 0, 1.64 + .12 * r.random()], .007, .006)])
    for z, w in ((.42, .066), (1.12, .121), (1.42, .131)): f.add("worn", .001, [("hand_r", g + [0, 0, z - .022], w, w), ("hand_r", g + [0, 0, z + .022], w, w)])
    return f


def lope(library):
    """The fast one: thin and long, on legs that never rest, with the skull of a horse for a face."""
    where = {"hips": (0, .43, -.035), "waist": (0, .49, -.032), "belly": (0, .55, -.030), "chest": (0, .63, -.035), "neck": (0, .785, -.045), "head": (0, .885, .030), "shoulder": (.030, .715, -.040), "arm": (.110, .708, -.035), "fore": (.300, .705, -.035),
             "hand": (.500, .703, -.035), "grip": (.550, .702, -.030), "curl": (.590, .702, -.025), "thigh": (.040, .42, -.030), "shin": (.040, .22, -.035), "foot": (.040, .035, -.045), "toes": (.040, .010, .020)}

    def change(P, of, c, rough, metal, glow):
        grey = c.mean(1, keepdims=True); wet = step(.44, .70, uneven(P, 7, 4)); far = np.abs(P[:, 0]); burnt = np.clip(step(.62, 1.05, far) + step(.50, .10, P[:, 1]), 0, 1)
        hide = grey * mix(np.array([.70, .68, .69]), np.array([.32, .28, .29]), wet)
        # Dry skin that has cracked, with sores under it.
        dry = step(.42, .62, uneven(P * [1, .45, 1] + 2, 40, 3)); sore = step(.60, .74, uneven(P + 8, 15, 4)); hide = mix(hide * (.62 + .75 * dry[:, None]), np.array([.13, .040, .032]), sore * .75)
        return mix(hide, np.array([.022, .018, .018]), burnt * .80), .74 - .22 * wet, metal * 0, glow
    f = of_found(library, "crooked", 2.05, where, change, 15000, without=("Icos",), as_bound=True, upside_down=True)
    # What is behind the skull is small, so that the skull is all of his head.
    b = f.pieces[0].f; top = f.here[INDEX["head"]]; high = step(-.06, .04, b.v[:, 1] - top[1])[:, None]; b.v = b.v * (1 - high) + (top + (b.v - top) * [.62, .55, .62]) * high
    # A mane down its back, thin and uneven.
    back = f.here[INDEX["chest"]]
    tufts(f, 800, lambda P, n: step(.10, .02, np.abs(P[:, 0])) * step(.15, .55, -n[:, 2]) * step(-.36, .0, P[:, 1] - back[1]),
          lambda P, n: n * .16 + np.stack([.12 * np.sign(P[:, 0]), -1 + 0 * P[:, 0], -.10 + 0 * P[:, 0]], 1), lambda P: .10 + .16 * step(-.30, .10, P[:, 1] - back[1]), .009, (.016, .014, .014), (.13, .115, .105), stands=.12)
    return mask(f, "horseskull", .60, [0, .010, .120], .30, (1.0, .96, .88), (.45, .85, 1.), [(.050, .108, .080)], .015, most=14000, across=True)
