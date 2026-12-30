from = "stand"
seconds = 0.8
keys = [
    (when: 0, part: "right hand"),
    (when: 0.18, part: "right hand", by: (-0.05, 0.65, -0.25), bent: 1),
    (when: 0.35, part: "right hand", by: (0.25, 0.5, 0.6), bent: 1),
    (when: 0.8, part: "right hand"),
    (when: 0, part: "chest"),
    (when: 0.18, part: "chest", turned: (0, -0.09, 0)),
    (when: 0.35, part: "chest", turned: (0.04, 0.1, 0)),
    (when: 0.8, part: "chest")
]
says = [(when: 0.35, says: "hit")]
