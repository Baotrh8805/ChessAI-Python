"""
Chess AI Module - Module AI Cờ Vua
Implements the minimax algorithm with alpha-beta pruning for chess AI.
Triển khai thuật toán minimax với cắt tỉa alpha-beta cho AI cờ vua.
Based on the original JavaScript implementation but adapted for Python.
"""

import random
import time
from typing import List, Tuple, Optional, Dict, Any
from chess_game import ChessGame, ChessBoard, ChessPiece

class ChessAI:
    """Chess AI using minimax algorithm with alpha-beta pruning.
    AI Cờ Vua sử dụng thuật toán minimax với cắt tỉa alpha-beta."""
    
    def __init__(self, depth: int = 3):
        """Khởi tạo AI với độ sâu tìm kiếm mặc định là 3."""
        self.depth = depth  # Độ sâu tìm kiếm (số nước đi nhìn trước)
        self.position_count = 0  # Đếm số vị trí đã đánh giá
        self.evaluation_time = 0  # Thời gian đánh giá
        
        # Piece values (from the original implementation)
        # Giá trị của các quân cờ (điểm số để đánh giá)
        self.piece_values = {
            'pawn': 100,      # Tốt = 100 điểm
            'knight': 280,    # Mã = 280 điểm
            'bishop': 320,    # Tượng = 320 điểm
            'rook': 479,      # Xe = 479 điểm
            'queen': 929,     # Hậu = 929 điểm
            'king': 60000     # Vua = 60000 điểm (giá trị rất cao vì không thể mất)
        }
        
        # Piece Square Tables (PST) for evaluation
        # Bảng đánh giá vị trí quân cờ - điểm thưởng/phạt theo vị trí trên bàn cờ
        # Adapted from Sunfish.py
        self.pst_white = {  # Bảng điểm cho quân trắng
            'pawn': [  # Bảng điểm vị trí cho quân Tốt
                [100, 100, 100, 100, 105, 100, 100, 100],  # Hàng 8 (xa nhất)
                [78, 83, 86, 73, 102, 82, 85, 90],          # Hàng 7
                [7, 29, 21, 44, 40, 31, 44, 7],             # Hàng 6
                [-17, 16, -2, 15, 14, 0, 15, -13],          # Hàng 5
                [-26, 3, 10, 9, 6, 1, 0, -23],              # Hàng 4
                [-22, 9, 5, -11, -10, -2, 3, -19],          # Hàng 3
                [-31, 8, -7, -37, -36, -14, 3, -31],        # Hàng 2
                [0, 0, 0, 0, 0, 0, 0, 0],                   # Hàng 1 (vị trí ban đầu)
            ],
            'knight': [  # Bảng điểm vị trí cho quân Mã
                [-66, -53, -75, -75, -10, -55, -58, -70],   # Ở rìa bàn cờ = điểm thấp
                [-3, -6, 100, -36, 4, 62, -4, -14],
                [10, 67, 1, 74, 73, 27, 62, -2],
                [24, 24, 45, 37, 33, 41, 25, 17],           # Ở trung tâm = điểm cao
                [-1, 5, 31, 21, 22, 35, 2, 0],
                [-18, 10, 13, 22, 18, 15, 11, -14],
                [-23, -15, 2, 0, 2, 0, -23, -20],
                [-74, -23, -26, -24, -19, -35, -22, -69],   # Ở rìa bàn cờ = điểm thấp
            ],
            'bishop': [  # Bảng điểm vị trí cho quân Tượng
                [-59, -78, -82, -76, -23, -107, -37, -50],
                [-11, 20, 35, -42, -39, 31, 2, -22],
                [-9, 39, -32, 41, 52, -10, 28, -14],
                [25, 17, 20, 34, 26, 25, 15, 10],           # Vị trí trung tâm tốt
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
        # Đối với quân đen, cần lật ngược bảng điểm theo chiều dọc
        self.pst_black = {}
        for piece_type, table in self.pst_white.items():
            # Lật bảng điểm cho quân đen (do quân đen đi từ hàng 8 xuống hàng 1)
            self.pst_black[piece_type] = [row[::-1] for row in reversed(table)]
    
    def evaluate_board(self, board: ChessBoard, color: str) -> float:
        """Evaluate the current board position from the perspective of the given color.
        Đánh giá vị trí hiện tại của bàn cờ từ góc nhìn của màu được chỉ định."""
        score = 0  # Điểm tổng cộng
        
        # Duyệt qua tất cả các ô trên bàn cờ 8x8
        for row in range(8):
            for col in range(8):
                piece = board.get_piece(row, col)
                if piece:
                    # Lấy giá trị cơ bản của quân cờ
                    piece_value = self.piece_values[piece.piece_type]
                    pst_value = 0
                    
                    # Lấy điểm thưởng/phạt theo vị trí
                    if piece.color == 'white':
                        pst_value = self.pst_white[piece.piece_type][row][col]
                    else:
                        pst_value = self.pst_black[piece.piece_type][row][col]
                    
                    total_value = piece_value + pst_value  # Tổng điểm
                    
                    # Nếu là quân của ta thì cộng điểm, quân địch thì trừ điểm
                    if piece.color == color:
                        score += total_value
                    else:
                        score -= total_value
        
        return score
    
    def minimax(self, board: ChessBoard, depth: int, alpha: float, beta: float, 
                is_maximizing: bool, color: str) -> Tuple[Optional[Dict], float]:
        """
        Minimax algorithm with alpha-beta pruning.
        Thuật toán Minimax với cắt tỉa Alpha-Beta.
        
        Args:
            board: Current chess board state - Trạng thái hiện tại của bàn cờ
            depth: Remaining search depth - Độ sâu tìm kiếm còn lại
            alpha: Alpha value for pruning - Giá trị alpha để cắt tỉa
            beta: Beta value for pruning - Giá trị beta để cắt tỉa
            is_maximizing: True if maximizing player's turn - True nếu đang tối đa hóa
            color: Color of the player we're evaluating for - Màu của người chơi đang đánh giá
            
        Returns:
            Tuple of (best_move, best_score) - Nước đi tốt nhất và điểm số
        """
        self.position_count += 1  # Đếm số vị trí đã xem xét
        
        # Base case: depth reached or terminal node
        # Trường hợp cơ sở: đã đạt độ sâu tối đa hoặc trạng thái kết thúc
        if depth == 0:
            return None, self.evaluate_board(board, color)
        
        # Get all possible moves for current player
        # Lấy tất cả nước đi hợp lệ cho người chơi hiện tại
        current_color = color if is_maximizing else ('black' if color == 'white' else 'white')
        valid_moves = self._get_all_valid_moves(board, current_color)
        
        if not valid_moves:
            # No valid moves - check for checkmate or stalemate
            # Không có nước đi hợp lệ - kiểm tra chiếu hết hoặc hòa
            if board.is_in_check(current_color):
                # Checkmate - Chiếu hết
                return None, float('-inf') if is_maximizing else float('inf')
            else:
                # Stalemate - Hòa cờ
                return None, 0
        
        # Shuffle moves for variety
        # Trộn các nước đi để tạo sự đa dạng
        random.shuffle(valid_moves)
        
        best_move = None  # Nước đi tốt nhất
        best_score = float('-inf') if is_maximizing else float('inf')  # Điểm tốt nhất
        
        for move in valid_moves:
            # Make the move
            # Thực hiện nước đi
            piece = move['piece']
            from_pos = move['from']
            to_pos = move['to']
            
            # Store original state
            # Lưu trạng thái ban đầu để có thể hoàn tác
            original_piece = board.get_piece(*to_pos)
            
            # Make move - Thực hiện nước đi
            board.set_piece(from_pos[0], from_pos[1], None)
            board.set_piece(to_pos[0], to_pos[1], piece)
            piece.position = to_pos
            
            # Recursive call
            # Gọi đệ quy để tìm điểm số cho nước đi này
            _, score = self.minimax(board, depth - 1, alpha, beta, not is_maximizing, color)
            
            # Undo move
            # Hoàn tác nước đi để về trạng thái ban đầu
            board.set_piece(from_pos[0], from_pos[1], piece)
            board.set_piece(to_pos[0], to_pos[1], original_piece)
            piece.position = from_pos
            
            # Update best move
            # Cập nhật nước đi tốt nhất
            if is_maximizing:
                # Nếu đang tối đa hóa, tìm điểm cao nhất
                if score > best_score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, score)
            else:
                # Nếu đang tối thiểu hóa, tìm điểm thấp nhất
                if score < best_score:
                    best_score = score
                    best_move = move
                beta = min(beta, score)
            
            # Alpha-beta pruning
            # Cắt tỉa Alpha-Beta để bỏ qua những nhánh không cần thiết
            if alpha >= beta:
                break  # Cắt tỉa: không cần xem xét các nước đi tiếp theo
        
        return best_move, best_score
    
    def _get_all_valid_moves(self, board: ChessBoard, color: str) -> List[Dict[str, Any]]:
        """Get all valid moves for a given color.
        Lấy tất cả nước đi hợp lệ cho một màu cờ."""
        valid_moves = []
        # Duyệt qua tất cả quân cờ của màu đó
        for piece in board.get_all_pieces(color):
            moves = board.get_valid_moves(piece)  # Lấy nước đi hợp lệ của quân này
            for move in moves:
                valid_moves.append({
                    'piece': piece,           # Quân cờ
                    'from': piece.position,   # Vị trí xuất phát
                    'to': move               # Vị trí đích
                })
        return valid_moves
    
    def get_best_move(self, game: ChessGame, color: str) -> Tuple[Optional[Dict], float, Dict[str, Any]]:
        """
        Get the best move for the given color.
        Tìm nước đi tốt nhất cho màu cờ được chỉ định.
        
        Returns:
            Tuple of (best_move, score, stats) - Nước đi tốt nhất, điểm số, thống kê
        """
        self.position_count = 0  # Reset bộ đếm vị trí
        start_time = time.time()  # Bắt đầu tính thời gian
        
        # Gọi thuật toán minimax để tìm nước đi tốt nhất
        best_move, score = self.minimax(
            game.board,      # Bàn cờ hiện tại
            self.depth,      # Độ sâu tìm kiếm
            float('-inf'),   # Alpha ban đầu
            float('inf'),    # Beta ban đầu
            True,            # Bắt đầu với tối đa hóa
            color           # Màu cờ đang tìm nước đi
        )
        
        self.evaluation_time = time.time() - start_time  # Tính thời gian đã dùng
        
        # Tạo thống kê
        stats = {
            'positions_evaluated': self.position_count,  # Số vị trí đã đánh giá
            'evaluation_time': self.evaluation_time,     # Thời gian đánh giá
            'positions_per_second': self.position_count / self.evaluation_time if self.evaluation_time > 0 else 0  # Tốc độ đánh giá
        }
        
        return best_move, score, stats
    
    def set_depth(self, depth: int):
        """Set the search depth for the AI.
        Thiết lập độ sâu tìm kiếm cho AI."""
        self.depth = depth

class ChessAIGame(ChessGame):
    """Extended chess game with AI integration.
    Trò chơi cờ vua mở rộng với tích hợp AI."""
    
    def __init__(self, ai_depth: int = 3):
        super().__init__()
        self.ai = ChessAI(ai_depth)        # Khởi tạo AI với độ sâu
        self.ai_color = 'black'            # AI chơi màu đen mặc định
        self.stats = {}                    # Thống kê hiệu suất
    
    def make_ai_move(self) -> Tuple[bool, Dict[str, Any]]:
        """Make an AI move and return success status and stats.
        Thực hiện nước đi của AI và trả về trạng thái thành công cùng thống kê."""
        # Kiểm tra điều kiện để AI có thể đi
        if self.game_over or self.current_player != self.ai_color:
            return False, {}
        
        # Check if AI is in checkmate or stalemate
        # Kiểm tra AI có bị chiếu hết hoặc hòa cờ không
        if self.board.is_checkmate(self.ai_color):
            self.game_over = True
            self.winner = 'white'  # Người chơi thắng
            return False, {}
        elif self.board.is_stalemate(self.ai_color):
            self.game_over = True
            self.winner = None  # Hòa cờ
            return False, {}
        
        # Tìm và thực hiện nước đi tốt nhất
        best_move, score, stats = self.ai.get_best_move(self, self.ai_color)
        self.stats = stats
        
        if best_move is None:
            # No valid moves found - this shouldn't happen if checkmate/stalemate check above works
            # Không tìm thấy nước đi hợp lệ - không nên xảy ra nếu kiểm tra chiếu hết/hòa cờ ở trên hoạt động
            print("AI has no valid moves - this indicates a bug in move validation")
            return False, stats
        
        # Make the move
        # Thực hiện nước đi
        success = self.make_move(best_move['from'], best_move['to'])
        return success, stats
    
    def set_ai_color(self, color: str):
        """Set which color the AI plays.
        Thiết lập màu cờ mà AI chơi."""
        self.ai_color = color
    
    def set_ai_depth(self, depth: int):
        """Set the AI search depth.
        Thiết lập độ sâu tìm kiếm của AI."""
        self.ai.depth = depth
    
    def get_ai_stats(self) -> Dict[str, Any]:
        """Get AI evaluation statistics.
        Lấy thống kê đánh giá của AI."""
        return self.stats

if __name__ == "__main__":
    # Test the AI
    # Kiểm tra AI
    game = ChessAIGame(ai_depth=2)
    print("Initial board:")
    print("Bàn cờ ban đầu:")
    print(game.board)
    
    # Make a few moves
    # Thực hiện vài nước đi
    print("\nMaking AI move...")
    print("\nAI đang suy nghĩ...")
    success, stats = game.make_ai_move()
    if success:
        print(f"AI move made. Stats: {stats}")
        print(f"AI đã đi. Thống kê: {stats}")
        print(game.board)
    else:
        print("No valid AI move found.")
        print("Không tìm thấy nước đi hợp lệ cho AI.")
