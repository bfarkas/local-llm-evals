use std::collections::{HashMap, HashSet};

/// Parses `addend + addend + ... == summand` into per-letter coefficients
/// (addends positive, summand negative; a valid assignment totals zero) and
/// the set of letters leading a multi-character word (may not be zero).
fn parse_puzzle(puzzle: &str) -> Option<(HashMap<char, i64>, HashSet<char>)> {
    let (left, right) = puzzle.split_once("==")?;
    let mut coefficients: HashMap<char, i64> = HashMap::new();
    let mut leading: HashSet<char> = HashSet::new();
    {
        let mut insert = |term: &str, sign: i64| {
            let letters: Vec<char> = term.trim().chars().collect();
            if letters.len() > 1 {
                leading.insert(letters[0]);
            }
            let mut power = sign;
            for &letter in letters.iter().rev() {
                *coefficients.entry(letter).or_insert(0) += power;
                power *= 10;
            }
        };
        for term in left.split('+') {
            insert(term, 1);
        }
        insert(right, -1);
    }
    Some((coefficients, leading))
}

/// Backtracking: assigns a distinct digit to each letter, skipping used
/// digits and zero for leading letters. `total` tracks the running value of
/// the equation; a complete assignment with total == 0 is a solution.
fn assign(
    index: usize,
    letters: &[char],
    coeffs: &[i64],
    leading: &HashSet<char>,
    assignment: &mut [u8],
    used: &mut [bool; 10],
    total: i64,
) -> bool {
    if index == letters.len() {
        return total == 0;
    }
    let letter = letters[index];
    for digit in 0..=9u8 {
        if used[digit as usize] || (digit == 0 && leading.contains(&letter)) {
            continue;
        }
        used[digit as usize] = true;
        assignment[index] = digit;
        if assign(
            index + 1,
            letters,
            coeffs,
            leading,
            assignment,
            used,
            total + coeffs[index] * i64::from(digit),
        ) {
            return true;
        }
        used[digit as usize] = false;
    }
    false
}

pub fn solve(puzzle: &str) -> Option<HashMap<char, u8>> {
    let (coefficients, leading) = parse_puzzle(puzzle)?;
    let mut pairs: Vec<(char, i64)> = coefficients.into_iter().collect();
    pairs.sort_unstable();
    let letters: Vec<char> = pairs.iter().map(|&(c, _)| c).collect();
    let coeffs: Vec<i64> = pairs.iter().map(|&(_, v)| v).collect();

    let mut assignment = vec![0u8; letters.len()];
    let mut used = [false; 10];
    if assign(0, &letters, &coeffs, &leading, &mut assignment, &mut used, 0) {
        return Some(letters.into_iter().zip(assignment).collect());
    }
    None
}