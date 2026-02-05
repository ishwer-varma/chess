import pygame
import chess
import math

# Configuration globales
WIDTH, HEIGHT = 600, 820 
BOARD_SIZE = 600
SQ_SIZE = BOARD_SIZE // 8
WHITE_COLOR = (240, 217, 181)
BLACK_COLOR = (181, 136, 99)
SEL_COLOR = (186, 202, 68) 
UI_COLOR = (49, 46, 43)

# Dictionnaure des symboles
UNICODE_PIECES = {
    'P': '♙', 'R': '♖', 'N': '♘', 'B': '♗', 'Q': '♕', 'K': '♔',
    'p': '♟', 'r': '♜', 'n': '♞', 'b': '♝', 'q': '♛', 'k': '♚'
}

PIECE_VALUES = {
    chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
    chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 20000
}

# Tables de position (PST) pour une IA plus intelligente
PST = {
    chess.PAWN: [
        0,  0,  0,  0,  0,  0,  0,  0,
        50, 50, 50, 50, 50, 50, 50, 50,
        10, 10, 20, 30, 30, 20, 10, 10,
        5,  5, 10, 25, 25, 10,  5,  5,
        0,  0,  0, 20, 20,  0,  0,  0,
        5, -5,-10,  0,  0,-10, -5,  5,
        5, 10, 10,-20,-20, 10, 10,  5,
        0,  0,  0,  0,  0,  0,  0,  0
    ],
    chess.KNIGHT: [
        -50,-40,-30,-30,-30,-30,-40,-50,
        -40,-20,  0,  0,  0,  0,-20,-40,
        -30,  0, 10, 15, 15, 10,  0,-30,
        -30,  5, 15, 20, 20, 15,  5,-30,
        -30,  0, 15, 20, 20, 15,  0,-30,
        -30,  5, 10, 15, 15, 10,  5,-30,
        -40,-20,  0,  5,  5,  0,-20,-40,
        -50,-40,-30,-30,-30,-30,-40,-50
    ]
}

