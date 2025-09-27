"""
Test script to verify all chess game components work correctly
"""

import sys
import traceback

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    try:
        from chess_game import ChessGame, ChessBoard, ChessPiece
        from chess_ai import ChessAI, ChessAIGame
        print("✓ All modules imported successfully")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_basic_game():
    """Test basic chess game functionality."""
    print("\nTesting basic game...")
    try:
        from chess_game import ChessGame
        
        game = ChessGame()
        assert game.current_player == 'white'
        assert not game.game_over
        
        # Test move
        success = game.make_move((6, 4), (4, 4))  # e2 to e4
        assert success
        assert game.current_player == 'black'
        
        print("✓ Basic game functionality works")
        return True
    except Exception as e:
        print(f"✗ Basic game test failed: {e}")
        return False

def test_ai():
    """Test AI functionality."""
    print("\nTesting AI...")
    try:
        from chess_ai import ChessAIGame
        
        game = ChessAIGame(ai_depth=2)
        
        # Make a human move first
        game.make_move((6, 4), (4, 4))  # e2 to e4
        
        # Test AI move
        success, stats = game.make_ai_move()
        assert success
        assert 'positions_evaluated' in stats
        
        print("✓ AI functionality works")
        return True
    except Exception as e:
        print(f"✗ AI test failed: {e}")
        return False

def test_gui_import():
    """Test that GUI can be imported."""
    print("\nTesting GUI import...")
    try:
        import pygame
        from chess_gui import ChessGUI
        print("✓ GUI modules imported successfully")
        return True
    except Exception as e:
        print(f"✗ GUI import failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=== Chess Game Test Suite ===\n")
    
    tests = [
        test_imports,
        test_basic_game,
        test_ai,
        test_gui_import
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"✗ Test {test.__name__} crashed: {e}")
            traceback.print_exc()
    
    print(f"\n=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! Game is ready to play.")
        print("\nTo run the game:")
        print("  python3 chess_gui.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
