"""
Chess AI Module
Implements the minimax algorithm with alpha-beta pruning for chess AI.
Based on the original JavaScript implementation but adapted for Python.
"""

import random
import time
from typing import List, Tuple, Optional, Dict, Any
from chess_game import ChessGame, ChessBoard, ChessPiece

class ChessAI:
    """Chess AI using minimax algorithm with alpha-beta pruning."""
    
    def __init__(self, depth: int = 3):
        self.depth = depth
        self.position_count = 0
        self.evaluation_time = 0
        
        # Piece values (from the original implementation)
        self.piece_values = {
            'pawn': 100,
            'knight': 280,
            'bishop': 320,
            'rook': 479,
            'queen': 929,
            'king': 60000
        }
        
        # Piece Square Tables (PST) for evaluation
        # Adapted from Sunfish.py
        self.pst_white = {
            'pawn': [
                [100, 100, 100, 100, 105, 100, 100, 100],
                [78, 83, 86, 73, 102, 82, 85, 90],
                [7, 29, 21, 44, 40, 31, 44, 7],
                [-17, 16, -2, 15, 14, 0, 15, -13],
                [-26, 3, 10, 9, 6, 1, 0, -23],
                [-22, 9, 5, -11, -10, -2, 3, -19],
                [-31, 8, -7, -37, -36, -14, 3, -31],
                [0, 0, 0, 0, 0, 0, 0, 0],
            ],
            'knight': [
                [-66, -53, -75, -75, -10, -55, -58, -70],
                [-3, -6, 100, -36, 4, 62, -4, -14],
                [10, 67, 1, 74, 73, 27, 62, -2],
                [24, 24, 45, 37, 33, 41, 25, 17],
                [-1, 5, 31, 21, 22, 35, 2, 0],
                [-18, 10, 13, 22, 18, 15, 11, -14],
                [-23, -15, 2, 0, 2, 0, -23, -20],
                [-74, -23, -26, -24, -19, -35, -22, -69],
            ],
            'bishop': [
                [-59, -78, -82, -76, -23, -107, -37, -50],
                [-11, 20, 35, -42, -39, 31, 2, -22],
                [-9, 39, -32, 41, 52, -10, 28, -14],
                [25, 17, 20, 34, 26, 25, 15, 10],
                [13, 10, 17, 23, 17, 16, 0, 7],
                [14, 25, 24, 15, 8, 25, 20, 15],
                [19, 20, 11, 6, 7, 6, 20, 16],
                [-7, 2, -15, -12, -14, -15, -10, -10],
            ],
            'rook': [
                [35, 29, 33, 4, 37, 33, 56, 50],
                [55, 29, 56, 67, 55, 62, 34, 60],
                [19, 35, 28, 33, 45, 27, 25, 15],
                [0, 5, 16, 13, 18, -4, -9, -6],
                [-28, -35, -16, -21, -13, -29, -46, -30],
                [-42, -28, -42, -25, -25, -35, -26, -46],
                [-53, -38, -31, -26, -29, -43, -44, -53],
                [-30, -24, -18, 5, -2, -18, -31, -32],
            ],
            'queen': [
                [6, 1, -8, -104, 69, 24, 88, 26],
                [14, 32, 60, -10, 20, 76, 57, 24],
                [-2, 43, 32, 60, 72, 63, 43, 2],
                [1, -16, 22, 17, 25, 20, -13, -6],
                [-14, -15, -2, -5, -1, -10, -20, -22],
                [-30, -6, -13, -11, -16, -11, -16, -27],
                [-36, -18, 0, -19, -15, -15, -21, -38],
                [-39, -30, -31, -13, -31, -36, -34, -42],
            ],
            'king': [
                [4, 54, 47, -99, -99, 60, 83, -62],
                [-32, 10, 55, 56, 56, 55, 10, 3],
                [-62, 12, -57, 44, -67, 28, 37, -31],
                [-55, 50, 11, -4, -19, 13, 0, -49],
                [-55, -43, -52, -28, -51, -47, -8, -50],
                [-47, -42, -43, -79, -64, -32, -29, -32],
                [-4, 3, -14, -50, -57, -18, 13, 4],
                [17, 30, -3, -14, 6, -1, 40, 18],
            ]
        }
        
        # For black pieces, we need to flip the PST vertically
        self.pst_black = {}
        for piece_type, table in self.pst_white.items():
            self.pst_black[piece_type] = [row[::-1] for row in reversed(table)]
    
    def evaluate_board(self, board: ChessBoard, color: str) -> float:
        """Evaluate the current board position from the perspective of the given color."""
        score = 0
        
        for row in range(8):
            for col in range(8):
                piece = board.get_piece(row, col)
                if piece:
                    piece_value = self.piece_values[piece.piece_type]
                    pst_value = 0
                    
                    if piece.color == 'white':
                        pst_value = self.pst_white[piece.piece_type][row][col]
                    else:
                        pst_value = self.pst_black[piece.piece_type][row][col]
                    
                    total_value = piece_value + pst_value
                    
                    if piece.color == color:
                        score += total_value
                    else:
                        score -= total_value
        
        return score
    
    def minimax(self, board: ChessBoard, depth: int, alpha: float, beta: float, 
                is_maximizing: bool, color: str) -> Tuple[Optional[Dict], float]:
        """
        Minimax algorithm with alpha-beta pruning.
        
        Args:
            board: Current chess board state
            depth: Remaining search depth
            alpha: Alpha value for pruning
            beta: Beta value for pruning
            is_maximizing: True if maximizing player's turn
            color: Color of the player we're evaluating for
            
        Returns:
            Tuple of (best_move, best_score)
        """
        self.position_count += 1
        
        # Base case: depth reached or terminal node
        if depth == 0:
            return None, self.evaluate_board(board, color)
        
        # Get all possible moves for current player
        current_color = color if is_maximizing else ('black' if color == 'white' else 'white')
        valid_moves = self._get_all_valid_moves(board, current_color)
        
        if not valid_moves:
            # No valid moves - check for checkmate or stalemate
            if board.is_in_check(current_color):
                # Checkmate
                return None, float('-inf') if is_maximizing else float('inf')
            else:
                # Stalemate
                return None, 0
        
        # Shuffle moves for variety
        random.shuffle(valid_moves)
        
        best_move = None
        best_score = float('-inf') if is_maximizing else float('inf')
        
        for move in valid_moves:
            # Make the move
            piece = move['piece']
            from_pos = move['from']
            to_pos = move['to']
            
            # Store original state
            original_piece = board.get_piece(*to_pos)
            
            # Make move
            board.set_piece(from_pos[0], from_pos[1], None)
            board.set_piece(to_pos[0], to_pos[1], piece)
            piece.position = to_pos
            
            # Recursive call
            _, score = self.minimax(board, depth - 1, alpha, beta, not is_maximizing, color)
            
            # Undo move
            board.set_piece(from_pos[0], from_pos[1], piece)
            board.set_piece(to_pos[0], to_pos[1], original_piece)
            piece.position = from_pos
            
            # Update best move
            if is_maximizing:
                if score > best_score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, score)
            else:
                if score < best_score:
                    best_score = score
                    best_move = move
                beta = min(beta, score)
            
            # Alpha-beta pruning
            if alpha >= beta:
                break
        
        return best_move, best_score
    
    def _get_all_valid_moves(self, board: ChessBoard, color: str) -> List[Dict[str, Any]]:
        """Get all valid moves for a given color."""
        valid_moves = []
        for piece in board.get_all_pieces(color):
            moves = board.get_valid_moves(piece)
            for move in moves:
                valid_moves.append({
                    'piece': piece,
                    'from': piece.position,
                    'to': move
                })
        return valid_moves
    
    def get_best_move(self, game: ChessGame, color: str) -> Tuple[Optional[Dict], float, Dict[str, Any]]:
        """
        Get the best move for the given color.
        
        Returns:
            Tuple of (best_move, score, stats)
        """
        self.position_count = 0
        start_time = time.time()
        
        best_move, score = self.minimax(
            game.board, 
            self.depth, 
            float('-inf'), 
            float('inf'), 
            True, 
            color
        )
        
        self.evaluation_time = time.time() - start_time
        
        stats = {
            'positions_evaluated': self.position_count,
            'evaluation_time': self.evaluation_time,
            'positions_per_second': self.position_count / self.evaluation_time if self.evaluation_time > 0 else 0
        }
        
        return best_move, score, stats
    
    def set_depth(self, depth: int):
        """Set the search depth for the AI."""
        self.depth = depth

