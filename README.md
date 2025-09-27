# Chess AI - Python Edition

Một game cờ vua với AI thông minh được viết bằng Python, sử dụng thuật toán Minimax với Alpha-Beta Pruning.

## Tính năng

- **Giao diện đồ họa đẹp mắt** sử dụng Pygame
- **AI thông minh** sử dụng thuật toán Minimax với Alpha-Beta Pruning
- **Đánh giá vị trí** sử dụng Piece Square Tables (PST)
- **Nhiều chế độ chơi**: Người vs AI, AI vs AI
- **Tùy chỉnh độ sâu AI** (1-5)
- **Undo/Redo** nước đi
- **Hiển thị thống kê AI** (số vị trí đánh giá, thời gian, tốc độ)

## Cài đặt

1. Cài đặt Python 3.7 trở lên
2. Cài đặt các thư viện cần thiết:

```bash
pip install -r requirements.txt
```

## Chạy game

```bash
python chess_gui.py
```

## Cách chơi

1. **Chọn quân cờ**: Click vào quân cờ của bạn để chọn
2. **Di chuyển**: Click vào ô đích để di chuyển quân cờ
3. **Nút điều khiển**:
   - **New Game**: Bắt đầu game mới
   - **Undo**: Hoàn tác nước đi
   - **AI Move**: Yêu cầu AI đi nước tiếp theo
   - **Depth 1-5**: Thay đổi độ sâu tìm kiếm của AI

## Cấu trúc dự án

- `chess_game.py`: Logic game cờ vua cơ bản
- `chess_ai.py`: Thuật toán AI (Minimax + Alpha-Beta)
- `chess_gui.py`: Giao diện đồ họa Pygame
- `requirements.txt`: Danh sách thư viện cần thiết

## Thuật toán AI

### Minimax Algorithm
AI sử dụng thuật toán Minimax để tìm nước đi tốt nhất:
- **Maximizing player**: Tìm nước đi có điểm số cao nhất
- **Minimizing player**: Tìm nước đi có điểm số thấp nhất
- **Alpha-Beta Pruning**: Tối ưu hóa bằng cách cắt bỏ các nhánh không cần thiết

### Đánh giá vị trí
- **Piece Values**: Giá trị cơ bản của từng loại quân
- **Piece Square Tables**: Bảng điểm dựa trên vị trí quân cờ
- **Positional Evaluation**: Đánh giá dựa trên cấu trúc bàn cờ

### Cấu hình AI
- **Search Depth**: Độ sâu tìm kiếm (1-5)
- **Position Evaluation**: Đánh giá vị trí sử dụng PST
- **Move Ordering**: Sắp xếp nước đi để tối ưu Alpha-Beta

## Tùy chỉnh

### Thay đổi độ sâu AI
```python
game.set_ai_depth(4)  # Độ sâu 4
```

### Thay đổi màu AI
```python
game.set_ai_color('white')  # AI chơi quân trắng
```

### Chế độ AI vs AI
```python
game.game_mode = 'ai_vs_ai'
```

## Phát triển

### Thêm tính năng mới
1. Mở rộng `ChessGame` class trong `chess_game.py`
2. Cập nhật `ChessAI` class trong `chess_ai.py` nếu cần
3. Thêm UI elements trong `chess_gui.py`

### Tối ưu AI
- Thêm **opening book** cho nước mở đầu
- Implement **endgame tablebase**
- Thêm **quiescence search**
- Cải thiện **move ordering**

## Lịch sử

Dự án này được tạo lại từ phiên bản JavaScript gốc, với những cải tiến:
- Giao diện đồ họa đẹp hơn
- Code Python rõ ràng và dễ hiểu
- Tối ưu hóa thuật toán AI
- Thêm nhiều tính năng mới

## License

MIT License - Xem file LICENSE để biết thêm chi tiết.

## Tác giả

Dựa trên phiên bản gốc của Zhang Zeyu, được chuyển đổi và cải tiến cho Python.
