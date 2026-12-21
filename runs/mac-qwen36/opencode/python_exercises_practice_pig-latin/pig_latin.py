def translate(text):
    return ' '.join(translate_word(word) for word in text.split())


def translate_word(word):
    vowels = 'aeiou'

    # Rule 1: starts with vowel sound, or "xr", or "yt"
    if word[0] in vowels or word.startswith('xr') or word.startswith('yt'):
        return word + 'ay'

    # Rule 2-4: find the consonant cluster break point
    for i, c in enumerate(word):
        if c in vowels:
            # Check for "qu" (Rule 3): 'u' following 'q'
            if c == 'u' and i > 0 and word[i - 1] == 'q':
                return word[i + 1:] + word[:i + 1] + 'ay'
            # Regular vowel break (Rule 2)
            return word[i:] + word[:i] + 'ay'
        elif c == 'y' and i > 0:
            # 'y' as vowel after consonants (Rule 4)
            return word[i:] + word[:i] + 'ay'
        # 'y' at position 0 is consonant (e.g. "yellow"); keep scanning

    return word + 'ay'
