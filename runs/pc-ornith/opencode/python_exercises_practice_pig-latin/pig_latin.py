VOWELS = set("aeiou")


def _translate_word(word):
    # Rule 1: word begins with a vowel, or starts with "xr"/"yt"
    if word and (word[0] in VOWELS or word[:2] in ("xr", "yt")):
        return word + "ay"

    # Find the leading consonant cluster to move.
    # "y" acts as a vowel when it is not the first letter.
    # "qu" is treated as a consonant cluster (the "u" after "q" is moved too).
    i = 0
    n = len(word)
    while i < n:
        char = word[i]
        if char == "y" and i > 0:
            break
        if char in VOWELS:
            if char == "u" and i > 0 and word[i - 1] == "q":
                # the "u" is part of a leading "qu" cluster, not a breaking vowel
                i += 1
                break
            break
        i += 1

    prefix = word[:i]
    rest = word[i:]
    return rest + prefix + "ay"


def translate(text):
    return " ".join(_translate_word(word) for word in text.split())
