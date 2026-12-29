"""The "original names" variant: put the game's own English names back into the Portuguese text.

Used by build.py --names en. Only names that keep the gender of their Portuguese form are swapped,
so articles and adjectives around them stay correct (o Paizão -> o Big Daddy, a Irmãzinha -> a Little Sister).
"""
import re

# Enemy kinds move the noun in English (Enxertado Aranha -> Spider Splicer), so the whole name is one swap.
KINDS = [
    ("Brutamontes", "Thuggish"), ("Cabeça de Chumbo", "Leadhead"), ("Aranha", "Spider"),
    ("Houdini", "Houdini"), ("Nitro", "Nitro"), ("Granadeiro", "Grenadier"),
]


# "spliced" as a state, not the enemy's name: stays in Portuguese
STATE = ["muito enxertada", "enxertada demais", "enxertado demais", "Enxertado demais", "estou enxertada",
         "idiotas enxertados", "Curtos enxertado"]


def kinds():
    for pt, en in KINDS:
        for a, b in (("Enxertado " + pt, en + " Splicer"), ("Enxertados " + pt, en + " Splicers")):
            yield a, b
            yield a.upper(), b.upper()
            yield a.lower(), b.lower()


# longest first, so plurals and compounds win over their stems
# lowercase "gorila" stays out: in this game it is also a hired thug
SWAPS = [(s, s) for s in STATE] + [("EVA enxertada", "EVE enxertada")] + list(kinds()) + [
    ("Enxertada Baby Jane", "Baby Jane Splicer"), ("Granadeiro", "Grenadier"), ("Gorila de elite", "Elite Bouncer"), ("Rosinha de elite", "Elite Rosie"),
    ("paizão de lata", "metal daddy"), ("irmãzinhas", "little sisters"), ("irmãzinha", "little sister"),
    ("Futurísticos Fontaine", "Fontaine Futuristics"), ("Forte Folia", "Fort Frolic"),
    ("Irmãzinhas", "Little Sisters"), ("Irmãzinha", "Little Sister"),
    ("IRMÃZINHAS", "LITTLE SISTERS"), ("IRMÃZINHA", "LITTLE SISTER"),
    ("Paizões", "Big Daddies"), ("Paizão", "Big Daddy"), ("PAIZÕES", "BIG DADDIES"), ("PAIZÃO", "BIG DADDY"),
    ("Enxertados", "Splicers"), ("Enxertadas", "Splicers"), ("Enxertado", "Splicer"), ("Enxertada", "Splicer"),
    ("ENXERTADOS", "SPLICERS"), ("ENXERTADAS", "SPLICERS"), ("ENXERTADO", "SPLICER"), ("ENXERTADA", "SPLICER"),
    ("enxertados", "splicers"), ("enxertadas", "splicers"), ("enxertado", "splicer"), ("enxertada", "splicer"),
    ("Gorilas", "Bouncers"), ("Gorila", "Bouncer"), ("Rosinhas", "Rosies"), ("Rosinha", "Rosie"),
    ("GORILAS", "BOUNCERS"), ("GORILA", "BOUNCER"), ("ROSINHAS", "ROSIES"), ("ROSINHA", "ROSIE"),
    ("rosinhas", "rosies"), ("rosinha", "rosie"),
    ("Sr. Bolhas", "Mr. Bubbles"), ("ADÃO", "ADAM"), ("Adão", "Adam"), ("EVA", "EVE"),
]
# a literal \n or \r right before a name is a line break, not a letter of the word
RX = re.compile(r"(?:(?<![\wÀ-ÿ])|(?<=\\n)|(?<=\\r))(" + "|".join(re.escape(a) for a, _ in SWAPS) + r")(?![\wÀ-ÿ])")
TO = dict(SWAPS)


def transform(text):
    return RX.sub(lambda m: TO[m.group(1)], text)
