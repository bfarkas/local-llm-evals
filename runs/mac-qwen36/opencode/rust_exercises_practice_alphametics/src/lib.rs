use std::collections::HashMap;

pub fn solve(input: &str) -> Option<HashMap<char, u8>> {
    // Parse: "A + B == C" -> left side words, right side word
    let (left_str, right_str) = input.split_once("==")?;
    let left_words: Vec<&str> = left_str.split_whitespace().collect();
    let right_word = right_str.trim();

    // Collect unique letters and track leading letters
    let mut letters: Vec<char> = Vec::new();
    let mut letter_used: Vec<bool> = vec![false; 26];
    let mut leading_letters: Vec<char> = Vec::new();

    // Helper: extract unique letters from a word
    let mut extract_letters = |word: &str, _is_result: bool| {
        let chars: Vec<char> = word.chars().filter(|c| c.is_ascii_alphabetic()).collect();
        let len = chars.len();
        // Leading letter of multi-digit word can't be zero
        if len > 1 {
            leading_letters.push(chars[0]);
        }
        for &c in &chars {
            let idx = (c as u8 - b'A') as usize;
            if !letter_used[idx] {
                letter_used[idx] = true;
                letters.push(c);
            }
        }
    };

    for &w in &left_words {
        extract_letters(w, false);
    }
    extract_letters(right_word, true);

    let n = letters.len();
    if n > 10 {
        return None; // Can't have more than 10 unique letters (digits 0-9)
    }

    // Compute coefficient for each letter
    // coeff[i] = sum of place values for addends - place value for result
    let mut coeff = vec![0i64; n];
    let mut letter_idx = HashMap::new();
    for i in 0..n {
        letter_idx.insert(letters[i], i);
    }

    // Process left side (addends)
    for &w in &left_words {
        let chars: Vec<char> = w.chars().filter(|c| c.is_ascii_alphabetic()).collect();
        let len = chars.len();
        for j in 0..len {
            let c = chars[j];
            let place = 10i64.pow((len - 1 - j) as u32);
            coeff[letter_idx[&c]] += place;
        }
    }

    // Process right side (result, subtracted)
    {
        let chars: Vec<char> = right_word.chars().filter(|c| c.is_ascii_alphabetic()).collect();
        let len = chars.len();
        for j in 0..len {
            let c = chars[j];
            let place = 10i64.pow((len - 1 - j) as u32);
            coeff[letter_idx[&c]] -= place;
        }
    }

    // Precompute which letter indices are leading letters
    let leading_set: std::collections::HashSet<char> = leading_letters.into_iter().collect();

    // Sort letters by absolute coefficient descending for better pruning
    let mut order: Vec<usize> = (0..n).collect();
    order.sort_by(|a, b| {
        coeff[*b].abs().cmp(&coeff[*a].abs())
    });

    // Backtracking solver
    fn backtrack(
        order: &[usize],
        coeff: &[i64],
        assigned: &mut Vec<Option<u8>>,
        used_digits: u16,
        pos: usize,
        running_sum: i64,
        leading_set: &std::collections::HashSet<char>,
        letters: &[char],
        n: usize,
    ) -> Option<HashMap<char, u8>> {
        if pos == n {
            if running_sum == 0 {
                let mut result = HashMap::new();
                for i in 0..n {
                    if let Some(d) = assigned[i] {
                        result.insert(letters[order[i]], d);
                    }
                }
                return Some(result);
            }
            return None;
        }

        let idx = order[pos];
        let c = letters[idx];
        let c_leading = leading_set.contains(&c);

        // Try digits 0-9
        for d in 0..10 {
            let mask = 1 << d;
            if used_digits & mask != 0 {
                continue;
            }
            if d == 0 && c_leading {
                continue;
            }

            let new_sum = running_sum + coeff[idx] * d as i64;

            assigned[pos] = Some(d);
            if let Some(r) = backtrack(order, coeff, assigned, used_digits | mask, pos + 1, new_sum, leading_set, letters, n) {
                return Some(r);
            }
            assigned[pos] = None;
        }

        None
    }

    let mut assigned = vec![None; n];
    let result = backtrack(
        &order,
        &coeff,
        &mut assigned,
        0,
        0,
        0,
        &leading_set,
        &letters,
        n,
    );
    result
}
