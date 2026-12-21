import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.LinkedList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

class ForthEvaluator {

    // Built-in operations stored as lists of tokens (lowercase)
    private static final Map<String, List<String>> BUILTINS = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);

    static {
        BUILTINS.put("+", Arrays.asList("+"));
        BUILTINS.put("-", Arrays.asList("-"));
        BUILTINS.put("*", Arrays.asList("*"));
        BUILTINS.put("/", Arrays.asList("/"));
        BUILTINS.put("dup", Arrays.asList("dup"));
        BUILTINS.put("drop", Arrays.asList("drop"));
        BUILTINS.put("swap", Arrays.asList("swap"));
        BUILTINS.put("over", Arrays.asList("over"));
    }

    // User-defined words: name -> list of tokens
    private Map<String, List<String>> userDefined = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);

    List<Integer> evaluateProgram(List<String> input) {
        Deque<Integer> stack = new LinkedList<>();

        for (String line : input) {
            List<String> tokens = tokenize(line);
            int i = 0;
            while (i < tokens.size()) {
                String token = tokens.get(i);
                if (token.equals(":")) {
                    // Start of a definition
                    i++;
                    if (i >= tokens.size()) {
                        throw new IllegalArgumentException("Invalid definition");
                    }
                    String wordName = tokens.get(i).toLowerCase();
                    i++;
                    List<String> body = new ArrayList<>();
                    while (i < tokens.size() && !tokens.get(i).equals(";")) {
                        body.add(tokens.get(i).toLowerCase());
                        i++;
                    }
                    if (i >= tokens.size()) {
                        throw new IllegalArgumentException("Unterminated definition");
                    }
                    // i points to ';'
                    i++; // skip ';'

                    // Cannot redefine numbers
                    if (isNumber(wordName)) {
                        throw new IllegalArgumentException("Cannot redefine numbers");
                    }

                    userDefined.put(wordName, body);
                } else {
                    evaluateToken(token, stack);
                    i++;
                }
            }
        }

        return new ArrayList<>(stack);
    }

    private List<String> tokenize(String line) {
        List<String> tokens = new ArrayList<>();
        String[] parts = line.trim().split("\\s+");
        for (String part : parts) {
            if (!part.isEmpty()) {
                tokens.add(part.toLowerCase());
            }
        }
        return tokens;
    }

    private void evaluateToken(String token, Deque<Integer> stack) {
        // Check if it's a number
        if (isNumber(token)) {
            stack.push(Integer.parseInt(token));
            return;
        }

        // Check if it's a user-defined word
        if (userDefined.containsKey(token)) {
            List<String> body = userDefined.get(token);
            for (String subToken : body) {
                evaluateToken(subToken, stack);
            }
            return;
        }

        // Check if it's a builtin
        if (BUILTINS.containsKey(token)) {
            executeBuiltin(token, stack);
            return;
        }

        // Unknown word
        throw new IllegalArgumentException("No definition available for operator \"" + token + "\"");
    }

    private boolean isNumber(String token) {
        // A number is a sequence of one or more digits, optionally preceded by '-'
        if (token.startsWith("-") && token.length() > 1) {
            String digits = token.substring(1);
            return digits.matches("\\d+");
        }
        return token.matches("\\d+");
    }

    private void executeBuiltin(String token, Deque<Integer> stack) {
        switch (token) {
            case "+": {
                require(stack, 2, "Addition requires that the stack contain at least 2 values");
                int b = stack.pop();
                int a = stack.pop();
                stack.push(a + b);
                break;
            }
            case "-": {
                require(stack, 2, "Subtraction requires that the stack contain at least 2 values");
                int b = stack.pop();
                int a = stack.pop();
                stack.push(a - b);
                break;
            }
            case "*": {
                require(stack, 2, "Multiplication requires that the stack contain at least 2 values");
                int b = stack.pop();
                int a = stack.pop();
                stack.push(a * b);
                break;
            }
            case "/": {
                require(stack, 2, "Division requires that the stack contain at least 2 values");
                int b = stack.pop();
                int a = stack.pop();
                if (b == 0) {
                    throw new IllegalArgumentException("Division by 0 is not allowed");
                }
                stack.push(a / b);
                break;
            }
            case "dup": {
                require(stack, 1, "Duplicating requires that the stack contain at least 1 value");
                int a = stack.pop();
                stack.push(a);
                stack.push(a);
                break;
            }
            case "drop": {
                require(stack, 1, "Dropping requires that the stack contain at least 1 value");
                stack.pop();
                break;
            }
            case "swap": {
                require(stack, 2, "Swapping requires that the stack contain at least 2 values");
                int b = stack.pop();
                int a = stack.pop();
                stack.push(b);
                stack.push(a);
                break;
            }
            case "over": {
                require(stack, 2, "Overing requires that the stack contain at least 2 values");
                int b = stack.pop();
                int a = stack.pop();
                stack.push(a);
                stack.push(b);
                stack.push(a);
                break;
            }
        }
    }

    private void require(Deque<Integer> stack, int minSize, String message) {
        if (stack.size() < minSize) {
            throw new IllegalArgumentException(message);
        }
    }
}
