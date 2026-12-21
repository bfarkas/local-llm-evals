import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

class ForthEvaluator {
    private Deque<Integer> stack = new ArrayDeque<>();
    private Map<String, List<String>> userDefinedWords = new HashMap<>();

    List<Integer> evaluateProgram(List<String> input) {
        stack.clear();
        userDefinedWords.clear();

        for (String line : input) {
            String[] tokens = line.toLowerCase().split("\\s+");
            for (int i = 0; i < tokens.length; i++) {
                String token = tokens[i];

                if (token.equals(":")) {
                    // Start of a user-defined word definition
                    i++;
                    String wordName = tokens[i];

                    // Cannot redefine numbers
                    try {
                        Integer.parseInt(wordName);
                        throw new IllegalArgumentException("Cannot redefine numbers");
                    } catch (NumberFormatException e) {
                        // Not a number, allowed
                    }

                    // Collect and expand the definition
                    List<String> definition = new ArrayList<>();
                    i++;
                    while (!tokens[i].equals(";")) {
                        String word = tokens[i];
                        if (userDefinedWords.containsKey(word)) {
                            // Expand nested words at definition time (snapshot)
                            definition.addAll(userDefinedWords.get(word));
                        } else {
                            definition.add(word);
                        }
                        i++;
                    }
                    // Skip the semicolon
                    userDefinedWords.put(wordName.toLowerCase(), definition);

                } else {
                    evaluateToken(token);
                }
            }
        }

        return new ArrayList<>(stack);
    }

    private void evaluateToken(String token) {
        // Check if it's a user-defined word
        if (userDefinedWords.containsKey(token)) {
            List<String> definition = userDefinedWords.get(token);
            for (String word : definition) {
                evaluateToken(word);
            }
            return;
        }

        switch (token) {
            case "+": {
                checkStack(2, "Addition");
                int b = stack.removeLast();
                int a = stack.removeLast();
                stack.addLast(a + b);
                break;
            }
            case "-": {
                checkStack(2, "Subtraction");
                int b = stack.removeLast();
                int a = stack.removeLast();
                stack.addLast(a - b);
                break;
            }
            case "*": {
                checkStack(2, "Multiplication");
                int b = stack.removeLast();
                int a = stack.removeLast();
                stack.addLast(a * b);
                break;
            }
            case "/": {
                checkStack(2, "Division");
                int b = stack.removeLast();
                int a = stack.removeLast();
                if (b == 0) throw new IllegalArgumentException("Division by 0 is not allowed");
                stack.addLast(a / b);
                break;
            }
            case "dup": {
                checkStack(1, "Duplicating");
                int a = stack.removeLast();
                stack.addLast(a);
                stack.addLast(a);
                break;
            }
            case "drop": {
                checkStack(1, "Dropping");
                stack.removeLast();
                break;
            }
            case "swap": {
                checkStack(2, "Swapping");
                int b = stack.removeLast();
                int a = stack.removeLast();
                stack.addLast(b);
                stack.addLast(a);
                break;
            }
            case "over": {
                checkStack(2, "Overing");
                int b = stack.removeLast();
                int a = stack.removeLast();
                stack.addLast(a);
                stack.addLast(b);
                stack.addLast(a);
                break;
            }
            default: {
                try {
                    stack.addLast(Integer.parseInt(token));
                } catch (NumberFormatException e) {
                    throw new IllegalArgumentException("No definition available for operator \"" + token + "\"");
                }
            }
        }
    }

    private void checkStack(int needed, String actionName) {
        if (stack.size() < needed) {
            switch (actionName) {
                case "Addition":
                    throw new IllegalArgumentException("Addition requires that the stack contain at least 2 values");
                case "Subtraction":
                    throw new IllegalArgumentException("Subtraction requires that the stack contain at least 2 values");
                case "Multiplication":
                    throw new IllegalArgumentException("Multiplication requires that the stack contain at least 2 values");
                case "Division":
                    throw new IllegalArgumentException("Division requires that the stack contain at least 2 values");
                case "Duplicating":
                    throw new IllegalArgumentException("Duplicating requires that the stack contain at least 1 value");
                case "Dropping":
                    throw new IllegalArgumentException("Dropping requires that the stack contain at least 1 value");
                case "Swapping":
                    throw new IllegalArgumentException("Swapping requires that the stack contain at least 2 values");
                case "Overing":
                    throw new IllegalArgumentException("Overing requires that the stack contain at least 2 values");
                default:
                    throw new IllegalArgumentException("Unknown action: " + actionName);
            }
        }
    }
}
