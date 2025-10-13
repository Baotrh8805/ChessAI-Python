"""
Module Logic Cờ Vua (Chess Game Logic Module)
Triển khai cơ chế cốt lõi của trò chơi cờ vua bao gồm biểu diễn bàn cờ, 
xác thực nước đi và quản lý trạng thái game.
"""

import copy
from typing import List, Tuple, Optional, Dict, Any

class ChessPiece:
    """
    Đại diện cho một quân cờ với loại, màu và vị trí của nó.
    (Represents a chess piece with its type, color, and position.)
    """
    
    def __init__(self, piece_type: str, color: str, position: Tuple[int, int]):
        """
        Khởi tạo quân cờ mới.
        Args:
            piece_type: Loại quân ('pawn', 'rook', 'knight', 'bishop', 'queen', 'king')
            color: Màu quân ('white' hoặc 'black') 
            position: Vị trí trên bàn cờ (row, col)
        """
        self.piece_type = piece_type  # Loại quân: 'pawn'(tốt), 'rook'(xe), 'knight'(mã), 'bishop'(tượng), 'queen'(hậu), 'king'(vua)
        self.color = color  # Màu: 'white'(trắng) hoặc 'black'(đen)
        self.position = position  # Vị trí (hàng, cột) trên bàn cờ
        self.has_moved = False  # Đánh dấu quân này đã di chuyển chưa (quan trọng cho nhập thành và en passant)
    
    def __str__(self):
        """Trả về chuỗi đại diện ngắn gọn cho quân cờ (VD: WK = White King)"""
        return f"{self.color[0].upper()}{self.piece_type[0].upper()}"
    
    def __repr__(self):
        """Trả về chuỗi đại diện chi tiết cho debug"""
        return f"ChessPiece({self.piece_type}, {self.color}, {self.position})"

