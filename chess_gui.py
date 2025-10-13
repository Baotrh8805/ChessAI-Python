"""
Module Giao Diện Cờ Vua (Chess GUI Module)
Cung cấp giao diện đồ họa cho trò chơi cờ vua sử dụng Pygame.
Bao gồm: hiển thị bàn cờ, xử lý tương tác người dùng, animation và UI controls.
"""

import pygame
import sys
import os
from typing import Tuple, Optional, List
from chess_game import ChessGame, ChessPiece
from chess_ai import ChessAIGame

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // 8
WINDOW_WIDTH = BOARD_SIZE + 350  # Extra space for UI
WINDOW_HEIGHT = BOARD_SIZE + 50

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
HIGHLIGHT = (255, 255, 0)
MOVE_HIGHLIGHT = (0, 255, 0)
CHECK_HIGHLIGHT = (255, 0, 0)
UI_BACKGROUND = (40, 40, 40)
UI_TEXT = (255, 255, 255)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER = (100, 149, 237)
BUTTON_ACTIVE = (50, 100, 150)
PROMOTION_BG = (60, 60, 60)

class ChessGUI:
    """Main GUI class for the chess game."""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Chess AI - Python Edition")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.game = ChessAIGame(ai_depth=3)
        self.selected_piece = None
        self.selected_square = None
        self.valid_moves = []
        self.highlighted_squares = []
        
        # UI elements
        self.font_large = pygame.font.Font(None, 32)
        self.font_medium = pygame.font.Font(None, 22)
        self.font_small = pygame.font.Font(None, 18)
        
        # Button definitions
        self.buttons = {
            'new_game': {'rect': pygame.Rect(BOARD_SIZE + 20, 60, 140, 35), 'text': 'New Game'},
            'undo': {'rect': pygame.Rect(BOARD_SIZE + 20, 105, 140, 35), 'text': 'Undo Move'},
            'depth_1': {'rect': pygame.Rect(BOARD_SIZE + 20, 175, 35, 35), 'text': '1'}, 
            'depth_2': {'rect': pygame.Rect(BOARD_SIZE + 60, 175, 35, 35), 'text': '2'},
            'depth_3': {'rect': pygame.Rect(BOARD_SIZE + 100, 175, 35, 35), 'text': '3'},
            'depth_4': {'rect': pygame.Rect(BOARD_SIZE + 140, 175, 35, 35), 'text': '4'},
            'depth_5': {'rect': pygame.Rect(BOARD_SIZE + 180, 175, 35, 35), 'text': '5'},
        }
        
        # Nút phong cấp tốt (Promotion buttons)
        self.promotion_buttons = {
            'queen': {'rect': pygame.Rect(BOARD_SIZE + 20, 300, 60, 40), 'text': 'Queen'},     # Phong hậu
            'rook': {'rect': pygame.Rect(BOARD_SIZE + 90, 300, 60, 40), 'text': 'Rook'},       # Phong xe
            'bishop': {'rect': pygame.Rect(BOARD_SIZE + 160, 300, 60, 40), 'text': 'Bishop'},  # Phong tượng
            'knight': {'rect': pygame.Rect(BOARD_SIZE + 230, 300, 60, 40), 'text': 'Knight'},  # Phong mã
        }
        
        # Cài đặt AI (AI settings)
        self.ai_depth = 3                    # Độ sâu tính toán AI mặc định
        self.show_ai_thinking = True         # Hiển thị quá trình AI suy nghĩ
        
        # Tải hình ảnh quân cờ
        self.piece_images = self._load_piece_images()
        
        # Chế độ game (Game mode)
        self.game_mode = 'human_vs_ai'       # 'human_vs_ai': người vs AI, 'ai_vs_ai': AI vs AI
        self.ai_thinking = False             # AI có đang suy nghĩ không
        
        # Trạng thái animation (Animation state)
        self.animating_piece = None          # Quân đang được animate
        self.animation_start_pos = None      # Vị trí bắt đầu animation
        self.animation_end_pos = None        # Vị trí kết thúc animation
        self.animation_progress = 0.0        # Tiến độ animation (0.0 - 1.0)
        self.animation_speed = 0.05          # Tốc độ animation
    
    def _load_piece_images(self) -> dict:
        """
        Tải hình ảnh các quân cờ từ file.
        Returns: Dictionary chứa hình ảnh đã tải, key = "color_piecetype"
        """
        images = {}
        piece_types = ['pawn', 'rook', 'knight', 'bishop', 'queen', 'king']  # Các loại quân cờ
        
        for piece_type in piece_types:
            for color in ['white', 'black']:
                # Mapping tên quân sang ký hiệu file
                piece_mapping = {
                    'pawn': 'P',    # Tốt
                    'rook': 'R',    # Xe  
                    'knight': 'N',  # Mã
                    'bishop': 'B',  # Tượng
                    'queen': 'Q',   # Hậu
                    'king': 'K'     # Vua
                }
                
                # Tạo tên file: wK.png (white king), bQ.png (black queen), etc.
                color_prefix = 'w' if color == 'white' else 'b'
                filename = f"{color_prefix}{piece_mapping[piece_type]}.png"
                filepath = os.path.join('img', 'chesspieces', 'wikipedia', filename)
                
                try:
                    if os.path.exists(filepath):  # Kiểm tra file có tồn tại không
                        # Tải và scale hình ảnh
                        image = pygame.image.load(filepath)
                        # Scale cho vừa với ô cờ (để lại 10px margin)
                        image = pygame.transform.scale(image, (SQUARE_SIZE - 10, SQUARE_SIZE - 10))
                        images[f"{color}_{piece_type}"] = image
                        print(f"Loaded image: {filepath}")
                    else:
                        print(f"Image not found: {filepath}")
                        # Fallback to simple colored rectangle
                        images[f"{color}_{piece_type}"] = self._create_fallback_piece(piece_type, color)
                except Exception as e:
                    print(f"Error loading {filepath}: {e}")
                    # Fallback to simple colored rectangle
                    images[f"{color}_{piece_type}"] = self._create_fallback_piece(piece_type, color)
        
        return images
    
    def _create_fallback_piece(self, piece_type: str, color: str) -> pygame.Surface:
        """
        Tạo hình ảnh quân cờ đơn giản khi không tải được file.
        Args:
            piece_type: Loại quân ('pawn', 'king', etc.)
            color: Màu quân ('white', 'black')
        Returns: Surface chứa hình ảnh quân cờ fallback
        """
        piece_surface = pygame.Surface((SQUARE_SIZE - 10, SQUARE_SIZE - 10))
        piece_surface.set_colorkey((0, 0, 0))  # Làm màu đen trong suốt
        
        # Chọn màu dựa trên màu quân
        piece_color = WHITE if color == 'white' else BLACK
        border_color = BLACK if color == 'white' else WHITE
        
        # Draw piece as a circle with border
        pygame.draw.circle(piece_surface, piece_color, 
                         (SQUARE_SIZE//2 - 5, SQUARE_SIZE//2 - 5), 
                         SQUARE_SIZE//2 - 10)
        pygame.draw.circle(piece_surface, border_color, 
                         (SQUARE_SIZE//2 - 5, SQUARE_SIZE//2 - 5), 
                         SQUARE_SIZE//2 - 10, 3)
        
        # Add piece type text
        text = piece_type[0].upper()
        font = pygame.font.Font(None, 24)
        text_surface = font.render(text, True, border_color)
        text_rect = text_surface.get_rect(center=(SQUARE_SIZE//2 - 5, SQUARE_SIZE//2 - 5))
        piece_surface.blit(text_surface, text_rect)
        
        return piece_surface
    
    def _get_square_from_pos(self, pos: Tuple[int, int]) -> Tuple[int, int]:
        """Convert screen position to board square."""
        x, y = pos
        if x < BOARD_SIZE and y < BOARD_SIZE:
            col = x // SQUARE_SIZE
            row = y // SQUARE_SIZE
            return (row, col)
        return None
    
    def _get_pos_from_square(self, square: Tuple[int, int]) -> Tuple[int, int]:
        """Convert board square to screen position."""
        row, col = square
        x = col * SQUARE_SIZE
        y = row * SQUARE_SIZE
        return (x, y)
    
    def _draw_board(self):
        """Draw the chess board."""
        for row in range(8):
            for col in range(8):
                x = col * SQUARE_SIZE
                y = row * SQUARE_SIZE
                
                # Choose square color
                if (row + col) % 2 == 0:
                    color = LIGHT_SQUARE
                else:
                    color = DARK_SQUARE
                
                # Highlight selected square
                if self.selected_square == (row, col):
                    color = HIGHLIGHT
                elif (row, col) in self.highlighted_squares:
                    color = MOVE_HIGHLIGHT
                
                pygame.draw.rect(self.screen, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))
                
                # Draw piece if present (but not if it's being animated)
                piece = self.game.board.get_piece(row, col)
                if piece and piece != self.animating_piece:
                    piece_key = f"{piece.color}_{piece.piece_type}"
                    if piece_key in self.piece_images:
                        piece_x = x + 5
                        piece_y = y + 5
                        self.screen.blit(self.piece_images[piece_key], (piece_x, piece_y))
        
        # Draw animating piece
        if self.animating_piece:
            self._draw_animating_piece()
    
    def _draw_animating_piece(self):
        """Draw the piece that is currently being animated."""
        if not self.animating_piece or not self.animation_start_pos or not self.animation_end_pos:
            return
        
        # Calculate current position
        start_x, start_y = self.animation_start_pos
        end_x, end_y = self.animation_end_pos
        
        current_x = start_x + (end_x - start_x) * self.animation_progress
        current_y = start_y + (end_y - start_y) * self.animation_progress
        
        # Draw the piece at current position
        piece_key = f"{self.animating_piece.color}_{self.animating_piece.piece_type}"
        if piece_key in self.piece_images:
            piece_x = current_x + 5
            piece_y = current_y + 5
            self.screen.blit(self.piece_images[piece_key], (piece_x, piece_y))
    
    def _draw_ui(self):
        """Draw the user interface elements."""
        # Draw background for UI area
        ui_rect = pygame.Rect(BOARD_SIZE, 0, WINDOW_WIDTH - BOARD_SIZE, WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, UI_BACKGROUND, ui_rect)
        
        # Draw title
        title_text = "Chess AI"
        title_surface = self.font_large.render(title_text, True, UI_TEXT)
        self.screen.blit(title_surface, (BOARD_SIZE + 20, 15))
        
        # Draw game status
        status_text = self.game.get_game_status()
        status_surface = self.font_medium.render(status_text, True, UI_TEXT)
        self.screen.blit(status_surface, (BOARD_SIZE + 20, 35))
        
        # Draw buttons
        for button_name, button_data in self.buttons.items():
            if button_name.startswith('depth_'):
                # Special handling for depth buttons
                depth_num = int(button_name.split('_')[1])
                if depth_num == self.ai_depth:
                    color = BUTTON_ACTIVE
                else:
                    color = BUTTON_COLOR
            else:
                color = BUTTON_HOVER if self._is_button_hovered(button_data['rect']) else BUTTON_COLOR
            
            pygame.draw.rect(self.screen, color, button_data['rect'])
            pygame.draw.rect(self.screen, WHITE, button_data['rect'], 2)
            
            # Draw button text
            text_surface = self.font_medium.render(button_data['text'], True, UI_TEXT)
            text_rect = text_surface.get_rect(center=button_data['rect'].center)
            self.screen.blit(text_surface, text_rect)
        
        # Draw AI depth label
        depth_label = "AI Difficulty:"
        depth_surface = self.font_medium.render(depth_label, True, UI_TEXT)
        self.screen.blit(depth_surface, (BOARD_SIZE + 20, 150))
        
        # Draw promotion buttons if needed
        if self.game.pending_promotion:
            self._draw_promotion_ui()
        
        # Draw AI stats if available
        if hasattr(self.game, 'stats') and self.game.stats:
            stats_y = 400 if not self.game.pending_promotion else 500
            stats_title = "AI Performance:"
            title_surface = self.font_medium.render(stats_title, True, UI_TEXT)
            self.screen.blit(title_surface, (BOARD_SIZE + 20, stats_y))
            
            stats_y += 30
            stats_text = f"Positions evaluated: {self.game.stats.get('positions_evaluated', 0):,}"
            stats_surface = self.font_small.render(stats_text, True, UI_TEXT)
            self.screen.blit(stats_surface, (BOARD_SIZE + 20, stats_y))
            
            stats_y += 20
            stats_text = f"Time taken: {self.game.stats.get('evaluation_time', 0):.2f} seconds"
            stats_surface = self.font_small.render(stats_text, True, UI_TEXT)
            self.screen.blit(stats_surface, (BOARD_SIZE + 20, stats_y))
            
            stats_y += 20
            stats_text = f"Speed: {self.game.stats.get('positions_per_second', 0):,.0f} pos/s"
            stats_surface = self.font_small.render(stats_text, True, UI_TEXT)
            self.screen.blit(stats_surface, (BOARD_SIZE + 20, stats_y))
        
        # Draw thinking indicator
        if self.ai_thinking:
            thinking_text = "AI is thinking..."
            thinking_surface = self.font_medium.render(thinking_text, True, (255, 255, 0))
            self.screen.blit(thinking_surface, (BOARD_SIZE + 20, 550))
        
        # Draw instructions
        instructions = [
            "How to play:",
            "1. Click your piece",
            "2. Click destination",
            "3. AI will respond"
        ]
        
        inst_y = 600
        for instruction in instructions:
            inst_surface = self.font_small.render(instruction, True, UI_TEXT)
            self.screen.blit(inst_surface, (BOARD_SIZE + 20, inst_y))
            inst_y += 18
    
    def _draw_promotion_ui(self):
        """Draw pawn promotion UI."""
        # Draw background
        promo_rect = pygame.Rect(BOARD_SIZE + 10, 280, 300, 80)
        pygame.draw.rect(self.screen, PROMOTION_BG, promo_rect)
        pygame.draw.rect(self.screen, WHITE, promo_rect, 2)
        
        # Draw title
        title_text = "Promote Pawn to:"
        title_surface = self.font_medium.render(title_text, True, UI_TEXT)
        self.screen.blit(title_surface, (BOARD_SIZE + 20, 290))
        
        # Draw promotion buttons
        for piece_type, button_data in self.promotion_buttons.items():
            color = BUTTON_HOVER if self._is_button_hovered(button_data['rect']) else BUTTON_COLOR
            pygame.draw.rect(self.screen, color, button_data['rect'])
            pygame.draw.rect(self.screen, WHITE, button_data['rect'], 2)
            
            # Draw button text
            text_surface = self.font_small.render(button_data['text'], True, UI_TEXT)
            text_rect = text_surface.get_rect(center=button_data['rect'].center)
            self.screen.blit(text_surface, text_rect)
    
    def _is_button_hovered(self, rect: pygame.Rect) -> bool:
        """Check if a button is being hovered."""
        mouse_pos = pygame.mouse.get_pos()
        return rect.collidepoint(mouse_pos)
    
    def _handle_click(self, pos: Tuple[int, int]):
        """Handle mouse click events."""
        x, y = pos
        
        # Don't handle clicks during animation
        if self.animating_piece:
            return
        
        # Check if clicking on promotion buttons
        if self.game.pending_promotion:
            for piece_type, button_data in self.promotion_buttons.items():
                if button_data['rect'].collidepoint(x, y):
                    self._handle_promotion_click(piece_type)
                    return
        
        # Check if clicking on regular buttons
        for button_name, button_data in self.buttons.items():
            if button_data['rect'].collidepoint(x, y):
                self._handle_button_click(button_name)
                return
        
        # Check if clicking on the board
        if x < BOARD_SIZE and y < BOARD_SIZE:
            square = self._get_square_from_pos(pos)
            if square:
                self._handle_board_click(square)
    
    def _handle_promotion_click(self, piece_type: str):
        """Handle pawn promotion button click."""
        if self.game.promote_pawn(piece_type):
            self._clear_selection()
            # If it's AI's turn and we're in human vs AI mode
            if (self.game_mode == 'human_vs_ai' and 
                self.game.current_player == self.game.ai_color and 
                not self.game.game_over):
                self._make_ai_move()
    
    def _handle_button_click(self, button_name: str):
        """Handle button click events."""
        if button_name == 'new_game':
            self._new_game()
        elif button_name == 'undo':
            self._undo_move()
        elif button_name.startswith('depth_'):
            depth = int(button_name.split('_')[1])
            self._set_ai_depth(depth)
    
    def _handle_board_click(self, square: Tuple[int, int]):
        """Handle board click events."""
        row, col = square
        piece = self.game.board.get_piece(row, col)
        
        # If a piece is selected and we click on a valid move
        if self.selected_piece and square in self.valid_moves:
            self._make_move_with_animation(self.selected_square, square)
            self._clear_selection()
        # If we click on our own piece
        elif piece and piece.color == self.game.current_player:
            self._select_piece(piece, square)
        # If we click on empty square or opponent piece
        else:
            self._clear_selection()
    
    def _select_piece(self, piece: ChessPiece, square: Tuple[int, int]):
        """Select a piece and show valid moves."""
        self.selected_piece = piece
        self.selected_square = square
        self.valid_moves = self.game.board.get_valid_moves(piece)
        self.highlighted_squares = self.valid_moves.copy()
    
    def _clear_selection(self):
        """Clear piece selection."""
        self.selected_piece = None
        self.selected_square = None
        self.valid_moves = []
        self.highlighted_squares = []
    
    def _make_move_with_animation(self, from_square: Tuple[int, int], to_square: Tuple[int, int]):
        """Make a move with animation."""
        # Start animation
        self.animating_piece = self.game.board.get_piece(*from_square)
        self.animation_start_pos = self._get_pos_from_square(from_square)
        self.animation_end_pos = self._get_pos_from_square(to_square)
        self.animation_progress = 0.0
        
        # Make the move immediately in the game logic
        success = self.game.make_move(from_square, to_square)
        if not success:
            # If move failed, cancel animation
            self.animating_piece = None
            return
        
        # Clear selection immediately
        self._clear_selection()
    
    def _update_animation(self):
        """Update animation progress."""
        if not self.animating_piece:
            return
        
        self.animation_progress += self.animation_speed
        
        if self.animation_progress >= 1.0:
            # Animation finished
            self.animating_piece = None
            self.animation_start_pos = None
            self.animation_end_pos = None
            self.animation_progress = 0.0
            
            # If it's AI's turn and we're in human vs AI mode
            if (self.game_mode == 'human_vs_ai' and 
                self.game.current_player == self.game.ai_color and 
                not self.game.game_over):
                self._make_ai_move()
    
    def _make_move(self, from_square: Tuple[int, int], to_square: Tuple[int, int]):
        """Make a move on the board (without animation)."""
        success = self.game.make_move(from_square, to_square)
        if success:
            self._clear_selection()
            
            # If it's AI's turn and we're in human vs AI mode
            if (self.game_mode == 'human_vs_ai' and 
                self.game.current_player == self.game.ai_color and 
                not self.game.game_over):
                self._make_ai_move()
    
    def _make_ai_move(self):
        """Make an AI move."""
        if (self.game.current_player == self.game.ai_color and 
            not self.game.game_over):
            self.ai_thinking = True
            success, stats = self.game.make_ai_move()
            self.ai_thinking = False
            
            if not success:
                print("AI couldn't find a valid move - checking game state...")
                # Check if AI is in checkmate or stalemate
                if self.game.board.is_checkmate(self.game.ai_color):
                    print("AI is in checkmate - Human wins!")
                    self.game.game_over = True
                    self.game.winner = 'white'
                elif self.game.board.is_stalemate(self.game.ai_color):
                    print("AI is in stalemate - It's a draw!")
                    self.game.game_over = True
                    self.game.winner = None
                else:
                    print("Unexpected error - AI has no valid moves but not in checkmate/stalemate")
    
    def _new_game(self):
        """Start a new game."""
        self.game = ChessAIGame(ai_depth=self.ai_depth)
        self._clear_selection()
        self.animating_piece = None
    
    def _undo_move(self):
        """Undo the last move."""
        if self.game.undo_move():
            self._clear_selection()
            self.animating_piece = None
    
    def _set_ai_depth(self, depth: int):
        """Set the AI search depth."""
        self.ai_depth = depth
        self.game.set_ai_depth(depth)
    
    def run(self):
        """Main game loop."""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self._handle_click(event.pos)
            
            # Update animation
            self._update_animation()
            
            # Draw everything
            self.screen.fill(WHITE)
            self._draw_board()
            self._draw_ui()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

def main():
    """Main function to run the chess game."""
    try:
        gui = ChessGUI()
        gui.run()
    except Exception as e:
        print(f"Error running chess game: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()
