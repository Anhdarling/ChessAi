import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}

LEVELS = {
    1: {"name": "Người mới (Elo ~800)",    "depth": 1},
    2: {"name": "Trung bình (Elo ~1200)",  "depth": 2},
    3: {"name": "Người khá (Elo ~1800)",   "depth": 3},
    4: {"name": "Tuyển thủ (Elo ~2400)",   "depth": 5},
}

def evaluate(board):
    if board.is_checkmate():
        return -99999 if board.turn == chess.WHITE else 99999
    if board.is_stalemate():
        return 0
    score = 0
    for piece_type, value in PIECE_VALUES.items():
        score += len(board.pieces(piece_type, chess.WHITE)) * value
        score -= len(board.pieces(piece_type, chess.BLACK)) * value
    return score

def minimax(board, depth, alpha, beta, maximizing):
    if depth == 0 or board.is_game_over():
        return evaluate(board)
    moves = list(board.legal_moves)
    if maximizing:
        max_eval = float('-inf')
        for move in moves:
            board.push(move)
            val = minimax(board, depth - 1, alpha, beta, False)
            board.pop()
            max_eval = max(max_eval, val)
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = float('inf')
        for move in moves:
            board.push(move)
            val = minimax(board, depth - 1, alpha, beta, True)
            board.pop()
            min_eval = min(min_eval, val)
            beta = min(beta, val)
            if beta <= alpha:
                break
        return min_eval

class ChessAI:
    def __init__(self, level=2):
        self.set_level(level)

    def set_level(self, level: int):
        self.level = level
        self.depth = LEVELS[level]["depth"]
        self.level_name = LEVELS[level]["name"]

    def get_best_move(self, board: chess.Board):
        best_move = None
        best_val = float('inf')
        for move in board.legal_moves:
            board.push(move)
            val = minimax(board, self.depth - 1, float('-inf'), float('inf'), True)
            board.pop()
            if val < best_val:
                best_val = val
                best_move = move
        return best_move