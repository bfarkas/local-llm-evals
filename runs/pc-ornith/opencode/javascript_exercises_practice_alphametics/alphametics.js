//
// This is only a SKELETON file for the 'Alphametics' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export const solve = (puzzle) => {
  // Split the puzzle into the summands (left of ==) and the result (right of ==).
  const [left, right] = puzzle.split('==');
  const addends = left.split('+').map((w) => w.trim()).filter(Boolean);
  const results = right.split('+').map((w) => w.trim()).filter(Boolean);

  // Every word gets a sign: +1 for addends, -1 for the result.
  const words = [...addends, ...results];
  const signs = [...addends.map(() => 1), ...results.map(() => -1)];

  // Collect the set of unique letters.
  const letters = [];
  const seen = new Set();
  for (const word of words) {
    for (const ch of word) {
      if (!seen.has(ch)) {
        seen.add(ch);
        letters.push(ch);
      }
    }
  }

  // Because a word's value is the sum of digit * placeValue for each letter,
  // the whole equation can be rewritten as a linear combination of the digits:
  //   Σ coefficient[letter] * digit[letter] == 0
  // where coefficient is the sum of place values in addends minus those in the
  // result. These coefficients depend only on word positions, not on assignment.
  const coefficient = {};
  for (let wi = 0; wi < words.length; wi++) {
    const word = words[wi];
    const sign = signs[wi];
    const len = word.length;
    let place = 1; // place value of the rightmost character
    for (let i = len - 1; i >= 0; i--) {
      coefficient[word[i]] = (coefficient[word[i]] || 0) + sign * place;
      place *= 10;
    }
  }

  // The leading letter of any multi-digit word cannot be zero.
  const leading = new Set();
  for (const word of words) {
    if (word.length > 1) {
      leading.add(word[0]);
    }
  }

  // Not enough distinct letters to be solvable, or too many for 10 digits.
  if (letters.length === 0 || letters.length > 10) {
    return null;
  }

  // Order letters by descending |coefficient| so the partial sum diverges
  // quickly and pruning becomes effective.
  const ordered = letters
    .map((l) => ({ letter: l, coeff: coefficient[l] }))
    .sort((a, b) => Math.abs(b.coeff) - Math.abs(a.coeff));

  // Suffix sum of |coefficient| for the pruning bound.
  const suffixMax = new Array(ordered.length + 1).fill(0);
  for (let i = ordered.length - 1; i >= 0; i--) {
    suffixMax[i] = suffixMax[i + 1] + Math.abs(ordered[i].coeff);
  }

  const assignment = new Array(ordered.length);
  const used = new Uint8Array(10); // used[digit] === 1 if the digit is taken
  let solution = null;

  function backtrack(idx, currentSum) {
    if (solution) {
      return;
    }

    // Prune: the remaining letters can change the sum by at most
    // suffixMax[idx] * 9, so if |currentSum| exceeds that, no digit assignment
    // can bring the total to zero.
    if (Math.abs(currentSum) > suffixMax[idx] * 9) {
      return;
    }

    if (idx === ordered.length) {
      if (currentSum === 0) {
        solution = {};
        for (let i = 0; i < ordered.length; i++) {
          solution[ordered[i].letter] = assignment[i];
        }
      }
      return;
    }

    const { letter, coeff } = ordered[idx];

    for (let d = 0; d <= 9; d++) {
      if (used[d]) {
        continue;
      }
      if (d === 0 && leading.has(letter)) {
        continue;
      }
      assignment[idx] = d;
      used[d] = 1;
      backtrack(idx + 1, currentSum + coeff * d);
      used[d] = 0;
      if (solution) {
        return;
      }
    }
  }

  backtrack(0, 0);

  return solution;
};
