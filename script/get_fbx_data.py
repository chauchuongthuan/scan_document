import json
import os
import pandas as pd


def create_excel_from_fbx_json(json_input, output_file="data_fbx.xlsx"):
  """Tạo file Excel từ dữ liệu JSON Freightos Baltic Index (FBX)."""
  # 1. Xử lý đầu vào (File path, JSON string hoặc Dictionary)
  if isinstance(json_input, str):
    if json_input.endswith(".json"):
      with open(json_input, "r", encoding="utf-8") as f:
        data = json.load(f)
    else:
      data = json.loads(json_input)
  elif isinstance(json_input, dict):
    data = json_input
  else:
    raise ValueError(
        "Đầu vào phải là đường dẫn file JSON, chuỗi JSON hoặc dict."
    )

  # 2. Lấy danh sách data từ field 'indexPoints'
  index_points = data.get("indexPoints", [])

  # 3. Chuyển đổi thành DataFrame với 3 cột: ticker, indexDate, value
  if index_points:
    df_input = pd.DataFrame(index_points)[["ticker", "indexDate", "value"]]
  else:
    df_input = pd.DataFrame(columns=["ticker", "indexDate", "value"])

  # Check nếu indexDate đã tồn tại trong file output thì giữ nguyên, chỉ thêm ngày chưa có
  if os.path.exists(output_file):
    df_existing = pd.read_excel(output_file)

    df_existing["indexDate"] = df_existing["indexDate"].astype(str)
    df_input["indexDate"] = df_input["indexDate"].astype(str)

    existing_index_dates = set(df_existing["indexDate"].tolist())
    df_new = df_input[~df_input["indexDate"].isin(existing_index_dates)]

    df = pd.concat([df_existing, df_new], ignore_index=True)
  else:
    df = df_input

  # 4. Ghi ra file Excel bằng pandas & openpyxl
  with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="FBX Index Points", index=False)

    workbook = writer.book
    worksheet = writer.sheets["FBX Index Points"]

    for col in worksheet.columns:
      max_len = max(len(str(cell.value or "")) for cell in col)
      col_letter = col[0].column_letter
      worksheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

  print(f"Đã xuất file Excel thành công: {output_file}")


def merge_fbx_excel_files(excel_files, output_file="combined_fbx_all.xlsx"):
  """Gộp tất cả các file Excel FBX thành 1 file tổng hợp duy nhất.

  - Cột đầu tiên là indexDate.
  - Các cột tiếp theo tương ứng từng mã (FBX, FBX01, FBX02,...).
  - Ngày nào không có dữ liệu sẽ để ô trống.
  """
  all_dfs = []

  # 1. Đọc tất cả các file Excel lẻ
  for file_path in excel_files:
    if os.path.exists(file_path):
      df = pd.read_excel(file_path)
      df["indexDate"] = df["indexDate"].astype(str)
      all_dfs.append(df)
    else:
      print(f"Cảnh báo: Không tìm thấy file {file_path}")

  if not all_dfs:
    print("Không có dữ liệu để gộp!")
    return

  # 2. Gộp tất cả DataFrames lại
  combined_df = pd.concat(all_dfs, ignore_index=True)

  # 3. Chuyển đổi thành dạng Pivot Table (xoay ngang dữ liệu)
  pivot_df = combined_df.pivot_table(
      index="indexDate", columns="ticker", values="value", aggfunc="first"
  ).reset_index()

  # Sắp xếp lại danh sách ngày tăng dần (từ cũ đến mới)
  pivot_df = pivot_df.sort_values(by="indexDate").reset_index(drop=True)

  # Bỏ tên index của cột để header gọn đẹp
  pivot_df.columns.name = None

  # 4. Sắp xếp thứ tự các cột theo danh sách xuất hiện trong input
  # Lấy danh sách ticker thực tế có trong dữ liệu
  existing_tickers = [c for c in pivot_df.columns if c != "indexDate"]
  pivot_df = pivot_df[["indexDate"] + existing_tickers]

  # 5. Ghi ra file Excel tổng hợp
  with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    pivot_df.to_excel(writer, sheet_name="FBX Combined", index=False)

    worksheet = writer.sheets["FBX Combined"]

    # Tự động căn chỉnh độ rộng cột
    for col in worksheet.columns:
      max_len = max(len(str(cell.value or "")) for cell in col)
      col_letter = col[0].column_letter
      worksheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

  print(
      f"====> ĐÃ TẠO FILE GỘP TỔNG HỢP THÀNH CÔNG: {output_file} (Tổng"
      f" {len(pivot_df)} ngày dữ liệu)"
  )

files = [
    "data_fbx",
    "data_fbx01",
    "data_fbx02",
    "data_fbx03",
    "data_fbx04",
    "data_fbx11",
    "data_fbx12",
    "data_fbx13",
    "data_fbx14",
    "data_fbx21",
    "data_fbx22",
    "data_fbx24",
    "data_fbx26",
]

generated_excel_files = []

# Bước 1: Tạo/cập nhật từng file Excel lẻ từ JSON
for name in files:
  json_path = f"D:/PER_WORKSPACE/scan_document/media/data_fbx/{name}.json"
  excel_path = f"D:/Download/{name}.xlsx"

  create_excel_from_fbx_json(json_path, excel_path)
  generated_excel_files.append(excel_path)

# Bước 2: Gộp tất cả các file Excel vừa tạo thành 1 file duy nhất
merged_output_path = "D:/Download/data_fbx_combined_all.xlsx"
merge_fbx_excel_files(generated_excel_files, merged_output_path)