class ChessGame:
    def __init__(self):
        pygame.init()
        self.board = chess.Board()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Échecs IA - Expert")
        self.font_piece = pygame.font.SysFont("Segoe UI Symbol", 50)
        self.font_ui = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 16)
        self.selected_sq = None

    #score de la position
    def evaluate_board(self):
        if self.board.is_checkmate():
            return -99999 if self.board.turn else 99999
        if self.board.is_game_over():
            return 0
        
        score = 0
        for sq in chess.SQUARES:
            piece = self.board.piece_at(sq)
            if piece:
                val = PIECE_VALUES.get(piece.piece_type, 0)
                pos_bonus = 0
                if piece.piece_type in PST:
                    idx = sq if piece.color == chess.WHITE else chess.square_mirror(sq)
                    pos_bonus = PST[piece.piece_type][idx]
                
                if piece.color == chess.WHITE:
                    score += (val + pos_bonus)
                else:
                    score -= (val + pos_bonus)
        return score

    def minimax(self, depth, alpha, beta, maximizing):
        if depth == 0 or self.board.is_game_over():
            return self.evaluate_board()

        if maximizing:
            max_eval = -math.inf
            for move in self.board.legal_moves:
                self.board.push(move)
                eval = self.minimax(depth - 1, alpha, beta, False)
                self.board.pop()
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha: break
            return max_eval
        else:
            min_eval = math.inf
            for move in self.board.legal_moves:
                self.board.push(move)
                eval = self.minimax(depth - 1, alpha, beta, True)
                self.board.pop()
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha: break
            return min_eval

    def get_best_move(self):
        best_move = None
        best_value = math.inf 
        for move in self.board.legal_moves:
            self.board.push(move)
            board_value = self.minimax(3, -100000, 100000, True) 
            self.board.pop()
            if board_value < best_value:
                best_value = board_value
                best_move = move
        return best_move

    def get_captured_counts(self):
        start_w = {'P': 8, 'N': 2, 'B': 2, 'R': 2, 'Q': 1}
        start_b = {'p': 8, 'n': 2, 'b': 2, 'r': 2, 'q': 1}
        for sq in chess.SQUARES:
            p = self.board.piece_at(sq)
            if p:
                sym = p.symbol()
                if sym.isupper() and sym in start_w: start_w[sym] -= 1
                elif sym.islower() and sym in start_b: start_b[sym] -= 1
        return start_w, start_b

    def draw(self):
        self.screen.fill(UI_COLOR)
        # 1. Plateau
        for r in range(8):
            for c in range(8):
                color = WHITE_COLOR if (r + c) % 2 == 0 else BLACK_COLOR
                pygame.draw.rect(self.screen, color, (c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))
        
        # 2. Surbrillance
        if self.selected_sq is not None:
            c, r = self.selected_sq % 8, 7 - (self.selected_sq // 8)
            pygame.draw.rect(self.screen, SEL_COLOR, (c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

        # 3. Pièces
        for i in range(64):
            p = self.board.piece_at(i)
            if p:
                color = (255, 255, 255) if p.color == chess.WHITE else (0, 0, 0)
                txt = self.font_piece.render(UNICODE_PIECES[p.symbol()], True, color)
                self.screen.blit(txt, ((i % 8) * SQ_SIZE + 10, (7 - (i // 8)) * SQ_SIZE + 5))

        # 4. Captures
        w_lost, b_lost = self.get_captured_counts()
        names = {'P': 'Pions', 'N': 'Cavs', 'B': 'Fous', 'R': 'Tours', 'Q': 'Dame'}
        self.screen.blit(self.font_ui.render("CAPTURES IA :", True, (255,255,255)), (20, 620))
        self.screen.blit(self.font_ui.render("VOS CAPTURES :", True, (255,255,255)), (320, 620))
        
        y_w, y_b = 645, 645
        for s, c in w_lost.items():
            if c > 0: 
                self.screen.blit(self.font_small.render(f"{names[s]} x{c}", True, (200,200,200)), (30, y_w))
                y_w += 20
        for s, c in b_lost.items():
            if c > 0: 
                self.screen.blit(self.font_small.render(f"{names[s.upper()]} x{c}", True, (200,200,200)), (330, y_b))
                y_b += 20

        # 5. Bouton Rejouer
        self.btn = pygame.Rect(20, 760, 560, 40)
        pygame.draw.rect(self.screen, (70, 70, 70), self.btn, border_radius=8)
        self.screen.blit(self.font_ui.render("RECOMMENCER LA PARTIE", True, (255, 255, 255)), (185, 770))

    def run(self):
        while True:
            # Tour de l'IA (Noirs)
            if not self.board.turn and not self.board.is_game_over():
                m = self.get_best_move()
                if m: self.board.push(m)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    if self.btn.collidepoint(pos):
                        self.board.reset()
                        self.selected_sq = None
                    elif self.board.turn and pos[1] < BOARD_SIZE:
                        col, row = pos[0] // SQ_SIZE, 7 - (pos[1] // SQ_SIZE)
                        sq = chess.square(col, row)
                        if self.selected_sq is None:
                            piece = self.board.piece_at(sq)
                            if piece and piece.color == chess.WHITE:
                                self.selected_sq = sq
                        else:
                            move = chess.Move(self.selected_sq, sq)
                            # Promotion automatique en Dame pour simplifier
                            if chess.Move(self.selected_sq, sq, promotion=chess.QUEEN) in self.board.legal_moves:
                                move = chess.Move(self.selected_sq, sq, promotion=chess.QUEEN)
                            
                            if move in self.board.legal_moves:
                                self.board.push(move)
                            self.selected_sq = None
            
            self.draw()
            pygame.display.flip()

if __name__ == "__main__":
    ChessGame().run()