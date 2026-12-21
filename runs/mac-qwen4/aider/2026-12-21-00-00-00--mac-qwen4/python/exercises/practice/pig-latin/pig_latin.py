"""Translate English text into Pig Latin."""

VOWELS = frozenset("aeiou")

# Word-initial clusters that are treated as vowel sounds (Rule 1).
VOWEL_SOUND_PREFIXES = ("xr", "yt")


def translate(text):
    """Translate every word of ``text`` into Pig Latin."""
    return " ".join(_translate_word(word) for word in text.split())


def _translate_word(word):
    """Apply the Pig Latin rules to a single word."""
    cluster = _leading_consonants(word)
    if not cluster:
        return word + "ay"
    return word[len(cluster):] + cluster + "ay"


def _leading_consonants(word):
    """Return the consonant cluster starting ``word`` ("" for a vowel sound)."""
    lowered = word.lower()
    if lowered.startswith(VOWEL_SOUND_PREFIXES):
        return ""
    return word[:_first_vowel_index(lowered)]


def _first_vowel_index(lowered):
    """Return the index of the first vowel sound in an already lowered word."""
    for index, char in enumerate(lowered):
        if char in VOWELS:
            # The "u" in "qu" belongs to the consonant cluster (Rule 3).
            if char == "u" and index > 0 and lowered[index - 1] == "q":
                continue
            return index
        # "y" acts as a vowel when it is not the first letter (Rule 4).
        if char == "y" and index > 0:
            return index
    return len(lowered)
