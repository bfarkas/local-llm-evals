use std::collections::{HashMap, HashSet};

pub fn solve(input: &str) -> Option<HashMap<char, u8>> {
    // Parse the equation: split on "=="
    let parts: Vec<&str> = input.split("==").collect();
    let left_terms: Vec<&str> = parts[0]
        .split('+')
        .map(|s| s.trim())
        .collect();
    let right_term = parts[1].trim();

    // Compute coefficients for each letter and track leading letters
    let mut coefficients: HashMap<char, i64> = HashMap::new();
    let mut leading_letters: HashSet<char> = HashSet::new();

    // Process left side terms (positive coefficients)
    for term in &left_terms {
        let chars: Vec<char> = term.chars().collect();
        leading_letters.insert(chars[0]);
        for (i, &c) in chars.iter().rev().enumerate() {
            *coefficients.entry(c).or_insert(0) += 10i64.pow(i as u32);
        }
    }

    // Process right side term (negative coefficients)
    let chars: Vec<char> = right_term.chars().collect();
    leading_letters.insert(chars[0]);
    for (i, &c) in chars.iter().rev().enumerate() {
        *coefficients.entry(c).or_insert(0) -= 10i64.pow(i as u32);
    }

    // Collect unique letters and sort by absolute coefficient (largest first for better pruning)
    let mut letters: Vec<char> = coefficients.keys().cloned().collect();
    letters.sort_by(|a, b| {
        let abs_a = coefficients[a].abs();
        let abs_b = coefficients[b].abs();
        abs_b.cmp(&abs_a)
    });

    let n = letters.len();
    let coeffs: Vec<i64> = letters.iter().map(|c| coefficients[c]).collect();

    // Try all permutations of digits
    let mut used = vec![false; 10];
    let mut assignment = vec![0u8; n];

    solve_recursive(&letters, &coeffs, &leading_letters, &mut used, &mut assignment, 0, 0)
}

fn solve_recursive(
    letters: &[char],
    coefficients: &[i64],
    leading_letters: &HashSet<char>,
    used: &mut [bool],
    assignment: &mut [u8],
    idx: usize,
    partial_sum: i64,
) -> Option<HashMap<char, u8>> {
    if idx == letters.len() {
        if partial_sum == 0 {
            return Some(
                letters
                    .iter()
                    .enumerate()
                    .map(|(i, &c)| (c, assignment[i]))
                    .collect(),
            );
        }
        return None;
    }

    let c = letters[idx];
    let coeff = coefficients[idx];

    // Determine the range of digits to try
    let start = if leading_letters.contains(&c) { 1 } else { 0 };

    for d in start..=9 {
        if used[d as usize] {
            continue;
        }
        used[d as usize] = true;
        assignment[idx] = d;

        let new_sum = partial_sum + coeff * d as i64;

        // Pruning: check if remaining letters can possibly bring us back to 0
        // Compute max/min possible contribution from remaining letters
        let mut max_remaining = 0i64;
        let mut min_remaining = 0i64;
        let mut remaining_used = used.to_vec();
        remaining_used[d as usize] = false;

        for j in (idx + 1)..letters.len() {
            let coeff_j = coefficients[j];
            let is_leading = leading_letters.contains(&letters[j]);

            // Find max and min available digits for this letter
            let mut max_d = 0i64;
            let mut min_d = 0i64;

            // Find max: iterate from 9 down
            for dd in ((if is_leading { 1 } else { 0 })..=9).rev() {
                if !remaining_used[dd] {
                    max_d = dd as i64;
                    break;
                }
            }
            // Find min: iterate from start up
            for dd in (if is_leading { 1 } else { 0 })..=9 {
                if !remaining_used[dd] {
                    min_d = dd as i64;
                    break;
                }
            }

            // For each remaining letter, compute max/min contribution
            if coeff_j >= 0 {
                max_remaining += coeff_j * max_d;
                min_remaining += coeff_j * min_d;
            } else {
                max_remaining += coeff_j * min_d;
                min_remaining += coeff_j * max_d;
            }
        }

        // Check if 0 is reachable
        if new_sum + min_remaining > 0 || new_sum + max_remaining < 0 {
            used[d as usize] = false;
            continue;
        }

        if let Some(result) = solve_recursive(
            letters,
            coefficients,
            leading_letters,
            used,
            assignment,
            idx + 1,
            new_sum,
        ) {
            return Some(result);
        }

        used[d as usize] = false;
    }

    None
}
