import datetime
import time
import requests
import logging
import os
import sys
import django
import time
from dotenv import load_dotenv
load_dotenv()
try:
    project_path = 'D:/PER_WORKSPACE/scan_document'
    sys.path.append(project_path) 
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coffee.settings')
    django.setup()
except Exception as e:
    # Bắt exception cụ thể để in ra lỗi chính xác hơn nếu Django thất bại
    print(f"LỖI CẤU HÌNH DJANGO: {e}. Vui lòng kiểm tra lại tên project/app và settings.")
    print(f"Script sẽ không thể tương tác với Database.")
from coffeePrice.models import Currency, ExchangeRate

log_filename = "brl_exchange_rate.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8', mode='a'),
        logging.StreamHandler()                                       
    ]
)

def get_history_brl_exchange_rate(start_from_str: str = "2025-04-22"):
    print("🚀 Bắt đầu tiến trình cào lịch sử tỷ giá BRL...")

    try:
        # 1. Khởi tạo / Đảm bảo đồng USD và BRL đã có trong DB
        usd_currency, _ = Currency.objects.get_or_create(code='USD')
        brl_currency, _ = Currency.objects.get_or_create(code='BRL')

        # 2. Thiết lập khoảng thời gian lặp
        start_date = datetime.datetime.strptime(start_from_str, "%Y-%m-%d").date()
        # today = datetime.date.today()
        today = datetime.date(2025, 4, 23)
        
        total_days = (today - start_date).days + 1
        print(f"📅 Tổng số ngày cần xử lý: {total_days} ngày (Từ {start_date} đến {today})\n")

        # Sử dụng Session để giữ kết nối HTTP, tăng tốc độ gửi request
        session = requests.Session()

        # Các biến đếm thống kê
        success_count = 0
        skip_count = 0
        error_count = 0

        current_target_date = start_date
        day_index = 1

        while current_target_date <= today:
            target_date_str = current_target_date.strftime("%Y-%m-%d")
            
            # Ngày bắt đầu (24h trước)
            yesterday_str = (current_target_date - datetime.timedelta(days=1)).strftime("%Y-%m-%d")

            if ExchangeRate.objects.filter(date=target_date_str, base_currency=usd_currency, target_currency=brl_currency).exists():
                print(f"[{day_index}/{total_days}] ⏩ {target_date_str} | Đã có dữ liệu trong DB -> Bỏ qua")
                skip_count += 1
                current_target_date += datetime.timedelta(days=1)
                day_index += 1
                continue

            url = (
                f"https://public-api.corporatefxservices.com/cc-api/currencies"
                f"?base=USD&quote=BRL&data_type=general_currency_pair"
                f"&start_date={yesterday_str}&end_date={target_date_str}"
            )

            # 4. Gọi API từng ngày với try-except riêng biệt để tránh nghẽn/treo function
            try:
                response = session.get(url, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    response_list = data.get("response", [])
                    
                    if response_list:
                        item = response_list[0]
                        buy_rate = item.get("average_ask")
                        sell_rate = item.get("average_bid")

                        # Lưu trực tiếp ngày hiện tại vào DB ngay lập tức
                        ExchangeRate.objects.update_or_create(
                            date=target_date_str,
                            base_currency=usd_currency,
                            target_currency=brl_currency,
                            defaults={
                                'buy_rate': buy_rate,
                                'sell_rate': sell_rate
                            }
                        )
                        logging.info(f"[{day_index}/{total_days}] ✅ {target_date_str} | Buy: {buy_rate} | Sell: {sell_rate}")
                        success_count += 1
                    else:
                        logging.warning(f"[{day_index}/{total_days}] ⚠️ {target_date_str} | API không trả về dữ liệu (Rỗng)")
                        error_count += 1
                else:
                    logging.error(f"[{day_index}/{total_days}] ❌ {target_date_str} | Lỗi HTTP {response.status_code}")
                    error_count += 1

            except requests.RequestException as req_err:
                logging.error(f"[{day_index}/{total_days}] ❌ {target_date_str} | Lỗi Network/Timeout: {req_err}")
                error_count += 1
            except Exception as ex:
                logging.error(f"[{day_index}/{total_days}] ❌ {target_date_str} | Lỗi xử lý: {ex}")
                error_count += 1

            # Chuyển sang ngày tiếp theo
            current_target_date += datetime.timedelta(days=1)
            day_index += 1

            # Nghỉ 0.05 giây để tránh bị phía Server API chặn IP do spam request quá nhanh
            time.sleep(0.05)

        # 5. Tổng kết
        print("\n================ TỔNG KẾT TIẾN TRÌNH ================")
        print(f"✅ Đã thêm/cập nhật thành công: {success_count} ngày")
        print(f"⏩ Đã bỏ qua (Đã tồn tại từ trước): {skip_count} ngày")
        print(f"❌ Thất bại / Lỗi data: {error_count} ngày")
        print("======================================================")

    except Exception as global_e:
        print(f"💥 Lỗi khởi tạo hệ thống: {global_e}")


if __name__ == "__main__":
    get_history_brl_exchange_rate()