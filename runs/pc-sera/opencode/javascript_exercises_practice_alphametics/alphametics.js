import { permutations } from 'iter-ops';

export const solve = (puzzle) => {
  // Parse the puzzle equation
  const equation = puzzle.replace(/\s+/g, '');
  const [leftSide, rightSide] = equation.split('==');
  
  // Extract all terms from both sides
  const leftTerms = leftSide.split('+');
  const rightTerms = [rightSide];
  
  // Extract all unique letters
  const allLetters = new Set();
  leftTerms.forEach(term => {
    for (const letter of term) {
      if (letter.match(/[A-Z]/)) allLetters.add(letter);
    }
  });
  rightTerms.forEach(term => {
    for (const letter of term) {
      if (letter.match(/[A-Z]/)) allLetters.add(letter);
    }
  });
  
  const letters = Array.from(allLetters);
  const uniqueLetters = letters.length;
  
  // If there are more than 10 unique letters, it's impossible
  if (uniqueLetters > 10) return null;
  
  // Get the first N letters that appear in the left side (these cannot be zero)
  const leadingLetters = new Set();
  leftTerms.forEach(term => {
    if (term.length > 1) leadingLetters.add(term[0]);
  });
  
  // Convert letters to array for easier manipulation
  const letterArray = Array.from(leadingLetters).concat(
    Array.from(allLetters).filter(letter => !leadingLetters.has(letter))
  );
  
  // Generate all possible digit assignments
  const digits = Array.from({ length: 10 }, (_, i) => i);
  
  outer: for (const permutation of permutations(digits, uniqueLetters)) {
    const assignment = Object.fromEntries(letterArray.map((letter, index) => [letter, permutation[index]]));
    
    // Check if any leading letter is zero
    for (const letter of leadingLetters) {
      if (assignment[letter] === 0) continue outer;
    }
    
    // Check if all letters have unique digits
    const usedDigits = new Set(permutation);
    if (usedDigits.size !== uniqueLetters) continue outer;
    
    // Calculate the values of each term
    const leftSum = leftTerms.reduce((sum, term) => {
      let value = 0;
      for (const letter of term) {
        if (letter.match(/[A-Z]/)) {
          value = value * 10 + assignment[letter];
        }
      }
      return sum + value;
    }, 0);
    
    const rightValue = rightTerms[0].split('').reduce((value, letter) => {
      if (letter.match(/[A-Z]/)) {
        value = value * 10 + assignment[letter];
      }
      return value;
    }, 0);
    
    // Check if the equation holds
    if (leftSum === rightValue) {
      // Return only the letters that appear in the puzzle
      const result = {};
      for (const letter of letters) {
        result[letter] = assignment[letter];
      }
      return result;
    }
  }
  
  return null;
};