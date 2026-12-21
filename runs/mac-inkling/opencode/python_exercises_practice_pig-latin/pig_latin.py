import re


def translate(text):
    return " ".join(_translate_word(word) for word in text.split())


def _translate_word(word):
    # Rule 1: begins with a vowel, or starts with "xr" or "yt"
    if word[0] in "aeiou" or word.startswith(("xr", "yt")):
        return word + "ay"
    # Rule 3: zero or more consonants followed by "qu"
    m = re.match(r"^(?P<cluster>[^aeiouy]*?)qu(?P<rest>.*)$", word)
    if m:
        return m.group("rest") + m.group("cluster") + "qu" + "ay"
    # Rule 4: one or more consonants followed by "y"
    m = re.match(r"^(?P<cluster>[^aeiou]{1,}?)y(?P<rest>.*)$", word)
    if m:
        return "y" + m.group("rest") + m.group("cluster") + "ay"
    # Rule 2: consonant cluster at the start
    m = re.match(r"^(?P<cluster>[^aeiou]+)(?P<rest>.*)$", word)
    return m.group("rest") + m.group("cluster") + "ay"
