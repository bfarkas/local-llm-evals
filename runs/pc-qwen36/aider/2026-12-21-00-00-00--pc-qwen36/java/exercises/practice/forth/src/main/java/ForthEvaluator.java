import java.util.ArrayList;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedList;
import java.util.List;
import java.util.Map;

class ForthEvaluator {
    List<Integer> evaluateProgram(List<String> input) {
        Deque<Integer> stack = new ArrayDeque<>();
        Map<String, List<String>> definitions = new HashMap<>();
        Deque<String> tokens = new LinkedList<>(input);
        
        while (!tokens.isEmpty()) {
            String token = tokens.pollFirst().toLowerCase();
            
            if (token.equals(":")) {
                String name = tokens.pollFirst().toLowerCase();
                List<String> body = new ArrayList<>();
                while (!tokens.isEmpty() && !tokens.peekFirst().toLowerCase().equals(";")) {
                    body.add(tokens.pollFirst().toLowerCase());
                }
                tokens.pollFirst(); // skip ';'
                definitions.put(name, body);
            } else if (definitions.containsKey(token)) {
                List<String> body = definitions.get(token);
                for (int i = body.size() - 1; i >= 0; i--) {
                    tokens.addFirst(body.get(i));
                }
            } else {
                processToken(token, stack, definitions);
            }
        }
        return new ArrayList<>(stack);
    }
    
    private void processToken(String token, Deque<Integer> stack, Map<String, List<String>> definitions) {
        if (token.matches("-?\\d+")) {
            stack.push(Integer.parseInt(token));
        } else if (token.equals("+")) {
            stack.push(stack.pop() + stack.pop());
        } else if (token.equals("-")) {
            int b = stack.pop();
            int a = stack.pop();
            stack.push(a - b);
        } else if (token.equals("*")) {
            stack.push(stack.pop() * stack.pop());
        } else if (token.equals("/")) {
            int b = stack.pop();
            int a = stack.pop();
            stack.push(a / b);
        } else if (token.equals("dup")) {
            stack.push(stack.peek());
        } else if (token.equals("drop")) {
            stack.pop();
        } else if (token.equals("swap")) {
            int b = stack.pop();
            int a = stack.pop();
            stack.push(b);
            stack.push(a);
        } else if (token.equals("over")) {
            int b = stack.pop();
            int a = stack.pop();
            stack.push(a);
            stack.push(b);
            stack.push(a);
        } else {
            throw new IllegalArgumentException("Unknown word: " + token);
        }
    }
}
