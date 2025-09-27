"""
Demo script for testing the chess game without GUI
"""

from chess_game import ChessGame
from chess_ai import ChessAIGame

def demo_basic_game():
    """Demo basic chess game functionality."""
    print("=== Basic Chess Game Demo ===")
    game = ChessGame()
    print("Initial board:")
    print(game.board)
    print(f"Current player: {game.current_player}")
    print(f"Game status: {game.get_game_status()}")
    
    # Try to make a move
    print("\nTrying to move pawn from e2 to e4...")
    success = game.make_move((6, 4), (4, 4))  # e2 to e4
    if success:
        print("Move successful!")
        print(game.board)
        print(f"Current player: {game.current_player}")
    else:
        print("Move failed!")

def demo_ai_game():
    """Demo AI chess game."""
    print("\n=== AI Chess Game Demo ===")
    game = ChessAIGame(ai_depth=2)
    print("Initial board:")
    print(game.board)
    
    # Make AI move
    print("\nMaking AI move...")
    success, stats = game.make_ai_move()
    if success:
        print("AI move successful!")
        print(f"AI Stats: {stats}")
        print(game.board)
        print(f"Game status: {game.get_game_status()}")
    else:
        print("AI move failed!")

def demo_move_validation():
    """Demo move validation."""
    print("\n=== Move Validation Demo ===")
    game = ChessGame()
    
    # Test valid moves
    print("Testing valid moves for white pawn at e2:")
    pawn = game.board.get_piece(6, 4)  # e2
    if pawn:
        valid_moves = game.board.get_valid_moves(pawn)
        print(f"Valid moves: {valid_moves}")
        
        # Convert to algebraic notation for readability
        algebraic_moves = []
        for row, col in valid_moves:
            file = chr(ord('a') + col)
            rank = 8 - row
            algebraic_moves.append(f"{file}{rank}")
        print(f"Algebraic notation: {algebraic_moves}")

if __name__ == "__main__":
    try:
        demo_basic_game()
        demo_ai_game()
        demo_move_validation()
        print("\n=== Demo completed successfully! ===")
    except Exception as e:
        print(f"Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
