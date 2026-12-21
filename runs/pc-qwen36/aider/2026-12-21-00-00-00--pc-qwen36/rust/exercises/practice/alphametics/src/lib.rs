use std::collections::{HashMap, HashSet};

pub fn solve(input: &str) -> Option<HashMap<char, u8>> {
    let parts: Vec<&str> = input.split('=').collect();
    if parts.len() != 2 {
        return None;
    }
    let left: Vec<&str> = parts[0].split('+').map(|s| s.trim()).collect();
    let right = parts[1].trim();

    let mut coeffs = HashMap::new();
    let mut leading = HashSet::new();

    for &word in &left {
        let chars: Vec<char> = word.chars().filter(|c| c.is_alphabetic()).collect();
        if chars.len() > 1 {
            leading.insert(chars[0]);
        }
        for (i, &c) in chars.iter().enumerate() {
            let place = 10usize.pow((chars.len() - 1 - i) as u32);
            *coeffs.entry(c).or_insert(0) += place as i64;
        }
    }

    let chars: Vec<char> = right.chars().filter(|c| c.is_alphabetic()).collect();
    if chars.len() > 1 {
        leading.insert(chars[0]);
    }
    for (i, &c) in chars.iter().enumerate() {
        let place = 10usize.pow((chars.len() - 1 - i) as u32);
        *coeffs.entry(c).or_insert(0) -= place as i64;
    }

    let mut letters: Vec<char> = coeffs.keys().cloned().collect();
    letters.sort();

    if letters.len() > 10 {
        return None;
    }

    let mut used = [false; 10];
    let mut assignment = [0u8; 26];

    backtrack(0, &letters, &coeffs, &leading, &mut used, &mut assignment)
}

fn backtrack(
    idx: usize,
    letters: &[char],
    coeffs: &HashMap<char, i64>,
    leading: &HashSet<char>,
    used: &mut [bool; 10],
    assignment: &mut [u8; 26],
) -> Option<HashMap<char, u8>> {
    if idx == letters.len() {
        let sum: i64 = letters.iter().map(|&c| coeffs[&c] * assignment[c as usize - 'A' as usize] as i64).sum();
        if sum == 0 {
            let mut map = HashMap::new();
            for &c in letters {
                map.insert(c, assignment[c as usize - 'A' as usize]);
            }
            return Some(map);
        }
        return None;
    }

    let c = letters[idx];
    let min_d = if leading.contains(&c) { 1 } else { 0 };

    for d in min_d..=9 {
        if !used[d] {
            used[d] = true;
            assignment[c as usize - 'A' as usize] = d as u8;
            if let Some(res) = backtrack(idx + 1, letters, coeffs, leading, used, assignment) {
                return Some(res);
            }
            used[d] = false;
        }
    }
    None
}
