"""The "original names" variant: put the game's own English names back into the Portuguese text.

Used by build.py --names en. Only names that keep the gender of their Portuguese form are swapped,
so articles and adjectives around them stay correct (o Paizão -> o Big Daddy, a Irmãzinha -> a Little Sister).
"""
import re

# longest first, so plurals and compounds win over their stems
SWAPS = [
    ("Futurísticos Fontaine", "Fontaine Futuristics"), ("Forte Folia", "Fort Frolic"),
    ("Irmãzinhas", "Little Sisters"), ("Irmãzinha", "Little Sister"),
    ("IRMÃZINHAS", "LITTLE SISTERS"), ("IRMÃZINHA", "LITTLE SISTER"),
    ("Paizões", "Big Daddies"), ("Paizão", "Big Daddy"), ("PAIZÕES", "BIG DADDIES"), ("PAIZÃO", "BIG DADDY"),
    ("Enxertados", "Splicers"), ("Enxertadas", "Splicers"), ("Enxertado", "Splicer"), ("Enxertada", "Splicer"),
    ("ENXERTADOS", "SPLICERS"), ("ENXERTADAS", "SPLICERS"), ("ENXERTADO", "SPLICER"), ("ENXERTADA", "SPLICER"),
    ("enxertados", "splicers"), ("enxertadas", "splicers"), ("enxertado", "splicer"), ("enxertada", "splicer"),
    ("Gorilas", "Bouncers"), ("Gorila", "Bouncer"), ("Rosinhas", "Rosies"), ("Rosinha", "Rosie"),
    ("Sr. Bolhas", "Mr. Bubbles"), ("ADÃO", "ADAM"), ("EVA", "EVE"),
]
# a literal \n or \r right before a name is a line break, not a letter of the word
RX = re.compile(r"(?:(?<![\wÀ-ÿ])|(?<=\\n)|(?<=\\r))(" + "|".join(re.escape(a) for a, _ in SWAPS) + r")(?![\wÀ-ÿ])")
TO = dict(SWAPS)


def transform(text):
    return RX.sub(lambda m: TO[m.group(1)], text)