class ChessAIGame(ChessGame):
    """Extended chess game with AI integration."""
    
    def __init__(self, ai_depth: int = 3):
        super().__init__()
        self.ai = ChessAI(ai_depth)
        self.ai_color = 'black'  # AI plays as black by default
        self.stats = {}
    
    def make_ai_move(self) -> Tuple[bool, Dict[str, Any]]:
        """Make an AI move and return success status and stats."""
        if self.game_over or self.current_player != self.ai_color:
            return False, {}
        
        # Check if AI is in checkmate or stalemate
        if self.board.is_checkmate(self.ai_color):
            self.game_over = True
            self.winner = 'white'  # Human wins
            return False, {}
        elif self.board.is_stalemate(self.ai_color):
            self.game_over = True
            self.winner = None  # Draw
            return False, {}
        
        best_move, score, stats = self.ai.get_best_move(self, self.ai_color)
        self.stats = stats
        
        if best_move is None:
            # No valid moves found - this shouldn't happen if checkmate/stalemate check above works
            print("AI has no valid moves - this indicates a bug in move validation")
            return False, stats
        
        # Make the move
        success = self.make_move(best_move['from'], best_move['to'])
        return success, stats
    
    def set_ai_color(self, color: str):
        """Set which color the AI plays."""
        self.ai_color = color
    
    def set_ai_depth(self, depth: int):
        """Set the AI search depth."""
        self.ai.depth = depth
    
    def get_ai_stats(self) -> Dict[str, Any]:
        """Get AI evaluation statistics."""
        return self.stats

if __name__ == "__main__":
    # Test the AI
    game = ChessAIGame(ai_depth=2)
    print("Initial board:")
    print(game.board)
    
    # Make a few moves
    print("\nMaking AI move...")
    success, stats = game.make_ai_move()
    if success:
        print(f"AI move made. Stats: {stats}")
        print(game.board)
    else:
        print("No valid AI move found.")
