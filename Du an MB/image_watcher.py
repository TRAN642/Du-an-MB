import os
import time
import json
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

import google.generativeai as genai
import PIL.Image

# =========================================================================
# 1. CẤU HÌNH API Ở ĐÂY (THAY THẾ BẰNG API KEY CỦA BẠN)
# =========================================================================
GOOGLE_API_KEY = "AIzaSyA5kIE6On4mxUOouUcwWPIrM_ycucWFQ2I"  # <-- Điền API key Google Gemini vào đây
genai.configure(api_key=GOOGLE_API_KEY)

# =========================================================================
# CÁC THÔNG SỐ CƠ BẢN
# =========================================================================
WATCH_DIR = "dataset_matbang" # Thư mục sẽ theo dõi để nhận ảnh
DB_FILE = "architectural_knowledge_base.json"

class ImageHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        
        # Chỉ xử lý các file ảnh
        valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp')
        if event.src_path.lower().endswith(valid_extensions):
            print(f"\n[PHÁT HIỆN ẢNH MỚI] {event.src_path}")
            # Đợi 1 chút để file copy xong hẳn vào ổ cứng
            time.sleep(2)
            process_new_image(event.src_path)

def process_new_image(image_path):
    """
    Hàm này sẽ gửi ảnh lên AI để phân tích và cập nhật vào file DB
    """
    filename = os.path.basename(image_path)
    
    print(f"Đang tiến hành đọc và gửi ảnh {filename} lên AI...")
    
    try:
        # Load file database hiện tại
        if os.path.exists(DB_FILE):
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                db_data = json.load(f)
        else:
            db_data = {"processed_images": []}

        # Nếu ảnh đã xử lý rồi thì bỏ qua
        if filename in db_data.get("processed_images", []):
            print(f"Ảnh {filename} đã được học trước đó, bỏ qua.")
            return

        # =====================================================================
        # 2. ĐOẠN CODE GỌI AI PHÂN TÍCH (GEMINI) - BẠN SẼ CẦN CÓ INTERNET
        # =====================================================================
        # Khởi tạo model AI
        model = genai.GenerativeModel('gemini-1.5-pro') # Dùng model xử lý ảnh tốt nhất
        
        # Mở hình ảnh bằng thư viện Pillow
        img = PIL.Image.open(image_path)
        
        # Prompt (câu hỏi) gửi kèm cho AI để lấy dữ liệu dạng thiết kế
        prompt = """
        Hãy đóng vai một Kỹ sư Thiết kế Kiến trúc chuyên nghiệp. Vui lòng quan sát file mặt bằng này và giúp tôi rút trích thông tin.
        Nhiệm vụ: Phân tích CỰC KỲ CHI TIẾT về Cầu Thang (trục giao thông đứng) và mối quan hệ của nó với các không gian xung quanh.
        Cụ thể hãy chú ý:
        1. Vị trí Cầu thang trên mặt bằng (giữa nhà, cuối nhà, ép sát một bên tường...).
        2. Dạng cầu thang (chữ U, chữ L, thẳng 1 vế, xoắn ốc...).
        3. Hướng tiếp cận lên cầu thang từ các không gian xung quanh.
        4. Cầu thang này đóng vai trò phân chia không gian như thế nào (ví dụ: làm vùng đệm giữa Khách và Bếp).
        
        Hãy trả về CHỈ định dạng JSON với cấu trúc sau:
        {
            "heuristic_learned": "Một câu nói ngắn gọn về điều bạn học được ở bố cục Cầu thang trong bản vẽ này.",
            "spaces_found": ["Phòng A", "Cầu Thang", "Phòng B"],
            "stair_analysis": {
                "position": "Vị trí cầu thang",
                "stair_type": "Dạng cầu thang",
                "role_and_direction": "Vai trò phân chia và hướng tiếp cận"
            },
            "new_adjacency_rules": [
                {"space1": "Cầu Thang", "space2": "Phòng A", "weight": 80, "reason": "Lý do Cầu thang đặt cạnh phòng này"}
            ]
        }
        """
        
        # GỌI AI (sẽ lỗi nếu chưa có API Key hợp lệ)
        if GOOGLE_API_KEY == "YOUR_API_KEY_HERE":
            print("⚠️ LỖI: Bạn chưa điền GOOGLE_API_KEY!")
            print("Vui lòng mở file image_watcher.py lên và sửa đoạn 'YOUR_API_KEY_HERE'.")
            return
            
        print("Đang chờ AI phân tích (mất vài giây)...")
        response = model.generate_content([prompt, img])
        
        print("\n--- KẾT QUẢ AI TRẢ VỀ ---")
        print(response.text)
        print("--------------------------\n")
        
        # =====================================================================
        # 3. TIẾN HÀNH CẬP NHẬT VÀO FILE JSON
        # =====================================================================
        # 3.1 Cập nhật tên ảnh vào danh sách đã học
        db_data.setdefault("processed_images", []).append(filename)
        
        # (Tại đây AI trả về JSON string, mã code này tạm in ra, để nối trực 
        # tiếp vào database sẽ cần dùng thư viện json để trích xuất)
        
        # 3.2 Ghi đè lại file
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(db_data, f, ensure_ascii=False, indent=4)
            
        print(f"✅ Đã học xong ảnh {filename} và lưu vào {DB_FILE}!")
        
    except Exception as e:
        print(f"❌ Có lỗi xảy ra trong quá trình AI phân tích ảnh {filename}: {str(e)}")


if __name__ == "__main__":
    # Tự động tạo thư mục nếu chưa có
    if not os.path.exists(WATCH_DIR):
        os.makedirs(WATCH_DIR)
        print(f"Đã tạo thư mục theo dõi: {WATCH_DIR}")
        
    print(f"==================================================")
    print(f"🤖 BOT TỰ ĐỘNG HỌC MẶT BẰNG KIẾN TRÚC ĐANG CHẠY 🤖")
    print(f"Đang theo dõi thư mục: ./{WATCH_DIR}")
    print(f"Bạn cứ việc copy hoặc thả ảnh mới vào thư mục này nhé.")
    print(f"Nhấn Ctrl+C để dừng Tool lại.")
    print(f"==================================================")

    # Khởi tạo Watchdog để canh chừng thư mục
    event_handler = ImageHandler()
    observer = Observer()
    observer.schedule(event_handler, path=WATCH_DIR, recursive=False)
    observer.start()

    # Quét các ảnh đang có sẵn trong thư mục ngay khi bắt đầu
    print("\n[Đang quét các ảnh có sẵn trong thư mục...]")
    for filename in os.listdir(WATCH_DIR):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
            process_new_image(os.path.join(WATCH_DIR, filename))

    try:
        while True:
            time.sleep(1) # Lặp vô hạn để chương trình không bị tắt
    except KeyboardInterrupt:
        observer.stop()
        print("\nĐã tắt hệ thống theo dõi.")
    
    observer.join()
