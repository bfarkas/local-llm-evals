//
// Alphametics solver
//

export const solve = (puzzle) => {
  // Parse the puzzle: split on '==' to get left and right sides
  const [leftSide, rightSide] = puzzle.split('==').map((s) => s.trim());

  // Extract words from left (addends) and right (sum)
  const leftWords = leftSide.split('+').map((w) => w.trim());
  const rightWords = rightSide.split('+').map((w) => w.trim());

  // Collect all unique letters
  const letters = new Set();
  for (const word of [...leftWords, ...rightWords]) {
    for (const ch of word) {
      letters.add(ch);
    }
  }
  const letterList = [...letters];

  // If more than 10 unique letters, impossible
  if (letterList.length > 10) return null;

  // Identify leading letters (first letter of any word with length > 1)
  const leadingLetters = new Set();
  for (const word of [...leftWords, ...rightWords]) {
    if (word.length > 1) {
      leadingLetters.add(word[0]);
    }
  }

  // Compute coefficient for each letter
  const coefficients = {};
  for (const l of letterList) {
    coefficients[l] = 0;
  }

  for (const word of leftWords) {
    for (let i = 0; i < word.length; i++) {
      const ch = word[i];
      coefficients[ch] += Math.pow(10, word.length - 1 - i);
    }
  }

  for (const word of rightWords) {
    for (let i = 0; i < word.length; i++) {
      const ch = word[i];
      coefficients[ch] -= Math.pow(10, word.length - 1 - i);
    }
  }

  // Sort letters: leading letters first, then by coefficient magnitude descending
  const sortedLetters = [...letterList].sort((a, b) => {
    // Leading letters first
    const aLeading = leadingLetters.has(a) ? 1 : 0;
    const bLeading = leadingLetters.has(b) ? 1 : 0;
    if (aLeading !== bLeading) return bLeading - aLeading;
    // Then by coefficient magnitude (larger first)
    return Math.abs(coefficients[b]) - Math.abs(coefficients[a]);
  });

  const coeffs = sortedLetters.map((l) => coefficients[l]);
  const n = sortedLetters.length;

  // Precompute suffix max contributions
  const suffixMax = new Array(n + 1).fill(0);
  for (let i = n - 1; i >= 0; i--) {
    suffixMax[i] = 9 * Math.abs(coeffs[i]) + suffixMax[i + 1];
  }

  const used = new Set();
  const digitAssignment = new Array(n);

  function backtrack(idx, currentSum) {
    if (idx === n) {
      if (currentSum === 0) {
        const sol = {};
        for (let i = 0; i < n; i++) {
          sol[sortedLetters[i]] = digitAssignment[i];
        }
        return sol;
      }
      return null;
    }

    const coeff = coeffs[idx];

    // Determine which digits this letter can take
    const start = coeff > 0 ? 9 : 0;
    const end = coeff > 0 ? -1 : 10;
    const step = coeff > 0 ? -1 : 1;

    for (let d = start; d !== end; d += step) {
      if (used.has(d)) continue;
      if (leadingLetters.has(sortedLetters[idx]) && d === 0) continue;

      const newSum = currentSum + coeff * d;

      // Prune: remaining letters can contribute at most suffixMax[idx+1]
      if (Math.abs(newSum) > suffixMax[idx + 1]) continue;

      used.add(d);
      digitAssignment[idx] = d;
      const res = backtrack(idx + 1, newSum);
      if (res) return res;
      used.delete(d);
    }

    return null;
  }

  return backtrack(0, 0);
};
