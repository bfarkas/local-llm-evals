from collections import deque


class ConnectGame:
    def __init__(self, board):
        self.board = [row.replace(' ', '') for row in board.splitlines() if row.strip()]

    def get_winner(self):
        for player in ('O', 'X'):
            if self._check_win(player):
                return player
        return ''

    def _check_win(self, player):
        rows = len(self.board)
        cols = len(self.board[0])
        visited = set()
        queue = deque()
        
        if player == 'O':
            for c in range(cols):
                if self.board[0][c] == player:
                    queue.append((0, c))
                    visited.add((0, c))
        else:
            for r in range(rows):
                if self.board[r][0] == player:
                    queue.append((r, 0))
                    visited.add((r, 0))
                    
        directions = [(-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0)]
        
        while queue:
            r, c = queue.popleft()
            if player == 'O' and r == rows - 1:
                return True
            if player == 'X' and c == cols - 1:
                return True
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in visited:
                    if self.board[nr][nc] == player:
                        visited.add((nr, nc))
                        queue.append((nr, nc))
        return False
