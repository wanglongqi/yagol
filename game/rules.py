class Rules:
    PRESETS = {
        "conway": ({3}, {2, 3}),
        "highlife": ({3, 6}, {2, 3}),
        "daynight": ({3, 6, 7, 8}, {3, 4, 6, 7, 8}),
        "gnarl": ({1}, {1}),
    }

    def __init__(self, birth=None, survival=None):
        self.birth = birth if birth is not None else {3}
        self.survival = survival if survival is not None else {2, 3}

    def to_string(self):
        b = "".join(sorted(str(x) for x in self.birth))
        s = "".join(sorted(str(x) for x in self.survival))
        return f"B{b}/S{s}"

    @classmethod
    def from_string(cls, rule_str):
        parts = rule_str.upper().split("/")
        birth = set(int(x) for x in parts[0].replace("B", "")) if len(parts) > 0 else {3}
        survival = set(int(x) for x in parts[1].replace("S", "")) if len(parts) > 1 else {2, 3}
        return cls(birth=birth, survival=survival)

    @classmethod
    def preset(cls, name):
        if name not in cls.PRESETS:
            raise ValueError(f"Unknown preset: {name}")
        birth, survival = cls.PRESETS[name]
        return cls(birth=birth, survival=survival)
