def translate(text):
    """Translate a word or phrase to Pig Latin."""
    if not text:
        return text
    
    words = text.split()
    result = []
    
    for word in words:
        # Handle empty word
        if not word:
            result.append('')
            continue
            
        # Check for special cases
        if word.lower().startswith('squ'):
            # Move 'squ' to end and add 'ay'
            result.append(word[3:] + word[:3] + 'ay')
        elif word.lower().startswith('qu'):
            # Move 'qu' to end and add 'ay'
            result.append(word[2:] + word[:2] + 'ay')
        elif word.lower().startswith('x'):
            # Keep 'x' or 'xr' as is and add 'ay'
            if len(word) > 1 and word[1] == 'r':
                result.append(word + 'ay')
            else:
                result.append(word[1:] + word[0] + 'ay')
        elif word.lower().startswith('y'):
            # Check if it starts with 'yt' or 'y' followed by a vowel
            if len(word) > 1 and (word[1] in ('a', 'e', 'i', 'o', 'u') or word[:2] == 'yt'):
                # Keep as is and add 'ay'
                result.append(word + 'ay')
            else:
                # Treat 'y' as consonant, move first letter to end
                result.append(word[1:] + word[0] + 'ay')
        elif word[0] in ('a', 'e', 'i', 'o', 'u'):
            # Add 'ay' to words starting with vowels
            result.append(word + 'ay')
        else:
            # Move first consonant cluster to end
            # Find the first vowel in the word
            first_vowel = None
            for i, char in enumerate(word):
                if char.lower() in ('a', 'e', 'i', 'o', 'u'):
                    first_vowel = i
                    break
            
            if first_vowel is not None:
                # Move everything before the first vowel to end
                result.append(word[first_vowel:] + word[:first_vowel] + 'ay')
            else:
                # No vowels found, move the whole word to end
                result.append(word + word + 'ay')
    
    return ' '.join(result)