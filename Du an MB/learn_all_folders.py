import os
import time
import json
import google.generativeai as genai
import PIL.Image

GOOGLE_API_KEY = "AIzaSyA5kIE6On4mxUOouUcwWPIrM_ycucWFQ2I"
genai.configure(api_key=GOOGLE_API_KEY)

DB_FILE = "architectural_knowledge_base.json"
BASE_DIR = r"MB tham khao Anti"

prompts = {
    "Cau thang": """
        Nhiệm vụ: Phân tích CỰC KỲ CHI TIẾT về Cầu Thang (trục giao thông đứng) và mối quan hệ của nó với các không gian xung quanh.
        Cụ thể hãy chú ý: Dạng cầu thang, Hướng tiếp cận, Vị trí cầu thang trên mặt bằng, Nơi đặt chiếu nghỉ.
        Trả về JSON với cấu trúc: {"heuristic_learned": "...", "stair_analysis": {"position": "...", "stair_type": "...", "role_and_direction": "..."}}
    """,
    "Mat bang": """
        Nhiệm vụ: Phân tích bố trí công năng tổng thể của mặt bằng.
        Cụ thể hãy chú ý: Các cụm không gian (động/tĩnh), sự phân luồng giao thông (hành lang, lối đi chính), tỷ lệ kích thước phòng, vị trí giếng trời.
        Trả về JSON với cấu trúc: {"heuristic_learned": "...", "layout_analysis": {"zoning": "...", "circulation": "...", "focal_points": "..."}}
    """,
    "phong ngu": """
        Nhiệm vụ: Phân tích cách bố trí phòng ngủ khi diện tích phòng RỘNG.
        Cụ thể hãy chú ý: Vị trí giường ngủ so với cửa sổ và hướng đi lại, cách tổ chức các khu phụ trợ (phòng thay đồ walk-in closet, bàn trang điểm, góc làm việc ghế sofa thư giãn), vệ sinh khép kín.
        Trả về JSON với cấu trúc: {"heuristic_learned": "...", "bedroom_analysis": {"bed_placement": "...", "sub_zones": "...", "flow": "..."}}
    """,
    "phong ve sinh": """
        Nhiệm vụ: Phân tích cách bố trí nhà vệ sinh (phòng tắm).
        Cụ thể hãy chú ý: Sự tách biệt giữa khu mặt ướt (sen tắm/bồn tắm) và khu khô (lavabo, bồn cầu), sự tối ưu khi đặt hộp Gen (hộp kỹ thuật), cửa thông gió và ánh sáng.
        Trả về JSON với cấu trúc: {"heuristic_learned": "...", "bathroom_analysis": {"wet_dry_separation": "...", "ventilation": "...", "plumbing_shaft": "..."}}
    """
}

def process_folders():
    if not os.path.exists(DB_FILE):
        db_data = {"processed_images": []}
    else:
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            db_data = json.load(f)

    model = genai.GenerativeModel('gemini-1.5-pro')

    print("=========================================================")
    print("🤖 ĐANG BẮT ĐẦU ĐỌC VÀ HỌC TỪ CÁC THƯ MỤC CỦA BẠN 🤖")
    print(f"Đường dẫn gốc: {BASE_DIR}")
    print("=========================================================")

    for folder_name, prompt_text in prompts.items():
        folder_path = os.path.join(BASE_DIR, folder_name)
        if not os.path.exists(folder_path):
            print(f"[*] CẢNH BÁO: Không tìm thấy thư mục {folder_name} tại {folder_path}")
            continue
        
        files_in_dir = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
        print(f"\n--- ĐANG HỌC TỪ THƯ MỤC: {folder_name} (Tìm thấy {len(files_in_dir)} ảnh) ---")
        
        for filename in files_in_dir:
            image_path = os.path.join(folder_path, filename)
            unique_name = f"{folder_name}/{filename}"
            
            if unique_name in db_data.get("processed_images", []):
                print(f"✅ Ảnh {unique_name} đã học qua, tiến hành bỏ qua.")
                continue

            print(f"⏳ Đang phân tích bức ảnh: {unique_name} ...")
            img = PIL.Image.open(image_path)
            
            final_prompt = f"Hãy đóng vai chuyên gia Kiến trúc sửa chữa nhà. Quan sát file bản vẽ mặt bằng này.\n{prompt_text}\nHãy trả về kết quả 100% bằng chuỗi mã JSON, không bọc trong ```json hay ghi thêm lời giới thiệu. Định dạng phải chuẩn."
            
            try:
                response = model.generate_content([final_prompt, img])
                print(f"💡 AI Học được từ {filename} ({folder_name}):")
                print(response.text)
                
                db_data.setdefault("processed_images", []).append(unique_name)
                
                # Trích xuất kiến thức Heuristic để chèn thẳng vào database
                try:
                    text_json = response.text.replace('```json', '').replace('```', '').strip()
                    parsed = json.loads(text_json)
                    if "heuristic_learned" in parsed:
                        new_rule = {
                            "rule_name": f"Học từ Folder [{folder_name}] - file {filename}",
                            "condition": f"Phân loại hình thái tập trung: {folder_name}",
                            "action": parsed["heuristic_learned"]
                        }
                        # Đưa vào list soft constraints
                        db_data.setdefault("soft_constraints_and_heuristics", []).append(new_rule)
                except Exception as ex:
                    print(f"⚠️ Không trích xuất được JSON Heuristic (do format trả về), vẫn ghi nhận đã đọc. {ex}")
                
                # Save ngay khi đọc xong mỗi ảnh
                with open(DB_FILE, 'w', encoding='utf-8') as f:
                    json.dump(db_data, f, ensure_ascii=False, indent=4)
                    
                time.sleep(3) # Tránh bị dính giới hạn API (rate limit) của Google
            except Exception as e:
                print(f"❌ Lỗi AI khi từ tải ảnh {filename}: {e}")

    print("\n=========================================================")
    print("✨ ĐÃ HỌC XONG TOÀN BỘ CÁC BỨC ẢNH VÀ CẬP NHẬT DATABASE ✨")
    print("=========================================================")

if __name__ == "__main__":
    process_folders()
