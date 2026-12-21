//
// This is only a SKELETON file for the 'Alphametics' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export const solve = (puzzle) => {
  const parts = puzzle.split(/\s*=\s*/);
  const left = parts[0].split(/\s*\+\s*/).map(s => s.trim());
  const right = parts[1].trim();

  const coeffs = {};
  const addWord = (word, sign) => {
    let mult = 1;
    for (let i = word.length - 1; i >= 0; i--) {
      const c = word[i];
      coeffs[c] = (coeffs[c] || 0) + sign * mult;
      mult *= 10;
    }
  };
  left.forEach(w => addWord(w, 1));
  addWord(right, -1);

  const letters = Object.keys(coeffs);
  if (letters.length > 10) return undefined;

  const nonZero = new Set();
  left.forEach(w => { if (w.length > 1) nonZero.add(w[0]); });
  if (right.length > 1) nonZero.add(right[0]);

  letters.sort((a, b) => Math.abs(coeffs[b]) - Math.abs(coeffs[a]));

  const used = new Set();
  const mapping = {};
  
  const maxRemaining = new Array(letters.length).fill(0);
  let sum = 0;
  for (let i = letters.length - 1; i >= 0; i--) {
    sum += Math.abs(coeffs[letters[i]]) * 9;
    maxRemaining[i] = sum;
  }

  const backtrack = (idx, currentSum) => {
    if (idx === letters.length) {
      return currentSum === 0 ? mapping : null;
    }
    if (Math.abs(currentSum) > maxRemaining[idx]) {
      return null;
    }
    
    const letter = letters[idx];
    const coeff = coeffs[letter];
    for (let d = 0; d <= 9; d++) {
      if (used.has(d)) continue;
      if (d === 0 && nonZero.has(letter)) continue;
      
      used.add(d);
      mapping[letter] = d;
      const newSum = currentSum + coeff * d;
      
      const result = backtrack(idx + 1, newSum);
      if (result) return result;
      
      used.delete(d);
    }
    return null;
  };

  return backtrack(0, 0);
};
