import json
import pandas as pd

def convert_json_array_to_excel(json_path: str, excel_path: str, column_mapping: dict = None, sheet_name: str = "Sheet1"):
    """
    Chuyển đổi file JSON (array) sang file Excel và cho phép đổi tên cột linh hoạt.

    :param json_path: Đường dẫn tới file JSON đầu vào
    :param excel_path: Đường dẫn lưu file Excel đầu ra
    :param column_mapping: Dict chứa quy tắc đổi tên {'tên_cột_cũ': 'tên_cột_mới'}
    :param sheet_name: Tên sheet trong file Excel (mặc định: Sheet1)
    """
    # 1. Đọc file JSON
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 2. Tạo Pandas DataFrame từ array JSON
    df = pd.DataFrame(data)

    # 3. Đổi tên cột nếu có truyền column_mapping
    if column_mapping:
        df = df.rename(columns=column_mapping)

    # 4. Xuất ra file Excel
    df.to_excel(excel_path, index=False, sheet_name=sheet_name)
    print(f"Đã xuất file Excel thành công: {excel_path}")

# ==========================================
# VÍ DỤ SỬ DỤNG
# ==========================================

# Khai báo quy tắc đổi tên cột bạn muốn
my_columns = {
    "time-tag": "time-tag",
    "predicted_ssn": "predicted_ssn",
    "high25_ssn": "high25_ssn",
    "high_ssn": "high_ssn",
    "high75_ssn": "high75_ssn",
    "low25_ssn": "low25_ssn",
    "low_ssn": "low_ssn",
    "low75_ssn": "low75_ssn",
    "predicted_f10.7": "predicted_f10.7",
    "high25_f10.7": "high25_f10.7",
    "high_f10.7": "high_f10.7",
    "high75_f10.7": "high75_f10.7",
    "low25_f10.7": "low25_f10.7",
    "low_f10.7": "low_f10.7",
    "low75_f10.7": "low75_f10.7"
  }

# Gọi hàm
convert_json_array_to_excel(
    json_path="D:/Download/predicted-solar-cycle.json",
    excel_path="D:/Download/predicted-solar-cycle.xlsx",
    column_mapping=my_columns
)