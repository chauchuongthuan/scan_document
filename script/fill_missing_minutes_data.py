import pandas as pd


def process_and_save_missing_minutes(
    file_path, commodity_type='KC', output_path=None
):
  """Xử lý dữ liệu phút bị thiếu cho file KC hoặc RC của ngày cuối cùng,

  - KC: Phiên qua đêm từ 16:15 ngày hôm trước đến 12:29 AM ngày cuối.
  - RC: Phiên qua đêm từ 16:00 ngày hôm trước đến 12:29 AM ngày cuối.
  """
  # Đọc file CSV (vẫn hỗ trợ file Excel nếu truyền vào .xlsx)
  if str(file_path).lower().endswith('.csv'):
    df = pd.read_csv(file_path, encoding='utf-8-sig')
  else:
    df = pd.read_excel(file_path)
  df['datetime'] = pd.to_datetime(df['datetime'])

  # 1. Tự động xác định ngày cuối cùng trong file
  max_datetime = df['datetime'].max()
  last_date = max_datetime.normalize()  # 00:00:00 của ngày cuối cùng

  # 2. Xác định mốc thời gian bắt đầu và kết thúc phiên giao dịch cuối tùy theo loại hàng
  if commodity_type.upper() == 'KC':
    # KC: 16:15:00 ngày hôm trước đến 01:29:00 ngày cuối cùng
    start_time = last_date - pd.Timedelta(days=1) + pd.Timedelta(
        hours=16, minutes=15
    )
    end_time = last_date + pd.Timedelta(hours=1, minutes=29)
  elif commodity_type.upper() == 'RC':
    ########################################################################
    # RC: 16:00:00 đến 23:29:00 TRONG CÙNG NGÀY cuối cùng
    # start_time = last_date + pd.Timedelta(hours=15, minutes=0)
    ########################################################################

    # RC: 16:00:00 ngày hôm trước đến 00:29:00 ngày cuối cùng
    start_time = last_date - pd.Timedelta(days=1) + pd.Timedelta(
        hours=16, minutes=0
    )
    end_time = last_date + pd.Timedelta(hours=0, minutes=29)
  else:
    raise ValueError("Commodity type must be 'KC' or 'RC'")

  print(f'========================================')
  print(f'XỬ LÝ LOẠI HÀNG: {commodity_type.upper()}')
  print(f'Mốc phiên cuối: từ {start_time} đến {end_time}')
  print(f'========================================')

  # 3. Lọc dữ liệu phiên cuối
  session_df = df[
      (df['datetime'] >= start_time) & (df['datetime'] <= end_time)
  ].copy()

  if session_df.empty:
    print('Không tìm thấy dữ liệu trong khoảng thời gian này.')
    return df

  session_df = session_df.set_index('datetime')

  # 4. Tạo khung thời gian đầy đủ và tìm các phút bị thiếu
  full_range = pd.date_range(start=start_time, end=end_time, freq='1min')
  missing_minutes = full_range.difference(session_df.index)

  # In ra danh sách các phút cụ thể bị thiếu để bạn kiểm tra
  print(f'-> Tổng số phút bị thiếu: {len(missing_minutes)} phút')
  if len(missing_minutes) > 0:
    print('-> Danh sách các phút bị thiếu (5 phút đầu tiên):')
    for m in missing_minutes[:5]:
      print(f'   - {m}')
    if len(missing_minutes) > 5:
      print(f'   ... và {len(missing_minutes) - 5} phút khác.')

  # 5. Reindex và ffill() để điền giá trị
  session_reindexed = session_df.reindex(full_range)
  session_filled = session_reindexed.ffill()

  # Đảm bảo cột symbol không bị thiếu ở đầu phiên
  if 'symbol' in session_filled.columns:
    session_filled['symbol'] = session_filled['symbol'].bfill()

  session_filled = session_filled.reset_index().rename(
      columns={'index': 'datetime'}
  )

  # 6. Ghép lại với phần dữ liệu cũ ngoài phiên này
  df_other = df[(df['datetime'] < start_time) | (df['datetime'] > end_time)]
  df_updated = pd.concat([df_other, session_filled], ignore_index=True)
  df_updated = df_updated.sort_values('datetime').reset_index(drop=True)

  # 7. Lưu ra file Excel mới
  if output_path is None:
    base_path = file_path.rsplit('.', 1)[0]
    output_path = f'{base_path}_filled.xlsx'

  df_updated.to_excel(output_path, index=False)
  print(f'-> Đã lưu file kết quả thành công tại: {output_path}\n')

  return df_updated


if __name__ == '__main__':
  # Xử lý file KC và lưu ra file mới có chữ _filled
  process_and_save_missing_minutes(
      "D:/Download/data_KCH2027_2026_12_29_08_44.csv", commodity_type='KC'
  )

  # Nếu có file RC, bạn gọi như sau:
  process_and_save_missing_minutes("D:/Download/data_RCH2027_2026_12_29_08_44.csv", commodity_type='RC')

  arr = []