"""Who there is: eight men and eight women, young and old."""

from faces import *

E, A, S = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def who(seed, old, skin, brow, hair, eyes="brown", race=E, weight=0.0, much=1.0):
    return dict(seed=seed, old=old, skin=skin + ".png", brow=f"eyebrow{brow:03}", hair=hair, eyes=eyes, race=race, weight=weight, much=much)


PEOPLE = {
    "male": [
        who(1, 0.15, "young_lightskinned_male_diffuse", 1, "short02", "blue"),
        who(2, 0.35, "middleage_lightskinned_male_diffuse", 8, "short01", "brown", weight=0.3),
        who(3, 0.75, "old_lightskinned_male_diffuse", 9, "short03", "grey"),
        who(4, 0.3, "middleage_lightskinned_male_diffuse2", 2, "short04", "green", weight=-0.4),
        who(5, 0.5, "middleage_lightskinned_male_diffuse", 3, None, "brownlight", weight=0.7),
        who(6, 0.2, "young_darkskinned_male_diffuse", 4, "afro01", "brown", race=(0.2, 0.8, 0)),
        who(7, 0.9, "old_lightskinned_male_diffuse2", 10, "short04", "lightblue", weight=-0.5),
        who(8, 0.2, "young_lightskinned_male_diffuse3", 1, "short01", "brown", race=(0.5, 0, 0.5)),
    ],
    "female": [
        who(11, 0.1, "young_lightskinned_female_diffuse", 5, "long01", "green"),
        who(12, 0.3, "middleage_lightskinned_female_diffuse", 6, "ponytail01", "brown", weight=0.2),
        who(13, 0.8, "old_lightskinned_female_diffuse", 7, "bob02", "grey", weight=0.3),
        who(14, 0.15, "young_lightskinned_female_diffuse2", 11, "braid01", "blue", weight=-0.3),
        who(15, 0.45, "middleage_lightskinned_female_diffuse2", 12, "bob01", "brownlight", weight=0.7),
        who(16, 0.1, "young_darkskinned_female_diffuse", 5, "afro01", "brown", race=(0.2, 0.8, 0)),
        who(17, 0.9, "old_lightskinned_female_diffuse2", 6, "braid01", "blue", weight=-0.4),
        who(18, 0.15, "young_lightskinned_female_diffuse3", 7, "long01", "brown", race=(0.4, 0, 0.6)),
    ],
}


def head_of(sex, spec):
    return person(sex, spec["race"], spec["old"], 0.4, spec["weight"], features(spec["seed"], spec["much"]))
