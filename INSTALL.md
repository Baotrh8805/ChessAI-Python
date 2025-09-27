# Hướng dẫn cài đặt và chạy Chess AI

## Yêu cầu hệ thống
- Python 3.7 trở lên
- Hệ điều hành: Windows, macOS, hoặc Linux

## Cài đặt

### Bước 1: Tạo virtual environment
```bash
python3 -m venv venv
```

### Bước 2: Kích hoạt virtual environment

**Trên Windows:**
```bash
venv\Scripts\activate
```

**Trên macOS/Linux:**
```bash
source venv/bin/activate
```

### Bước 3: Cài đặt thư viện
```bash
pip install -r requirements.txt
```

## Chạy game

### Chạy giao diện đồ họa (khuyến nghị)
```bash
python3 chess_gui.py
```

### Chạy demo console
```bash
python3 demo.py
```

## Cách chơi

### Giao diện đồ họa
1. **Chọn quân cờ**: Click vào quân cờ của bạn
2. **Di chuyển**: Click vào ô đích để di chuyển
3. **Nút điều khiển**:
   - **New Game**: Bắt đầu game mới
   - **Undo**: Hoàn tác nước đi
   - **AI Move**: Yêu cầu AI đi nước tiếp theo
   - **Depth 1-5**: Thay đổi độ sâu AI

### Phím tắt
- **ESC**: Thoát game
- **U**: Undo nước đi
- **N**: Game mới

## Xử lý lỗi

### Lỗi "ModuleNotFoundError"
```bash
# Đảm bảo virtual environment được kích hoạt
source venv/bin/activate  # macOS/Linux
# hoặc
venv\Scripts\activate     # Windows

# Cài đặt lại thư viện
pip install pygame numpy
```

### Lỗi "pygame not found"
```bash
pip install pygame
```

### Lỗi "numpy not found"
```bash
pip install numpy
```

## Tùy chỉnh

### Thay đổi độ sâu AI
Trong file `chess_gui.py`, dòng 25:
```python
self.game = ChessAIGame(ai_depth=3)  # Thay đổi số 3
```

### Thay đổi màu AI
Trong file `chess_gui.py`, dòng 26:
```python
self.ai_color = 'black'  # 'black' hoặc 'white'
```

## Gỡ cài đặt
```bash
# Xóa virtual environment
rm -rf venv  # macOS/Linux
# hoặc
rmdir /s venv  # Windows
```

## Hỗ trợ

Nếu gặp vấn đề, hãy kiểm tra:
1. Python version: `python3 --version`
2. Virtual environment: `which python3`
3. Thư viện: `pip list`
