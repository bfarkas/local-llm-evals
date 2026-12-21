def translate(text):
    return ' '.join(translate_word(word) for word in text.split())


def translate_word(word):
    vowels = 'aeiou'

    # Rule 1: starts with vowel, or "xr", or "yt"
    if word[0] in vowels or word.startswith('xr') or word.startswith('yt'):
        return word + 'ay'

    # Find the split point for consonant cluster
    for i in range(1, len(word)):
        c = word[i]
        # Check for 'qu' as a unit (Rule 3) — split after 'u'
        if c == 'u' and word[i - 1] == 'q':
            return word[i + 1:] + word[:i + 1] + 'ay'
        # 'y' acts as a vowel when not at the start (Rule 4)
        if c == 'y':
            return word[i:] + word[:i] + 'ay'
        # Regular vowel found (Rule 2)
        if c in vowels:
            return word[i:] + word[:i] + 'ay'

    return word
