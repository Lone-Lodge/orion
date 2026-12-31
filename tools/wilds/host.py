"""Those one meets in Darkwood: the robbers, the men of the host, and what comes out of the rot with its king. The bodies are free models by others
(names and licences in kits/horde/README.md); the bones, the weapons, the roots and the colours are laid on here."""
import numpy as np

import figures as F
from figures import FOUND, INDEX, NAMES, Figure, branch, mix, rough as uneven, step, strands
from found import Found, Piece, as_a_sword, boned, ends_of, held_by, in_hand


def of_found(library, name, tall, where, change, most, seed=5, without=(), firmly={}, only=None, aside=0., aims={}, wide={}, fine={}):
    """A figure in the body `name`. `firmly`: what of it one bone holds alone, by the name of its material."""
    f = Figure(library, {}, seed); f.moss, f.heart, f.heart_size = -2, np.zeros(3), 0
    body = Found(f"{FOUND}/figures/{name}.glb", tall, without, most=most, beside=tuple(firmly), fine=fine); body.v[:, 0] += aside * tall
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
    return with_sword(of_found(library, "guard", 1.80, where, change, 17000), .92)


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


def soldier(library, far=False):
    """One of the host: a helm with a guard for the nose, a tunic in his lord's colour, a round shield and a sword."""
    where = {"hips": (0, .53, .0), "waist": (0, .59, .0), "belly": (0, .65, .0), "chest": (0, .72, -.01), "neck": (0, .835, -.012), "head": (0, .875, .005), "shoulder": (.025, .82, -.012), "arm": (.110, .82, -.012), "fore": (.245, .817, -.014), "hand": (.375, .815, -.010),
             "grip": (.435, .815, -.004), "curl": (.455, .80, .010), "thigh": (.048, .51, .0), "shin": (.050, .27, .0), "foot": (.045, .06, -.020), "toes": (.047, .02, .050)}

    def change(P, of, c, rough, metal, glow):
        of = of.astype(str); has = lambda *w: np.any([np.char.startswith(of, x) for x in w], 0)[:, None]
        c = np.where(has("Tunic"), .30 + .75 * c.mean(1, keepdims=True), np.where(has("Trousers"), dulled(c, .35, .55, (1, .95, .88)), np.where(has("Shield"), dulled(c, .7, .6), np.where(has("Helmet", "Sword"), dulled(c, .6, .62), np.where(has("Head", "Hands"), dulled(c, .9, .85), dulled(c, .6, .55))))))
        mud = step(.62, .05, P[:, 1]) * (.25 + uneven(P, 8)); return mix(c, np.array([.22, .18, .14]), np.clip(mud, 0, .8)), np.clip(rough + .08, .34, 1), metal, glow

    def beside(v, d):
        # The shirt hangs from the body, and no arm takes it along.
        for i, n in enumerate(NAMES):
            if n[:-2] in ("arm", "fore", "hand", "grip", "curl"): d[v[:, 1] < 1.25, i] = 99
    f = of_found(library, "saxon", 1.78, where, change, 3600 if far else 26000, fine={} if far else {"Head": 2.5, "Eyes": 4, "Hands": .8, "Trousers": .7}, without=("Teeth",) + (("Eyes", "Dagger", "Dag_", "Scabbard1") if far else ()), firmly={"Shield": "hand_l", "Sword_07": "hand_r"}, only=beside)
    f.pieces[0].dyed = "Tunic"; return f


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
