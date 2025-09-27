"""
Chess Game Logic Module
Implements the core chess game mechanics including board representation, move validation, and game state management.
"""

import copy
from typing import List, Tuple, Optional, Dict, Any

class ChessPiece:
    """Represents a chess piece with its type, color, and position."""
    
    def __init__(self, piece_type: str, color: str, position: Tuple[int, int]):
        self.piece_type = piece_type  # 'pawn', 'rook', 'knight', 'bishop', 'queen', 'king'
        self.color = color  # 'white' or 'black'
        self.position = position
        self.has_moved = False
    
    def __str__(self):
        return f"{self.color[0].upper()}{self.piece_type[0].upper()}"
    
    def __repr__(self):
        return f"ChessPiece({self.piece_type}, {self.color}, {self.position})"

class ChessBoard:
    """Represents the chess board and manages piece positions."""
    
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.setup_initial_position()
        self.move_history = []
        self.captured_pieces = {'white': [], 'black': []}
    
    def setup_initial_position(self):
        """Set up the initial chess position."""
        # Place pawns
        for col in range(8):
            self.board[1][col] = ChessPiece('pawn', 'black', (1, col))
            self.board[6][col] = ChessPiece('pawn', 'white', (6, col))
        
        # Place other pieces
        piece_order = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']
        
        for col, piece_type in enumerate(piece_order):
            self.board[0][col] = ChessPiece(piece_type, 'black', (0, col))
            self.board[7][col] = ChessPiece(piece_type, 'white', (7, col))
    
    def get_piece(self, row: int, col: int) -> Optional[ChessPiece]:
        """Get piece at given position."""
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def set_piece(self, row: int, col: int, piece: Optional[ChessPiece]):
        """Set piece at given position."""
        if 0 <= row < 8 and 0 <= col < 8:
            self.board[row][col] = piece
            if piece:
                piece.position = (row, col)
    
    def move_piece(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], promotion_piece: str = None) -> bool:
        """Move piece from one position to another."""
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        piece = self.get_piece(from_row, from_col)
        if not piece:
            return False
        
        # Check if there's a piece to capture
        captured_piece = self.get_piece(to_row, to_col)
        if captured_piece:
            self.captured_pieces[captured_piece.color].append(captured_piece)
        
        # Handle pawn promotion
        if piece.piece_type == 'pawn' and (to_row == 0 or to_row == 7):
            if promotion_piece:
                piece.piece_type = promotion_piece
            else:
                # Default to queen if no promotion specified
                piece.piece_type = 'queen'
        
        # Record the move
        move_record = {
            'from': from_pos,
            'to': to_pos,
            'piece': piece,
            'captured': captured_piece,
            'piece_type': piece.piece_type,
            'color': piece.color,
            'promotion': promotion_piece
        }
        self.move_history.append(move_record)
        
        # Move the piece
        self.set_piece(from_row, from_col, None)
        self.set_piece(to_row, to_col, piece)
        piece.has_moved = True
        
        return True
    
    def undo_move(self) -> bool:
        """Undo the last move."""
        if not self.move_history:
            return False
        
        last_move = self.move_history.pop()
        from_pos = last_move['from']
        to_pos = last_move['to']
        piece = last_move['piece']
        captured = last_move['captured']
        original_piece_type = last_move.get('original_piece_type', piece.piece_type)
        
        # Move piece back
        self.set_piece(to_pos[0], to_pos[1], None)
        self.set_piece(from_pos[0], from_pos[1], piece)
        piece.has_moved = not last_move.get('was_first_move', True)
        
        # Restore original piece type if it was promoted
        if 'promotion' in last_move and last_move['promotion']:
            piece.piece_type = original_piece_type
        
        # Restore captured piece
        if captured:
            self.set_piece(to_pos[0], to_pos[1], captured)
            self.captured_pieces[captured.color].remove(captured)
        
        return True
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is within board bounds."""
        return 0 <= row < 8 and 0 <= col < 8
    
    def get_all_pieces(self, color: str = None) -> List[ChessPiece]:
        """Get all pieces on the board, optionally filtered by color."""
        pieces = []
        for row in range(8):
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece and (color is None or piece.color == color):
                    pieces.append(piece)
        return pieces
    
    def find_king(self, color: str) -> Optional[ChessPiece]:
        """Find the king of the specified color."""
        for piece in self.get_all_pieces(color):
            if piece.piece_type == 'king':
                return piece
        return None
    
    def is_in_check(self, color: str) -> bool:
        """Check if the king of the specified color is in check."""
        king = self.find_king(color)
        if not king:
            return False
        
        # Check if any opponent piece can attack the king
        opponent_color = 'black' if color == 'white' else 'white'
        for piece in self.get_all_pieces(opponent_color):
            if self.can_attack(piece, king.position):
                return True
        return False
    
    def can_attack(self, piece: ChessPiece, target_pos: Tuple[int, int]) -> bool:
        """Check if a piece can attack a target position."""
        return self.is_valid_move(piece, target_pos, check_king_safety=False)
    
    def is_valid_move(self, piece: ChessPiece, target_pos: Tuple[int, int], check_king_safety: bool = True) -> bool:
        """Check if a move is valid for a piece."""
        if not piece or not self.is_valid_position(*target_pos):
            return False
        
        from_pos = piece.position
        to_row, to_col = target_pos
        
        # Check if target position has own piece
        target_piece = self.get_piece(to_row, to_col)
        if target_piece and target_piece.color == piece.color:
            return False
        
        # Check piece-specific move validity
        if not self._is_piece_move_valid(piece, from_pos, target_pos):
            return False
        
        # Check if move puts own king in check
        if check_king_safety:
            # Make temporary move
            original_piece = self.get_piece(to_row, to_col)
            self.set_piece(to_row, to_col, piece)
            self.set_piece(from_pos[0], from_pos[1], None)
            piece.position = target_pos
            
            in_check = self.is_in_check(piece.color)
            
            # Undo temporary move
            self.set_piece(from_pos[0], from_pos[1], piece)
            self.set_piece(to_row, to_col, original_piece)
            piece.position = from_pos
            
            if in_check:
                return False
        
        return True
    
    def _is_piece_move_valid(self, piece: ChessPiece, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        """Check if a piece-specific move is valid."""
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        row_diff = to_row - from_row
        col_diff = to_col - from_col
        
        if piece.piece_type == 'pawn':
            return self._is_pawn_move_valid(piece, from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'rook':
            return self._is_rook_move_valid(from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'knight':
            return self._is_knight_move_valid(row_diff, col_diff)
        elif piece.piece_type == 'bishop':
            return self._is_bishop_move_valid(from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'queen':
            return self._is_queen_move_valid(from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'king':
            return self._is_king_move_valid(row_diff, col_diff)
        
        return False
    
    def _is_pawn_move_valid(self, piece: ChessPiece, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """Check if pawn move is valid."""
        direction = 1 if piece.color == 'black' else -1
        start_row = 1 if piece.color == 'black' else 6
        
        # Forward move
        if col_diff == 0:
            if row_diff == direction:
                return self.get_piece(*to_pos) is None
            elif row_diff == 2 * direction and from_pos[0] == start_row:
                return (self.get_piece(*to_pos) is None and 
                       self.get_piece(from_pos[0] + direction, from_pos[1]) is None)
        # Diagonal capture
        elif abs(col_diff) == 1 and row_diff == direction:
            return self.get_piece(*to_pos) is not None
        
        return False
    
    def _is_rook_move_valid(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """Check if rook move is valid."""
        if row_diff != 0 and col_diff != 0:
            return False
        return self._is_path_clear(from_pos, to_pos)
    
    def _is_knight_move_valid(self, row_diff: int, col_diff: int) -> bool:
        """Check if knight move is valid."""
        return (abs(row_diff) == 2 and abs(col_diff) == 1) or (abs(row_diff) == 1 and abs(col_diff) == 2)
    
    def _is_bishop_move_valid(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """Check if bishop move is valid."""
        if abs(row_diff) != abs(col_diff):
            return False
        return self._is_path_clear(from_pos, to_pos)
    
    def _is_queen_move_valid(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """Check if queen move is valid."""
        if row_diff != 0 and col_diff != 0 and abs(row_diff) != abs(col_diff):
            return False
        return self._is_path_clear(from_pos, to_pos)
    
    def _is_king_move_valid(self, row_diff: int, col_diff: int) -> bool:
        """Check if king move is valid."""
        return abs(row_diff) <= 1 and abs(col_diff) <= 1
    
    def _is_path_clear(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        """Check if path between two positions is clear."""
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        row_step = 0 if to_row == from_row else (1 if to_row > from_row else -1)
        col_step = 0 if to_col == from_col else (1 if to_col > from_col else -1)
        
        current_row = from_row + row_step
        current_col = from_col + col_step
        
        while current_row != to_row or current_col != to_col:
            if self.get_piece(current_row, current_col) is not None:
                return False
            current_row += row_step
            current_col += col_step
        
        return True
    
    def get_valid_moves(self, piece: ChessPiece) -> List[Tuple[int, int]]:
        """Get all valid moves for a piece."""
        valid_moves = []
        for row in range(8):
            for col in range(8):
                if self.is_valid_move(piece, (row, col)):
                    valid_moves.append((row, col))
        return valid_moves
    
    def is_checkmate(self, color: str) -> bool:
        """Check if the specified color is in checkmate."""
        if not self.is_in_check(color):
            return False
        
        # Check if any piece can make a valid move
        for piece in self.get_all_pieces(color):
            if self.get_valid_moves(piece):
                return False
        
        return True
    
    def is_stalemate(self, color: str) -> bool:
        """Check if the specified color is in stalemate."""
        if self.is_in_check(color):
            return False
        
        # Check if any piece can make a valid move
        for piece in self.get_all_pieces(color):
            if self.get_valid_moves(piece):
                return False
        
        return True
    
    def can_promote_pawn(self, piece: ChessPiece, target_pos: Tuple[int, int]) -> bool:
        """Check if a pawn can be promoted at the target position."""
        if piece.piece_type != 'pawn':
            return False
        
        to_row, to_col = target_pos
        return (piece.color == 'white' and to_row == 0) or (piece.color == 'black' and to_row == 7)
    
    def get_fen(self) -> str:
        """Get FEN representation of the board."""
        fen_parts = []
        
        # Board position
        for row in range(8):
            empty_count = 0
            row_str = ""
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece is None:
                    empty_count += 1
                else:
                    if empty_count > 0:
                        row_str += str(empty_count)
                        empty_count = 0
                    piece_char = piece.piece_type[0].upper()
                    if piece.color == 'black':
                        piece_char = piece_char.lower()
                    row_str += piece_char
            if empty_count > 0:
                row_str += str(empty_count)
            fen_parts.append(row_str)
        
        return "/".join(fen_parts)
    
    def __str__(self):
        """String representation of the board."""
        result = "  a b c d e f g h\n"
        for row in range(8):
            result += f"{8-row} "
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece:
                    piece_char = piece.piece_type[0].upper()
                    if piece.color == 'black':
                        piece_char = piece_char.lower()
                    result += piece_char + " "
                else:
                    result += ". "
            result += f"{8-row}\n"
        result += "  a b c d e f g h"
        return result

class ChessGame:
    """Main chess game class that manages the game state and flow."""
    
    def __init__(self):
        self.board = ChessBoard()
        self.current_player = 'white'
        self.game_over = False
        self.winner = None
        self.game_mode = 'human_vs_ai'  # 'human_vs_human', 'human_vs_ai', 'ai_vs_ai'
        self.pending_promotion = None  # Store pending promotion info
    
    def make_move(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], promotion_piece: str = None) -> bool:
        """Make a move and return success status."""
        if self.game_over:
            return False
        
        piece = self.board.get_piece(*from_pos)
        if not piece or piece.color != self.current_player:
            return False
        
        if not self.board.is_valid_move(piece, to_pos):
            return False
        
        # Check for pawn promotion
        if self.board.can_promote_pawn(piece, to_pos):
            if not promotion_piece:
                # Set pending promotion
                self.pending_promotion = {
                    'from_pos': from_pos,
                    'to_pos': to_pos,
                    'piece': piece
                }
                return True
            else:
                # Make the move with promotion
                success = self.board.move_piece(from_pos, to_pos, promotion_piece)
                if success:
                    self._check_game_over()
                    if not self.game_over:
                        self.current_player = 'black' if self.current_player == 'white' else 'white'
                return success
        else:
            # Regular move
            success = self.board.move_piece(from_pos, to_pos)
            if success:
                self._check_game_over()
                if not self.game_over:
                    self.current_player = 'black' if self.current_player == 'white' else 'white'
            return success
    
    def promote_pawn(self, promotion_piece: str) -> bool:
        """Promote a pawn after move."""
        if not self.pending_promotion:
            return False
        
        from_pos = self.pending_promotion['from_pos']
        to_pos = self.pending_promotion['to_pos']
        piece = self.pending_promotion['piece']
        
        # Make the move with promotion
        success = self.board.move_piece(from_pos, to_pos, promotion_piece)
        if success:
            self.pending_promotion = None
            self._check_game_over()
            if not self.game_over:
                self.current_player = 'black' if self.current_player == 'white' else 'white'
        
        return success
    
    def _check_game_over(self):
        """Check if the game is over."""
        if self.board.is_checkmate(self.current_player):
            self.game_over = True
            self.winner = 'black' if self.current_player == 'white' else 'white'
        elif self.board.is_stalemate(self.current_player):
            self.game_over = True
            self.winner = None  # Draw
    
    def undo_move(self) -> bool:
        """Undo the last move."""
        if not self.board.move_history:
            return False
        
        # Undo the move
        success = self.board.undo_move()
        if success:
            # Switch players back
            self.current_player = 'black' if self.current_player == 'white' else 'white'
            self.game_over = False
            self.winner = None
            self.pending_promotion = None
        
        return success
    
    def get_game_status(self) -> str:
        """Get current game status message."""
        if self.game_over:
            if self.winner:
                return f"Checkmate! {self.winner.capitalize()} wins!"
            else:
                return "Stalemate! It's a draw!"
        elif self.board.is_in_check(self.current_player):
            return f"{self.current_player.capitalize()} is in check!"
        elif self.pending_promotion:
            return f"Promote pawn to: Queen, Rook, Bishop, or Knight"
        else:
            return f"{self.current_player.capitalize()}'s turn"
    
    def get_all_valid_moves(self, color: str) -> List[Dict[str, Any]]:
        """Get all valid moves for a color."""
        valid_moves = []
        for piece in self.board.get_all_pieces(color):
            moves = self.board.get_valid_moves(piece)
            for move in moves:
                valid_moves.append({
                    'piece': piece,
                    'from': piece.position,
                    'to': move
                })
        return valid_moves

if __name__ == "__main__":
    # Test the chess game
    game = ChessGame()
    print("Initial board:")
    print(game.board)
    print(f"\nGame status: {game.get_game_status()}")
