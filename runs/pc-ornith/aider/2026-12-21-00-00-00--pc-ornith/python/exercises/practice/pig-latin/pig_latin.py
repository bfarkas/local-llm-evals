VOWELS = "aeiou"


def translate(text):
    return " ".join(translate_word(word) for word in text.split())


def translate_word(word):
    # Rule 1: begins with a vowel, or "xr" or "yt"
    if word[:2] == "xr" or word[:2] == "yt" or word[0] in VOWELS:
        return word + "ay"

    # Find the length of the leading consonant cluster.
    # "qu" is treated as a unit, "y" (after a consonant) acts as a vowel.
    i = 0
    n = len(word)
    while i < n:
        if word[i:i + 2] == "qu":
            i += 2
            break
        if word[i] in VOWELS:
            break
        if word[i] == "y" and i > 0:
            break
        i += 1

    prefix = word[:i]
    return word[i:] + prefix + "ay"
