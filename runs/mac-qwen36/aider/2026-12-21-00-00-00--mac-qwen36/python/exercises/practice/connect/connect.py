
import collections

class ConnectGame:
    def __init__(self, board):
        self.grid = [row.strip().split() for row in board.strip().splitlines()]
        self.directions = [(-1, -1), (-1, 0), (0, -1), (0, 1), (1, -1), (1, 0)]

    def get_winner(self):
        if self._check_winner('O'):
            return 'O'
        if self._check_winner('X'):
            return 'X'
        return ''

    def _check_winner(self, player):
        rows = len(self.grid)
        if rows == 0:
            return False
        cols = len(self.grid[0])

        if player == 'O':
            start_nodes = [(0, c) for c in range(cols) if self.grid[0][c] == 'O']
            target_check = lambda r, c: r == rows - 1
        else:
            start_nodes = [(r, 0) for r in range(rows) if self.grid[r][0] == 'X']
            target_check = lambda r, c: c == cols - 1

        visited = set(start_nodes)
        queue = collections.deque(start_nodes)

        while queue:
            r, c = queue.popleft()
            if target_check(r, c):
                return True
            for dr, dc in self.directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in visited and self.grid[nr][nc] == player:
                    visited.add((nr, nc))
                    queue.append((nr, nc))
        return False
