//
// This is only a SKELETON file for the 'Alphametics' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export const solve = (puzzle) => {
  // Parse the puzzle: "SEND + MORE == MONEY"
  const parts = puzzle.split('==');
  if (parts.length !== 2) return null;

  const leftSide = parts[0].split('+').map((s) => s.trim());
  const rightSide = parts[1].trim();

  // Extract all words
  const allWords = [...leftSide, rightSide];

  // Find all unique letters
  const letters = new Set();
  for (const word of allWords) {
    for (const ch of word) {
      letters.add(ch);
    }
  }

  if (letters.size > 10) return null; // More than 10 unique letters = impossible

  const letterArray = Array.from(letters);

  // Identify leading letters (first letter of multi-digit words)
  const leadingLetters = new Set();
  for (const word of allWords) {
    if (word.length > 1) {
      leadingLetters.add(word[0]);
    }
  }

  // Calculate coefficients for each letter
  // For each word, the rightmost letter has coefficient 10^0, next 10^1, etc.
  // Left side words add, right side word subtracts
  const coefficients = {};
  for (const letter of letterArray) {
    coefficients[letter] = 0;
  }

  for (const word of leftSide) {
    for (let i = 0; i < word.length; i++) {
      const ch = word[word.length - 1 - i];
      coefficients[ch] += Math.pow(10, i);
    }
  }

  for (let i = 0; i < rightSide.length; i++) {
    const ch = rightSide[rightSide.length - 1 - i];
    coefficients[ch] -= Math.pow(10, i);
  }

  // Sort letters by coefficient absolute value (descending) for better pruning
  const sortedLetters = letterArray.slice().sort((a, b) => {
    return Math.abs(coefficients[b]) - Math.abs(coefficients[a]);
  });

  // Backtracking solver
  const usedDigits = new Array(10).fill(false);
  const assignment = {};

  const n = sortedLetters.length;

  // Build a list of (letter, coefficient) pairs in sorted order
  const letterCoeffs = sortedLetters.map((l) => [l, coefficients[l]]);

  // Compute max/min contribution from remaining letters given available digits
  // Uses greedy assignment: sort letters by coefficient, assign digits optimally
  function computeBounds(remainingLetters, availableDigits) {
    const k = remainingLetters.length;
    if (k === 0) return { maxContrib: 0, minContrib: 0 };

    // Sort remaining letters by coefficient descending
    const sorted = remainingLetters.slice().sort((a, b) => b[1] - a[1]);

    // For max: assign largest digits to largest positive coeffs,
    // smallest digits to most negative coeffs
    const sortedAvailAsc = availableDigits.slice().sort((a, b) => a - b);
    const sortedAvailDesc = availableDigits.slice().sort((a, b) => b - a);

    // Max: positive coeffs get largest digits, negative get smallest
    let maxContrib = 0;
    let minContrib = 0;

    // For max: use greedy - assign digits to maximize sum
    const maxAvail = availableDigits.slice();
    for (const [letter, coeff] of sorted) {
      if (coeff >= 0) {
        // Assign largest available digit
        const idx = maxAvail.indexOf(Math.max(...maxAvail));
        maxContrib += coeff * maxAvail[idx];
        maxAvail.splice(idx, 1);
      } else {
        // Assign smallest available digit (to minimize the negative impact)
        const idx = maxAvail.indexOf(Math.min(...maxAvail));
        maxContrib += coeff * maxAvail[idx];
        maxAvail.splice(idx, 1);
      }
    }

    // For min: use greedy - assign digits to minimize sum
    const minAvail = availableDigits.slice();
    for (const [letter, coeff] of sorted) {
      if (coeff >= 0) {
        // Assign smallest available digit
        const idx = minAvail.indexOf(Math.min(...minAvail));
        minContrib += coeff * minAvail[idx];
        minAvail.splice(idx, 1);
      } else {
        // Assign largest available digit (to maximize the negative impact)
        const idx = minAvail.indexOf(Math.max(...minAvail));
        minContrib += coeff * minAvail[idx];
        minAvail.splice(idx, 1);
      }
    }

    return { maxContrib, minContrib };
  }

  function solveAt(index, partialSum) {
    if (index === n) {
      return partialSum === 0;
    }

    const [letter, coeff] = letterCoeffs[index];

    // Determine which digits are available
    const availableDigits = [];
    for (let d = 0; d <= 9; d++) {
      if (!usedDigits[d]) {
        availableDigits.push(d);
      }
    }

    // Check if this letter is a leading letter
    const isLeading = leadingLetters.has(letter);

    // Filter out 0 for leading letters
    const digitsToTry = isLeading
      ? availableDigits.filter((d) => d !== 0)
      : availableDigits;

    // Sort digits to try by how well they align with the coefficient
    const sortedDigits = digitsToTry.slice().sort((a, b) =>
      coeff >= 0 ? b - a : a - b
    );

    // Precompute remaining letters and their bounds
    const remainingLetters = letterCoeffs.slice(index + 1);

    for (const digit of sortedDigits) {
      const newPartialSum = partialSum + coeff * digit;

      // Compute bounds for remaining letters after assigning this digit
      const remainingAvail = availableDigits.filter((d) => d !== digit);
      const { maxContrib, minContrib } = computeBounds(remainingLetters, remainingAvail);

      // Check if 0 is reachable
      if (newPartialSum + minContrib > 0 || newPartialSum + maxContrib < 0) {
        continue;
      }

      usedDigits[digit] = true;
      assignment[letter] = digit;

      if (solveAt(index + 1, newPartialSum)) {
        return true;
      }

      usedDigits[digit] = false;
      delete assignment[letter];
    }

    return false;
  }

  if (solveAt(0, 0)) {
    const result = {};
    for (const letter of letterArray) {
      result[letter] = assignment[letter];
    }
    return result;
  }

  return null;
};
