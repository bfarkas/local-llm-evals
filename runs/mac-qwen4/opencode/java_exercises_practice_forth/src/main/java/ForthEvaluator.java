import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.UnaryOperator;
import java.util.regex.Pattern;

class ForthEvaluator {

    private static final Pattern NUMBER_PATTERN = Pattern.compile("-?\\d+");

    private static final Map<String, UnaryOperator<Deque<Integer>>> BUILT_INS = builtIns();

    List<Integer> evaluateProgram(List<String> input) {
        List<String> tokens = tokenize(input);
        Deque<Integer> stack = new ArrayDeque<>();
        Map<String, List<String>> userOps = new HashMap<>();

        int i = 0;
        while (i < tokens.size()) {
            String token = tokens.get(i++);

            if (token.equals(":")) {
                i = defineWord(tokens, i - 1, userOps);
            } else if (NUMBER_PATTERN.matcher(token).matches()) {
                stack.push(Integer.parseInt(token));
            } else {
                String op = token.toLowerCase();

                if (userOps.containsKey(op)) {
                    tokens.addAll(i, userOps.get(op));
                } else if (BUILT_INS.containsKey(op)) {
                    BUILT_INS.get(op).apply(stack);
                } else {
                    throw new IllegalArgumentException("No definition available for operator \"" + op + "\"");
                }
            }
        }

        List<Integer> result = new ArrayList<>(stack);
        Collections.reverse(result);
        return result;
    }

    private static List<String> tokenize(List<String> input) {
        List<String> tokens = new ArrayList<>();
        for (String line : input) {
            for (String token : line.trim().split("\\s+")) {
                if (!token.isEmpty()) {
                    tokens.add(token);
                }
            }
        }
        return tokens;
    }

    private static int defineWord(List<String> tokens, int start, Map<String, List<String>> userOps) {
        String name = tokens.get(start + 1);
        if (NUMBER_PATTERN.matcher(name).matches()) {
            throw new IllegalArgumentException("Cannot redefine numbers");
        }

        List<String> body = new ArrayList<>();
        int i = start + 2;
        while (i < tokens.size() && !tokens.get(i).equals(";")) {
            String token = tokens.get(i);
            String op = token.toLowerCase();
            if (userOps.containsKey(op)) {
                body.addAll(userOps.get(op));
            } else {
                body.add(token);
            }
            i++;
        }

        if (i >= tokens.size()) {
            throw new IllegalArgumentException("Incomplete operation definition");
        }

        userOps.put(name.toLowerCase(), body);
        return i + 1;
    }

    private static void requireSize(Deque<Integer> stack, int min, String operation) {
        if (stack.size() < min) {
            throw new IllegalArgumentException(
                    operation + " requires that the stack contain at least " + min
                            + (min == 1 ? " value" : " values"));
        }
    }

    private static Map<String, UnaryOperator<Deque<Integer>>> builtIns() {
        Map<String, UnaryOperator<Deque<Integer>>> ops = new HashMap<>();

        ops.put("+", stack -> {
            requireSize(stack, 2, "Addition");
            stack.push(stack.pop() + stack.pop());
            return stack;
        });

        ops.put("-", stack -> {
            requireSize(stack, 2, "Subtraction");
            int top = stack.pop();
            int second = stack.pop();
            stack.push(second - top);
            return stack;
        });

        ops.put("*", stack -> {
            requireSize(stack, 2, "Multiplication");
            stack.push(stack.pop() * stack.pop());
            return stack;
        });

        ops.put("/", stack -> {
            requireSize(stack, 2, "Division");
            int divisor = stack.pop();
            int dividend = stack.pop();
            if (divisor == 0) {
                throw new IllegalArgumentException("Division by 0 is not allowed");
            }
            stack.push(dividend / divisor);
            return stack;
        });

        ops.put("dup", stack -> {
            requireSize(stack, 1, "Duplicating");
            stack.push(stack.peek());
            return stack;
        });

        ops.put("drop", stack -> {
            requireSize(stack, 1, "Dropping");
            stack.pop();
            return stack;
        });

        ops.put("swap", stack -> {
            requireSize(stack, 2, "Swapping");
            int top = stack.pop();
            int second = stack.pop();
            stack.push(top);
            stack.push(second);
            return stack;
        });

        ops.put("over", stack -> {
            requireSize(stack, 2, "Overing");
            int top = stack.pop();
            int second = stack.peek();
            stack.push(top);
            stack.push(second);
            return stack;
        });

        return ops;
    }
}