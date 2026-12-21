//
// Implementation of the alphametics puzzle solver.
//
// Approach: compute a per-letter net coefficient by summing the place value of
// every occurrence of each letter (10^position from the right, counted within
// its own word). The puzzle reduces to the linear equation:
//
//   sum of digit(letter) * netCoeff[letter] == 0
//
// together with a bijection between letters and digits (distinct digits) and
// the rule that the leading letter of any multi-digit word must not be zero.
// We solve it by depth-first search over digit assignments.
//

export const solve = (puzzle) => {
  if (typeof puzzle !== 'string') {
    return null;
  }

  const parts = puzzle.split('==');
  if (parts.length !== 2) {
    return null;
  }

  const left = parts[0].trim();
  const right = parts[1].trim();

  const addends = left
    .split('+')
    .map((w) => w.trim())
    .filter((w) => w.length > 0);

  if (addends.length === 0 || right.length === 0) {
    return null;
  }

  // Letters in order of first appearance (addends, then result).
  const letterSet = new Set();
  const collect = (word) => {
    for (let i = 0; i < word.length; i++) {
      letterSet.add(word[i]);
    }
  };
  addends.forEach(collect);
  collect(right);

  const letters = [...letterSet];

  // Net coefficient per letter: +place for occurrences in addends,
  // -place for occurrences in the result.
  const netCoeff = {};
  letters.forEach((l) => {
    netCoeff[l] = 0;
  });

  const addWord = (word, sign) => {
    const n = word.length;
    for (let i = 0; i < n; i++) {
      const place = Math.pow(10, n - 1 - i);
      netCoeff[word[i]] += sign * place;
    }
  };

  addends.forEach((w) => addWord(w, 1));
  addWord(right, -1);

  // Leading letters of multi-digit words may not be zero.
  const leadingLetters = new Set();
  const markLeading = (word) => {
    if (word.length > 1) {
      leadingLetters.add(word[0]);
    }
  };
  addends.forEach(markLeading);
  markLeading(right);

  const usedDigits = new Set();
  const assignment = {};

  const dfs = (index, currentSum) => {
    if (index === letters.length) {
      if (currentSum === 0) {
        return { ...assignment };
      }
      return null;
    }

    const letter = letters[index];
    const coeff = netCoeff[letter];

    for (let digit = 0; digit <= 9; digit++) {
      if (usedDigits.has(digit)) {
        continue;
      }
      if (leadingLetters.has(letter) && digit === 0) {
        continue;
      }

      usedDigits.add(digit);
      assignment[letter] = digit;

      const result = dfs(index + 1, currentSum + digit * coeff);
      if (result !== null) {
        return result;
      }

      usedDigits.delete(digit);
      delete assignment[letter];
    }

    return null;
  };

  return dfs(0, 0);
};
