use std::collections::HashMap;
use std::iter::Iterator;

pub fn solve(input: &str) -> Option<HashMap<char, u8>> {
    // Parse the equation
    let equation = parse_equation(input);
    if equation.is_none() {
        return None;
    }
    
    let (left_side, right_side) = equation.unwrap();
    
    // Parse left and right sides into terms
    let left_terms = parse_terms(left_side);
    let right_terms = parse_terms(right_side);
    
    // Extract unique letters
    let mut all_letters = Vec::new();
    for term in left_terms.iter().chain(right_terms.iter()) {
        for c in term.1.chars() {
            all_letters.push(c);
        }
    }
    all_letters.sort_unstable();
    all_letters.dedup();
    
    // Check if we have more than 10 unique letters (impossible)
    if all_letters.len() > 10 {
        return None;
    }
    
    // Get the letters from the left side (first term) to check for leading zeros
    let left_first_letters: Vec<char> = left_terms.iter()
        .filter(|&&(op, term)| op == "" && term.len() > 0)
        .flat_map(|&(_, term)| term.chars().next())
        .collect();
    
    // Try all possible digit assignments
    for assignment in generate_assignments(&all_letters) {
        // Check for leading zeros
        if left_first_letters.iter().any(|&letter| assignment.get(letter) == Some(&0)) {
            continue;
        }
        
        // Check if the equation holds
        if check_equation(&left_terms, &right_terms, &assignment) {
            return Some(assignment);
        }
    }
    
    None
}

fn parse_equation(input: &str) -> Option<(&str, &str)> {
    // Remove whitespace and split by "=="
    let trimmed = input.trim();
    let parts: Vec<&str> = trimmed.split("==").collect();
    
    if parts.len() != 2 {
        return None;
    }
    
    let left = parts[0].trim();
    let right = parts[1].trim();
    
    Some((left, right))
}

fn parse_terms(s: &str) -> Vec<(&str, &str)> {
    let mut terms = Vec::new();
    let mut current = "";
    let mut operator = "";
    
    for c in s.chars() {
        if c.is_whitespace() {
            if current.is_empty() {
                operator = c;
            } else {
                terms.push((operator, current));
                current = "";
                operator = "";
            }
        } else {
            current.push(c);
        }
    }
    
    if current.is_empty() && operator.is_empty() {
        terms.push(("", current));
    } else if current.is_empty() {
        terms.push((operator, ""));
    } else if operator.is_empty() {
        terms.push(("", current));
    }
    
    terms
}

fn check_equation(
    left_terms: &[(&str, &str)], 
    right_terms: &[(&str, &str)], 
    assignment: &HashMap<char, u8>
) -> bool {
    // Calculate the left side sum
    let left_sum: u64 = left_terms.iter()
        .map(|&(_, term)| {
            let mut value = 0;
            let mut power = 1;
            
            for c in term.chars().rev() {
                if let Some(&digit) = assignment.get(&c) {
                    value += digit as u64 * power;
                    power *= 10;
                }
            }
            value
        })
        .sum();
    
    // Calculate the right side value
    let right_value: u64 = right_terms.iter()
        .map(|&(_, term)| {
            let mut value = 0;
            let mut power = 1;
            
            for c in term.chars().rev() {
                if let Some(&digit) = assignment.get(&c) {
                    value += digit as u64 * power;
                    power *= 10;
                }
            }
            value
        })
        .sum();
    
    left_sum == right_value
}

fn generate_assignments(letters: &[char]) -> Vec<HashMap<char, u8>> {
    let mut result = Vec::new();
    let mut assignment = HashMap::new();
    
    // Generate all possible digit assignments
    generate_permutations(letters, 0, &mut result, &mut assignment, &mut Vec::new());
    
    result
}

fn generate_permutations(
    letters: &[char], 
    index: usize, 
    result: &mut Vec<HashMap<char, u8>>, 
    assignment: &mut HashMap<char, u8>, 
    used_digits: &mut Vec<bool>
) {
    if index == letters.len() {
        result.push(assignment.clone());
        return;
    }
    
    let letter = letters[index];
    
    for digit in 0..10 {
        if !used_digits[digit] {
            used_digits[digit] = true;
            assignment.insert(letter, digit as u8);
            
            generate_permutations(letters, index + 1, result, assignment, used_digits);
            
            assignment.remove(&letter);
            used_digits[digit] = false;
        }
    }
}