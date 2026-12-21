VOWELS = frozenset("aeiou")


def translate(text):
    """Translate English text into Pig Latin."""
    return " ".join(translate_word(word) for word in text.split())


def translate_word(word):
    if not word:
        return word

    # Rule 1: words starting with a vowel, or with "xr"/"yt", just get "ay".
    if word[0] in VOWELS or word[:2] in ("xr", "yt"):
        return word + "ay"

    # Find where the initial consonant cluster ends.
    i = 0
    while i < len(word):
        char = word[i]
        if char == "y" and i > 0:
            # "y" acts as a vowel when preceded by consonants (Rule 4).
            break
        if char == "u" and i > 0 and word[i - 1] == "q":
            # Skip the "qu" digraph; it stays part of the consonant cluster
            # (Rule 3).
            i += 1
            continue
        if char in VOWELS:
            break
        i += 1

    # Rules 2/3/4: move the consonant cluster to the end and append "ay".
    return word[i:] + word[:i] + "ay"