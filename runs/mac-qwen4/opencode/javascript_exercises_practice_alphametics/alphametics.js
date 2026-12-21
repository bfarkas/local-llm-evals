//
// Solution for the 'Alphametics' exercise.
//

export const solve = (puzzle) => {
  const [left, right] = puzzle.split('==');
  const addends = left.split('+').map((w) => w.trim());
  const result = right.trim();

  const allWords = [...addends, result];
  const letters = new Set();
  for (const word of allWords) {
    for (const ch of word) letters.add(ch);
  }
  if (letters.size > 10) return null;

  const leading = new Set();
  for (const word of allWords) {
    if (word.length > 1) leading.add(word[0]);
  }

  const maxAddendLen = Math.max(...addends.map((w) => w.length));
  if (result.length < maxAddendLen || result.length > maxAddendLen + 1) {
    return null;
  }

  const assignment = {};
  const used = new Set();

  const solveColumn = (c, carry) => {
    if (c === result.length) return carry === 0;

    const counts = new Map();
    for (const word of addends) {
      const pos = word.length - 1 - c;
      if (pos < 0) continue;
      const ch = word[pos];
      counts.set(ch, (counts.get(ch) || 0) + 1);
    }

    const resultCh = result[result.length - 1 - c];
    const newLetters = [];
    let baseSum = 0;
    for (const [ch, count] of counts) {
      if (ch in assignment) {
        baseSum += count * assignment[ch];
      } else {
        newLetters.push([ch, count]);
      }
    }

    const tryAssign = (i, sum) => {
      if (i === newLetters.length) {
        const total = sum + carry;
        const digit = total % 10;
        const newCarry = Math.floor(total / 10);
        if (!(resultCh in assignment)) {
          if (used.has(digit)) return false;
          if (digit === 0 && leading.has(resultCh)) return false;
          used.add(digit);
          assignment[resultCh] = digit;
          const ok = solveColumn(c + 1, newCarry);
          used.delete(digit);
          delete assignment[resultCh];
          return ok;
        }
        if (assignment[resultCh] !== digit) return false;
        return solveColumn(c + 1, newCarry);
      }
      const [ch, count] = newLetters[i];
      for (let d = 0; d <= 9; d++) {
        if (used.has(d)) continue;
        if (d === 0 && leading.has(ch)) continue;
        used.add(d);
        assignment[ch] = d;
        if (tryAssign(i + 1, sum + count * d)) return true;
        used.delete(d);
        delete assignment[ch];
      }
      return false;
    };

    return tryAssign(0, baseSum);
  };

  return solveColumn(0, 0) ? { ...assignment } : null;
};