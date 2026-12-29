from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.db import transaction
from django.urls import reverse
from .models import Fertilizer
import re
import csv
import datetime


# Số dạng: 1,095,000 | 1.095.000 | 1095000 | 1095000.5
NUMBER_PATTERN = re.compile(r'^\d{1,3}([,.]\d{3})+([.,]\d+)?$|^\d+([.,]\d+)?$')
# Các dòng giá phụ (Thấp/Cao) cần bỏ qua
SKIP_PREFIXES = ('thấp', 'thap', 'cao')


def parse_number(value):
    """Chuyển chuỗi giá (vd: '1,095,000' hoặc '1.095.000') thành float. Trả về None nếu không hợp lệ."""
    if value is None:
        return None
    value = str(value).strip().replace(' ', '')
    if not value or not NUMBER_PATTERN.match(value):
        return None
    # Định dạng có dấu phân cách hàng nghìn (1,095,000 hoặc 1.095.000)
    if re.match(r'^\d{1,3}([,.]\d{3})+$', value):
        return float(re.sub(r'[,.]', '', value))
    # Định dạng có phần thập phân: 1,095,000.50
    if re.match(r'^\d{1,3}(,\d{3})+\.\d+$', value):
        return float(value.replace(',', ''))
    # Định dạng có phần thập phân: 1.095.000,50
    if re.match(r'^\d{1,3}(\.\d{3})+,\d+$', value):
        return float(value.replace('.', '').replace(',', '.'))
    return float(value.replace(',', '.'))


def parse_fertilizer_text(text):
    """
    Phân tích dữ liệu text dạng:
        DAP HÀN QUỐC	BAO
        1,095,000
        Thấp: 1,070,000
        Cao: 1,120,000
    Trả về list [(type, price), ...] theo thứ tự xuất hiện.
    """
    results = []
    current_type = None

    for raw_line in (text or '').splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Bỏ qua dòng Thấp / Cao
        if line.lower().startswith(SKIP_PREFIXES) and ':' in line:
            continue

        # Dòng chỉ chứa giá -> gán cho loại phân bón hiện tại
        price = parse_number(line)
        if price is not None:
            if current_type:
                results.append((current_type, price))
                current_type = None
            continue

        # Dòng tên loại phân bón (có thể kèm đơn vị và giá, ngăn cách bằng tab)
        parts = [p.strip() for p in re.split(r'\t+', line) if p.strip()]
        type_name = parts[0]
        current_type = type_name

        # Trường hợp giá nằm cùng dòng: "DAP HÀN QUỐC	BAO	1,095,000"
        for part in parts[1:]:
            inline_price = parse_number(part)
            if inline_price is not None:
                results.append((type_name, inline_price))
                current_type = None
                break

    return results


def parse_date(date_str):
    return datetime.datetime.strptime(date_str, '%Y-%m-%d').date()


class FertilizerView:
    @login_required(login_url="login_cms")
    def list_fertilizer(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = Fertilizer.objects.all().order_by('-date', 'id')

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'fertilizer/fertilizer_list.html', context)

    @login_required(login_url="login_cms")
    def create_fertilizer(request):
        if request.method == 'POST':
            try:
                date_str = request.POST.get('date')
                if not date_str:
                    return JsonResponse({
                        'status': 'error',
                        'message': 'Vui lòng chọn ngày!'
                    }, status=400)
                input_date = parse_date(date_str)

                raw_data = request.POST.get('data', '')
                items = parse_fertilizer_text(raw_data)
                if not items:
                    return JsonResponse({
                        'status': 'error',
                        'message': 'Không đọc được dữ liệu phân bón nào từ nội dung đã nhập!'
                    }, status=400)

                created_count = 0
                updated_count = 0
                with transaction.atomic():
                    for type_name, price in items:
                        existing = Fertilizer.objects.filter(date=input_date, type=type_name).first()
                        if existing:
                            existing.price = price
                            existing.save()
                            updated_count += 1
                        else:
                            Fertilizer.objects.create(date=input_date, type=type_name, price=price)
                            created_count += 1

                message = f'Thêm thành công {created_count} dòng'
                if updated_count:
                    message += f', cập nhật {updated_count} dòng đã tồn tại'
                return JsonResponse({
                    'status': 'success',
                    'message': message + '!',
                    'redirect': reverse('list-fertilizer')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)

        return render(request, 'fertilizer/fertilizer_create.html')

    @login_required(login_url="login_cms")
    def update_fertilizer(request, pk):
        data = get_object_or_404(Fertilizer, pk=pk)
        if request.method == 'POST':
            try:
                date_str = request.POST.get('date')
                type_name = (request.POST.get('type') or '').strip()
                price_str = request.POST.get('price')

                data.date = parse_date(date_str)
                data.type = type_name
                data.price = parse_number(price_str) if price_str else None

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-fertilizer')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)

        return render(request, 'fertilizer/fertilizer_update.html', {'data': data})

    @login_required(login_url="login_cms")
    def delete_fertilizer(request, pk):
        data = get_object_or_404(Fertilizer, pk=pk)
        if request.method == 'POST':
            try:
                data.delete()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Xóa dữ liệu thành công!',
                }, status=200)
            except Exception as e:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi xóa dữ liệu: {str(e)}',
                }, status=400)
        return JsonResponse({
            'status': 'error',
            'message': 'Method not allowed',
        }, status=405)

    @login_required(login_url="login_cms")
    def export_excel_fertilizer(request):

        try:
            fertilizer_datas = Fertilizer.objects.exclude(date__isnull=True).order_by('date', 'id')

            # Danh sách type theo thứ tự xuất hiện & dữ liệu theo ngày
            types = []
            pivot = {}
            for item in fertilizer_datas:
                type_name = (item.type or '').strip()
                if not type_name:
                    continue
                if type_name not in types:
                    types.append(type_name)
                pivot.setdefault(item.date, {})[type_name] = item.price

            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"fertilizer_data_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            response.write('\ufeff')
            writer = csv.writer(response)

            # Dòng 1: Headers
            headers = ['Date'] + types
            writer.writerow(headers)

            # Dữ liệu từ dòng 2
            for date_value in sorted(pivot.keys()):
                row_values = [date_value.strftime('%d/%m/%Y') if hasattr(date_value, 'strftime') else date_value]

                prices = pivot[date_value]
                for type_name in types:
                    price = prices.get(type_name)
                    row_values.append('' if price is None else price)
                writer.writerow(row_values)
            return response

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)