class ChessBoard:
    """
    Đại diện cho bàn cờ vua và quản lý vị trí các quân cờ.
    (Represents the chess board and manages piece positions.)
    """
    
    def __init__(self):
        """Khởi tạo bàn cờ 8x8 trống và thiết lập vị trí ban đầu"""
        self.board = [[None for _ in range(8)] for _ in range(8)]  # Bàn cờ 8x8, mỗi ô có thể chứa None hoặc ChessPiece
        self.setup_initial_position()  # Đặt các quân cờ vào vị trí khởi đầu
        self.move_history = []  # Lịch sử các nước đi để có thể undo
        self.captured_pieces = {'white': [], 'black': []}  # Danh sách quân bị bắt của mỗi bên
    
    def setup_initial_position(self):
        """Thiết lập vị trí ban đầu của cờ vua."""
        # Đặt các quân tốt (pawns)
        for col in range(8):
            self.board[1][col] = ChessPiece('pawn', 'black', (1, col))  # Tốt đen ở hàng 2 (index 1)
            self.board[6][col] = ChessPiece('pawn', 'white', (6, col))  # Tốt trắng ở hàng 7 (index 6)
        
        # Đặt các quân khác theo thứ tự chuẩn: xe, mã, tượng, hậu, vua, tượng, mã, xe
        piece_order = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']
        
        for col, piece_type in enumerate(piece_order):
            self.board[0][col] = ChessPiece(piece_type, 'black', (0, col))  # Quân đen ở hàng 1 (index 0)
            self.board[7][col] = ChessPiece(piece_type, 'white', (7, col))  # Quân trắng ở hàng 8 (index 7)
    
    def get_piece(self, row: int, col: int) -> Optional[ChessPiece]:
        """
        Lấy quân cờ tại vị trí đã cho.
        Returns: ChessPiece nếu có quân, None nếu ô trống hoặc vị trí không hợp lệ
        """
        if 0 <= row < 8 and 0 <= col < 8:  # Kiểm tra vị trí có trong bàn cờ 8x8 không
            return self.board[row][col]
        return None
    
    def set_piece(self, row: int, col: int, piece: Optional[ChessPiece]):
        """
        Đặt quân cờ tại vị trí đã cho.
        Args:
            piece: ChessPiece để đặt, hoặc None để xóa quân tại vị trí đó
        """
        if 0 <= row < 8 and 0 <= col < 8:  # Kiểm tra vị trí hợp lệ
            self.board[row][col] = piece
            if piece:
                piece.position = (row, col)  # Cập nhật vị trí của quân cờ
    
    def move_piece(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], promotion_piece: str = None) -> bool:
        """
        Di chuyển quân cờ từ vị trí này sang vị trí khác.
        Args:
            from_pos: Vị trí xuất phát (row, col)
            to_pos: Vị trí đích (row, col)  
            promotion_piece: Loại quân để phong cấp tốt (nếu có)
        Returns: True nếu di chuyển thành công, False nếu thất bại
        """
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        piece = self.get_piece(from_row, from_col)
        if not piece:  # Không có quân tại vị trí xuất phát
            return False
        
        # Kiểm tra xem có quân nào bị bắt không
        captured_piece = self.get_piece(to_row, to_col)
        if captured_piece:
            self.captured_pieces[captured_piece.color].append(captured_piece)  # Thêm vào danh sách quân bị bắt
        
        # Xử lý phong cấp tốt (pawn promotion)
        if piece.piece_type == 'pawn' and (to_row == 0 or to_row == 7):  # Tốt đến cuối bàn cờ
            if promotion_piece:
                piece.piece_type = promotion_piece  # Phong cấp thành quân được chỉ định
            else:
                # Mặc định phong cấp thành hậu nếu không chỉ định
                piece.piece_type = 'queen'
        
        # Ghi lại nước đi vào lịch sử để có thể undo
        move_record = {
            'from': from_pos,                    # Vị trí xuất phát
            'to': to_pos,                       # Vị trí đích  
            'piece': piece,                     # Quân cờ được di chuyển
            'captured': captured_piece,         # Quân bị bắt (nếu có)
            'piece_type': piece.piece_type,     # Loại quân
            'color': piece.color,               # Màu quân
            'promotion': promotion_piece        # Quân phong cấp (nếu có)
        }
        self.move_history.append(move_record)
        
        # Thực hiện di chuyển quân cờ
        self.set_piece(from_row, from_col, None)  # Xóa quân khỏi vị trí cũ
        self.set_piece(to_row, to_col, piece)     # Đặt quân vào vị trí mới
        piece.has_moved = True                    # Đánh dấu quân đã di chuyển
        
        return True
    
    def undo_move(self) -> bool:
        """
        Hoàn tác nước đi cuối cùng.
        Returns: True nếu hoàn tác thành công, False nếu không có nước đi để hoàn tác
        """
        if not self.move_history:  # Không có nước đi nào trong lịch sử
            return False
        
        last_move = self.move_history.pop()  # Lấy và xóa nước đi cuối cùng
        from_pos = last_move['from']         # Vị trí xuất phát ban đầu
        to_pos = last_move['to']             # Vị trí đích
        piece = last_move['piece']           # Quân cờ được di chuyển
        captured = last_move['captured']     # Quân bị bắt (nếu có)
        original_piece_type = last_move.get('original_piece_type', piece.piece_type)
        
        # Di chuyển quân về vị trí ban đầu
        self.set_piece(to_pos[0], to_pos[1], None)        # Xóa quân khỏi vị trí đích
        self.set_piece(from_pos[0], from_pos[1], piece)   # Đặt quân về vị trí xuất phát
        piece.has_moved = not last_move.get('was_first_move', True)  # Khôi phục trạng thái has_moved
        
        # Khôi phục loại quân ban đầu nếu có phong cấp
        if 'promotion' in last_move and last_move['promotion']:
            piece.piece_type = original_piece_type  # Đổi từ hậu về tốt (hoặc quân khác)
        
        # Khôi phục quân bị bắt
        if captured:
            self.set_piece(to_pos[0], to_pos[1], captured)              # Đặt lại quân bị bắt
            self.captured_pieces[captured.color].remove(captured)      # Xóa khỏi danh sách bị bắt
        
        return True
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Kiểm tra xem vị trí có nằm trong phạm vi bàn cờ không."""
        return 0 <= row < 8 and 0 <= col < 8
    
    def get_all_pieces(self, color: str = None) -> List[ChessPiece]:
        """
        Lấy tất cả quân cờ trên bàn, có thể lọc theo màu.
        Args:
            color: Màu để lọc ('white', 'black', hoặc None để lấy tất cả)
        Returns: Danh sách các quân cờ
        """
        pieces = []
        for row in range(8):
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece and (color is None or piece.color == color):
                    pieces.append(piece)
        return pieces
    
    def find_king(self, color: str) -> Optional[ChessPiece]:
        """
        Tìm vua của màu đã chỉ định.
        Args:
            color: Màu của vua cần tìm ('white' hoặc 'black')
        Returns: ChessPiece của vua, hoặc None nếu không tìm thấy
        """
        for piece in self.get_all_pieces(color):
            if piece.piece_type == 'king':
                return piece
        return None
    
    def is_in_check(self, color: str) -> bool:
        """
        Kiểm tra xem vua của màu đã chỉ định có đang bị chiếu không.
        Args:
            color: Màu cần kiểm tra ('white' hoặc 'black')
        Returns: True nếu vua đang bị chiếu, False nếu không
        """
        king = self.find_king(color)
        if not king:  # Không tìm thấy vua (trường hợp bất thường)
            return False
        
        # Kiểm tra xem có quân đối phương nào có thể tấn công vua không
        opponent_color = 'black' if color == 'white' else 'white'  # Màu đối phương
        for piece in self.get_all_pieces(opponent_color):
            if self.can_attack(piece, king.position):  # Nếu quân này có thể tấn công vua
                return True
        return False
    
    def can_attack(self, piece: ChessPiece, target_pos: Tuple[int, int]) -> bool:
        """
        Kiểm tra xem một quân cờ có thể tấn công vị trí đích không.
        (Dùng để kiểm tra chiếu, không quan tâm đến việc vua có bị chiếu sau nước đi)
        """
        return self.is_valid_move(piece, target_pos, check_king_safety=False)
    
    def is_valid_move(self, piece: ChessPiece, target_pos: Tuple[int, int], check_king_safety: bool = True) -> bool:
        """
        Kiểm tra xem nước đi có hợp lệ cho một quân cờ không.
        Args:
            piece: Quân cờ cần di chuyển
            target_pos: Vị trí đích (row, col)
            check_king_safety: Có kiểm tra xem nước đi có làm vua bị chiếu không
        Returns: True nếu nước đi hợp lệ
        """
        if not piece or not self.is_valid_position(*target_pos):
            return False
        
        from_pos = piece.position
        to_row, to_col = target_pos
        
        # Kiểm tra xem vị trí đích có quân cùng màu không (không thể bắt quân cùng màu)
        target_piece = self.get_piece(to_row, to_col)
        if target_piece and target_piece.color == piece.color:
            return False
        
        # Kiểm tra nước đi có hợp lệ theo luật riêng của từng loại quân không
        if not self._is_piece_move_valid(piece, from_pos, target_pos):
            return False
        
        # Kiểm tra xem nước đi có khiến vua của mình bị chiếu không
        if check_king_safety:
            # Thực hiện nước đi tạm thời để kiểm tra
            original_piece = self.get_piece(to_row, to_col)       # Lưu quân tại vị trí đích
            self.set_piece(to_row, to_col, piece)                # Di chuyển quân đến đích
            self.set_piece(from_pos[0], from_pos[1], None)       # Xóa quân khỏi vị trí cũ
            piece.position = target_pos                          # Cập nhật vị trí quân
            
            in_check = self.is_in_check(piece.color)             # Kiểm tra vua có bị chiếu không
            
            # Hoàn tác nước đi tạm thời
            self.set_piece(from_pos[0], from_pos[1], piece)      # Đưa quân về vị trí cũ
            self.set_piece(to_row, to_col, original_piece)       # Khôi phục quân tại đích
            piece.position = from_pos                            # Khôi phục vị trí quân
            
            if in_check:  # Nếu nước đi khiến vua bị chiếu thì nước đi không hợp lệ
                return False
        
        return True
    
    def _is_piece_move_valid(self, piece: ChessPiece, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        """
        Kiểm tra xem nước đi có hợp lệ theo luật riêng của từng loại quân không.
        (Không kiểm tra việc vua bị chiếu, chỉ kiểm tra luật di chuyển cơ bản)
        """
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        row_diff = to_row - from_row  # Chênh lệch hàng (âm = đi lên, dương = đi xuống)
        col_diff = to_col - from_col  # Chênh lệch cột (âm = đi trái, dương = đi phải)
        
        # Gọi hàm kiểm tra riêng cho từng loại quân
        if piece.piece_type == 'pawn':     # Tốt
            return self._is_pawn_move_valid(piece, from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'rook':   # Xe
            return self._is_rook_move_valid(from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'knight': # Mã
            return self._is_knight_move_valid(row_diff, col_diff)
        elif piece.piece_type == 'bishop': # Tượng
            return self._is_bishop_move_valid(from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'queen':  # Hậu
            return self._is_queen_move_valid(from_pos, to_pos, row_diff, col_diff)
        elif piece.piece_type == 'king':   # Vua
            return self._is_king_move_valid(row_diff, col_diff)
        
        return False  # Loại quân không xác định
    
    def _is_pawn_move_valid(self, piece: ChessPiece, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """
        Kiểm tra nước đi của quân tốt có hợp lệ không.
        Luật tốt: đi thẳng 1 ô, lần đầu có thể đi 2 ô, bắt chéo 1 ô
        """
        direction = 1 if piece.color == 'black' else -1    # Hướng di chuyển: đen đi xuống (+1), trắng đi lên (-1)
        start_row = 1 if piece.color == 'black' else 6     # Hàng xuất phát của tốt
        
        # Đi thẳng
        if col_diff == 0:  # Không thay đổi cột
            if row_diff == direction:  # Đi 1 ô theo hướng
                return self.get_piece(*to_pos) is None  # Ô đích phải trống
            elif row_diff == 2 * direction and from_pos[0] == start_row:  # Đi 2 ô từ vị trí ban đầu
                return (self.get_piece(*to_pos) is None and   # Ô đích phải trống
                       self.get_piece(from_pos[0] + direction, from_pos[1]) is None)  # Ô giữa cũng phải trống
        
        # Bắt chéo
        elif abs(col_diff) == 1 and row_diff == direction:  # Đi chéo 1 ô theo hướng
            return self.get_piece(*to_pos) is not None  # Phải có quân đối phương để bắt
        
        return False
    
    def _is_rook_move_valid(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """
        Kiểm tra nước đi của quân xe có hợp lệ không.
        Luật xe: đi thẳng hàng hoặc cột, không được nhảy qua quân khác
        """
        if row_diff != 0 and col_diff != 0:  # Xe chỉ đi thẳng, không đi chéo
            return False
        return self._is_path_clear(from_pos, to_pos)  # Kiểm tra đường đi có bị cản không
    
    def _is_knight_move_valid(self, row_diff: int, col_diff: int) -> bool:
        """
        Kiểm tra nước đi của quân mã có hợp lệ không.
        Luật mã: đi hình chữ L (2+1 hoặc 1+2), có thể nhảy qua quân khác
        """
        return (abs(row_diff) == 2 and abs(col_diff) == 1) or (abs(row_diff) == 1 and abs(col_diff) == 2)
    
    def _is_bishop_move_valid(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """
        Kiểm tra nước đi của quân tượng có hợp lệ không.
        Luật tượng: đi chéo, không được nhảy qua quân khác
        """
        if abs(row_diff) != abs(col_diff):  # Tượng chỉ đi chéo (chênh lệch hàng = chênh lệch cột)
            return False
        return self._is_path_clear(from_pos, to_pos)  # Kiểm tra đường đi có bị cản không
    
    def _is_queen_move_valid(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], row_diff: int, col_diff: int) -> bool:
        """
        Kiểm tra nước đi của quân hậu có hợp lệ không.
        Luật hậu: kết hợp xe + tượng (đi thẳng hoặc chéo), không được nhảy qua quân khác
        """
        if row_diff != 0 and col_diff != 0 and abs(row_diff) != abs(col_diff):  # Phải đi thẳng hoặc chéo
            return False
        return self._is_path_clear(from_pos, to_pos)  # Kiểm tra đường đi có bị cản không
    
    def _is_king_move_valid(self, row_diff: int, col_diff: int) -> bool:
        """
        Kiểm tra nước đi của quân vua có hợp lệ không.
        Luật vua: chỉ đi được 1 ô theo mọi hướng
        """
        return abs(row_diff) <= 1 and abs(col_diff) <= 1
    
    def _is_path_clear(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        """
        Kiểm tra xem đường đi giữa hai vị trí có bị cản không.
        (Dùng cho xe, tượng, hậu - những quân không được nhảy qua quân khác)
        """
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        # Tính hướng di chuyển (bước nhảy) cho mỗi chiều
        row_step = 0 if to_row == from_row else (1 if to_row > from_row else -1)  # 0, 1, hoặc -1
        col_step = 0 if to_col == from_col else (1 if to_col > from_col else -1)  # 0, 1, hoặc -1
        
        # Bắt đầu từ ô tiếp theo sau vị trí xuất phát
        current_row = from_row + row_step
        current_col = from_col + col_step
        
        # Kiểm tra từng ô trên đường đi (không bao gồm ô đích)
        while current_row != to_row or current_col != to_col:
            if self.get_piece(current_row, current_col) is not None:  # Có quân cản đường
                return False
            current_row += row_step    # Di chuyển đến ô tiếp theo
            current_col += col_step
        
        return True  # Đường đi không bị cản
    
    def get_valid_moves(self, piece: ChessPiece) -> List[Tuple[int, int]]:
        """
        Lấy tất cả nước đi hợp lệ của một quân cờ.
        Returns: Danh sách các vị trí (row, col) mà quân có thể di chuyển đến
        """
        valid_moves = []
        for row in range(8):
            for col in range(8):
                if self.is_valid_move(piece, (row, col)):  # Kiểm tra từng ô trên bàn cờ
                    valid_moves.append((row, col))
        return valid_moves
    
    def is_checkmate(self, color: str) -> bool:
        """
        Kiểm tra xem màu đã chỉ định có bị chiếu hết (checkmate) không.
        Checkmate = vua bị chiếu + không có nước đi hợp lệ nào
        """
        if not self.is_in_check(color):  # Nếu vua không bị chiếu thì không thể là checkmate
            return False
        
        # Kiểm tra xem có quân nào có thể di chuyển để cứu vua không
        for piece in self.get_all_pieces(color):
            if self.get_valid_moves(piece):  # Nếu còn nước đi hợp lệ
                return False
        
        return True  # Vua bị chiếu và không có nước đi nào → checkmate
    
    def is_stalemate(self, color: str) -> bool:
        """
        Kiểm tra xem màu đã chỉ định có bị bí (stalemate) không.
        Stalemate = vua không bị chiếu + không có nước đi hợp lệ nào → hòa
        """
        if self.is_in_check(color):  # Nếu vua đang bị chiếu thì không phải stalemate
            return False
        
        # Kiểm tra xem có nước đi hợp lệ nào không
        for piece in self.get_all_pieces(color):
            if self.get_valid_moves(piece):  # Nếu còn nước đi hợp lệ
                return False
        
        return True  # Vua không bị chiếu nhưng không có nước đi nào → stalemate
    
    def can_promote_pawn(self, piece: ChessPiece, target_pos: Tuple[int, int]) -> bool:
        """
        Kiểm tra xem tốt có thể được phong cấp tại vị trí đích không.
        Args:
            piece: Quân cờ cần kiểm tra
            target_pos: Vị trí đích (row, col)
        Returns: True nếu tốt có thể phong cấp
        """
        if piece.piece_type != 'pawn':  # Chỉ tốt mới có thể phong cấp
            return False
        
        to_row, to_col = target_pos
        # Tốt trắng phong cấp khi đến hàng 1 (index 0), tốt đen phong cấp khi đến hàng 8 (index 7)
        return (piece.color == 'white' and to_row == 0) or (piece.color == 'black' and to_row == 7)
    
    def get_fen(self) -> str:
        """
        Lấy biểu diễn FEN của bàn cờ.
        FEN (Forsyth-Edwards Notation) là cách mô tả vị trí cờ vua bằng chuỗi text.
        Returns: Chuỗi FEN mô tả vị trí hiện tại trên bàn cờ
        """
        fen_parts = []
        
        # Duyệt từng hàng trên bàn cờ
        for row in range(8):
            empty_count = 0  # Đếm số ô trống liên tiếp
            row_str = ""
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece is None:  # Ô trống
                    empty_count += 1
                else:  # Có quân cờ
                    if empty_count > 0:  # Thêm số ô trống trước quân này
                        row_str += str(empty_count)
                        empty_count = 0
                    # Ký hiệu quân: chữ hoa = trắng, chữ thường = đen
                    piece_char = piece.piece_type[0].upper()  # K, Q, R, B, N, P
                    if piece.color == 'black':
                        piece_char = piece_char.lower()       # k, q, r, b, n, p
                    row_str += piece_char
            if empty_count > 0:  # Thêm ô trống cuối hàng
                row_str += str(empty_count)
            fen_parts.append(row_str)
        
        return "/".join(fen_parts)  # Các hàng cách nhau bằng "/"
    
    def __str__(self):
        """
        Biểu diễn bàn cờ dưới dạng chuỗi để in ra console.
        Returns: Chuỗi hiển thị bàn cờ với tọa độ a-h và 1-8
        """
        result = "  a b c d e f g h\n"  # Header với tọa độ cột
        for row in range(8):
            result += f"{8-row} "  # Số thứ tự hàng (8, 7, 6, ..., 1)
            for col in range(8):
                piece = self.get_piece(row, col)
                if piece:
                    # Ký hiệu quân: chữ hoa = trắng, chữ thường = đen
                    piece_char = piece.piece_type[0].upper()  # K, Q, R, B, N, P
                    if piece.color == 'black':
                        piece_char = piece_char.lower()       # k, q, r, b, n, p
                    result += piece_char + " "
                else:
                    result += ". "  # Ô trống hiển thị bằng dấu chấm
            result += f"{8-row}\n"  # Số thứ tự hàng ở cuối
        result += "  a b c d e f g h"  # Footer với tọa độ cột
        return result

class ChessGame:
    """
    Class chính của trò chơi cờ vua, quản lý trạng thái và luồng game.
    (Main chess game class that manages the game state and flow.)
    """
    
    def __init__(self):
        """Khởi tạo game cờ vua mới"""
        self.board = ChessBoard()                    # Bàn cờ và các quân cờ
        self.current_player = 'white'                # Người chơi hiện tại (trắng đi trước)
        self.game_over = False                       # Game đã kết thúc chưa
        self.winner = None                           # Người thắng (None = hòa)
        self.game_mode = 'human_vs_ai'               # Chế độ: 'human_vs_human', 'human_vs_ai', 'ai_vs_ai'
        self.pending_promotion = None                # Lưu thông tin phong cấp tốt đang chờ xử lý
    
    def make_move(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], promotion_piece: str = None) -> bool:
        """
        Thực hiện một nước đi và trả về trạng thái thành công.
        Args:
            from_pos: Vị trí xuất phát (row, col)
            to_pos: Vị trí đích (row, col)
            promotion_piece: Quân để phong cấp tốt (nếu có)
        Returns: True nếu nước đi thành công
        """
        if self.game_over:  # Game đã kết thúc, không thể đi tiếp
            return False
        
        piece = self.board.get_piece(*from_pos)
        if not piece or piece.color != self.current_player:  # Không có quân hoặc không đúng lượt
            return False
        
        if not self.board.is_valid_move(piece, to_pos):  # Nước đi không hợp lệ
            return False
        
        # Kiểm tra phong cấp tốt
        if self.board.can_promote_pawn(piece, to_pos):
            if not promotion_piece:  # Chưa chọn quân để phong cấp
                # Lưu thông tin để chờ người chơi chọn quân phong cấp
                self.pending_promotion = {
                    'from_pos': from_pos,
                    'to_pos': to_pos,
                    'piece': piece
                }
                return True
            else:  # Đã chọn quân phong cấp
                # Thực hiện nước đi với phong cấp
                success = self.board.move_piece(from_pos, to_pos, promotion_piece)
                if success:
                    self._check_game_over()  # Kiểm tra game có kết thúc không
                    if not self.game_over:
                        self.current_player = 'black' if self.current_player == 'white' else 'white'  # Đổi lượt
                return success
        else:
            # Nước đi thường (không phong cấp)
            success = self.board.move_piece(from_pos, to_pos)
            if success:
                self._check_game_over()  # Kiểm tra game có kết thúc không
                if not self.game_over:
                    self.current_player = 'black' if self.current_player == 'white' else 'white'  # Đổi lượt
            return success
    
    def promote_pawn(self, promotion_piece: str) -> bool:
        """
        Phong cấp tốt sau khi di chuyển.
        Args:
            promotion_piece: Loại quân để phong cấp ('queen', 'rook', 'bishop', 'knight')
        Returns: True nếu phong cấp thành công
        """
        if not self.pending_promotion:  # Không có tốt nào đang chờ phong cấp
            return False
        
        from_pos = self.pending_promotion['from_pos']  # Vị trí xuất phát của tốt
        to_pos = self.pending_promotion['to_pos']      # Vị trí đích (cuối bàn cờ)
        piece = self.pending_promotion['piece']        # Quân tốt cần phong cấp
        
        # Thực hiện nước đi với phong cấp
        success = self.board.move_piece(from_pos, to_pos, promotion_piece)
        if success:
            self.pending_promotion = None  # Xóa thông tin phong cấp đang chờ
            self._check_game_over()        # Kiểm tra game có kết thúc không
            if not self.game_over:
                self.current_player = 'black' if self.current_player == 'white' else 'white'  # Đổi lượt
        
        return success
    
    def _check_game_over(self):
        """
        Kiểm tra xem game có kết thúc không (checkmate hoặc stalemate).
        Cập nhật self.game_over và self.winner.
        """
        if self.board.is_checkmate(self.current_player):  # Chiếu hết
            self.game_over = True
            self.winner = 'black' if self.current_player == 'white' else 'white'  # Đối phương thắng
        elif self.board.is_stalemate(self.current_player):  # Bí quân
            self.game_over = True
            self.winner = None  # Hòa
    
    def undo_move(self) -> bool:
        """
        Hoàn tác nước đi cuối cùng.
        Returns: True nếu hoàn tác thành công
        """
        if not self.board.move_history:  # Không có nước đi nào để hoàn tác
            return False
        
        # Hoàn tác nước đi trên bàn cờ
        success = self.board.undo_move()
        if success:
            # Đổi lại lượt về người chơi trước
            self.current_player = 'black' if self.current_player == 'white' else 'white'
            self.game_over = False             # Reset trạng thái game
            self.winner = None                 # Xóa thông tin người thắng
            self.pending_promotion = None      # Xóa thông tin phong cấp đang chờ
        
        return success
    
    def get_game_status(self) -> str:
        """
        Lấy thông báo trạng thái game hiện tại.
        Returns: Chuỗi mô tả trạng thái (đến lượt ai, chiếu, chiếu hết, hòa, etc.)
        """
        if self.game_over:  # Game đã kết thúc
            if self.winner:
                return f"Checkmate! {self.winner.capitalize()} wins!"  # Chiếu hết, có người thắng
            else:
                return "Stalemate! It's a draw!"  # Bí quân, hòa
        elif self.board.is_checkmate(self.current_player):  # Kiểm tra chiếu hết cho người chơi hiện tại
            # Set game over nếu chưa được set
            self.game_over = True
            self.winner = 'black' if self.current_player == 'white' else 'white'
            return f"Checkmate! {self.winner.capitalize()} wins!"
        elif self.board.is_stalemate(self.current_player):  # Kiểm tra bí quân
            # Set game over nếu chưa được set  
            self.game_over = True
            self.winner = None
            return "Stalemate! It's a draw!"
        elif self.board.is_in_check(self.current_player):  # Vua đang bị chiếu
            return f"{self.current_player.capitalize()} is in check!"
        elif self.pending_promotion:  # Đang chờ phong cấp tốt
            return f"Promote pawn to: Queen, Rook, Bishop, or Knight"
        else:  # Bình thường, đến lượt ai đó
            return f"{self.current_player.capitalize()}'s turn"
    
    def get_all_valid_moves(self, color: str) -> List[Dict[str, Any]]:
        """
        Lấy tất cả nước đi hợp lệ của một màu.
        Args:
            color: Màu cần lấy nước đi ('white' hoặc 'black')
        Returns: Danh sách dict chứa thông tin quân và nước đi
        """
        valid_moves = []
        for piece in self.board.get_all_pieces(color):  # Duyệt tất cả quân của màu đó
            moves = self.board.get_valid_moves(piece)   # Lấy nước đi hợp lệ của quân
            for move in moves:
                valid_moves.append({
                    'piece': piece,           # Quân cờ
                    'from': piece.position,   # Vị trí hiện tại
                    'to': move               # Vị trí có thể đi đến
                })
        return valid_moves

if __name__ == "__main__":
    # Test thử trò chơi cờ vua (chạy khi file được execute trực tiếp)
    game = ChessGame()
    print("Bàn cờ ban đầu:")
    print(game.board)
    print(f"\nTrạng thái game: {game.get_game_status()}")
