use std::collections::{HashMap, HashSet};

pub fn solve(input: &str) -> Option<HashMap<char, u8>> {
    let mut parts = input.split("==");
    let addend_part = parts.next()?.trim();
    let sum_part = parts.next()?.trim();
    if parts.next().is_some() {
        return None;
    }
    if addend_part.is_empty() || sum_part.is_empty() {
        return None;
    }

    let addends: Vec<&str> = addend_part.split('+').map(str::trim).collect();
    if addends.is_empty() || addends.iter().any(|w| w.is_empty()) {
        return None;
    }
    let sum = sum_part;

    let mut letters: Vec<char> = Vec::new();
    let mut seen: HashSet<char> = HashSet::new();
    for w in addends.iter().copied().chain(std::iter::once(sum)) {
        if !w.chars().all(|c| c.is_ascii_alphabetic()) {
            return None;
        }
        for c in w.chars() {
            if seen.insert(c) {
                letters.push(c);
            }
        }
    }
    if letters.is_empty() || letters.len() > 10 {
        return None;
    }

    // Weight of each letter across all addend words and across the sum word.
    // Weight for letter L = sum of 10^position over all positions where L appears.
    let mut addend_w: HashMap<char, u64> = HashMap::new();
    let mut sum_w: HashMap<char, u64> = HashMap::new();
    let mut leading: HashSet<char> = HashSet::new();

    for w in addends.iter().copied() {
        let len = w.chars().count();
        if len > 1 {
            leading.insert(w.chars().next().unwrap());
        }
        for (i, c) in w.chars().enumerate() {
            let pos = (len - 1 - i) as u32;
            *addend_w.entry(c).or_default() += 10u64.pow(pos);
        }
    }
    {
        let len = sum.chars().count();
        if len > 1 {
            leading.insert(sum.chars().next().unwrap());
        }
        for (i, c) in sum.chars().enumerate() {
            let pos = (len - 1 - i) as u32;
            *sum_w.entry(c).or_default() += 10u64.pow(pos);
        }
    }

    // Order letters: leading-position letters first (fewer valid digits), then the rest.
    let mut order: Vec<char> = Vec::new();
    for &c in &letters {
        if leading.contains(&c) {
            order.push(c);
        }
    }
    for &c in &letters {
        if !leading.contains(&c) {
            order.push(c);
        }
    }

    let n = order.len();
    let mut addend_weights = [0u64; 10];
    let mut sum_weights = [0u64; 10];
    let mut is_leading = [false; 10];
    for (i, &c) in order.iter().enumerate() {
        addend_weights[i] = *addend_w.get(&c).unwrap_or(&0);
        sum_weights[i] = *sum_w.get(&c).unwrap_or(&0);
        is_leading[i] = leading.contains(&c);
    }

    let mut assign = [0u8; 10];
    let mut used = [false; 10];

    if let Some(solution) = dfs(
        0,
        &mut assign,
        &mut used,
        &order,
        &addend_weights,
        &sum_weights,
        &is_leading,
        n,
    ) {
        return Some(solution);
    }
    None
}

#[allow(clippy::too_many_arguments)]
fn dfs(
    idx: usize,
    assign: &mut [u8; 10],
    used: &mut [bool; 10],
    order: &[char],
    addend_weights: &[u64; 10],
    sum_weights: &[u64; 10],
    is_leading: &[bool; 10],
    n: usize,
) -> Option<HashMap<char, u8>> {
    if idx == n {
        let mut addend_total = 0u64;
        let mut sum_total = 0u64;
        for i in 0..n {
            addend_total += assign[i] as u64 * addend_weights[i];
            sum_total += assign[i] as u64 * sum_weights[i];
        }
        if addend_total == sum_total {
            let mut map = HashMap::new();
            for i in 0..n {
                map.insert(order[i], assign[i]);
            }
            return Some(map);
        }
        return None;
    }

    let c = order[idx];
    for d in 0..=9u8 {
        if used[d as usize] {
            continue;
        }
        if is_leading[idx] && d == 0 {
            continue;
        }
        used[d as usize] = true;
        assign[idx] = d;
        if let Some(solution) = dfs(
            idx + 1,
            assign,
            used,
            order,
            addend_weights,
            sum_weights,
            is_leading,
            n,
        ) {
            return Some(solution);
        }
        used[d as usize] = false;
    }
    None
}
