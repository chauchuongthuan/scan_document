# Thêm các import này ở đầu file views.py
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.conf import settings # Import settings
import numpy as np
import os
from sentence_transformers import SentenceTransformer
from django.shortcuts import render, get_object_or_404
from datetime import datetime, timedelta
import requests
import pandas as pd
import json
from .models import IceRCStockData, IceKCStockData
from .kc_stock_xls_parser import parse_kc_stock_file
import csv
from django.core.paginator import Paginator

class KCDataStockJsonToExcel(View):
    def post(request):
        ice_kc_stock_datas = IceKCStockData.objects.all().order_by('date')
        if request.method == 'POST':
            try:
                timestamp = datetime.now().strftime('%Y_%m_%d_%H_%M')
                output_file = f"ice_kc_stock_data_export_{timestamp}.csv"
                output_path = os.path.join(settings.MEDIA_ROOT, 'ice_kc_stock_data_export', output_file)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                df = pd.DataFrame(list(ice_kc_stock_datas.values('date', 'bags', 'tons', 'transition', 'passed', 'failed', 'pending')))
                
                # 3. Lưu DataFrame vào file CSV
                df.to_csv(output_path, index=False, encoding='utf-8-sig') # index=False để không ghi số thứ tự hàng vào file

                print(f"✅ Chuyển đổi thành công! Dữ liệu đã được lưu vào: {output_file}")

                return JsonResponse({
                        "status": "success",
                        "message": "Lấy dữ liệu thành công!",
                        "result": f"/media/ice_kc_stock_data_export/{output_file}"
                    }, status=200)
            except Exception as e:
                return JsonResponse({
                    "status": "error",
                    "message": f"Lấy dữ liệu thất bại: {str(e)}"
                }, status=400)
        
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 25)
        
        formatted_data = []
        for item in reversed(ice_kc_stock_datas):
            formatted_data.append({
                'date': item.date,
                'bags': item.bags, 
                'tons': item.tons,
                'transition': item.transition,
                'passed': item.passed,
                'failed': item.failed,
                'pending': item.pending,
            })
            
        last_data = formatted_data[0] if formatted_data else None
        pre_last_data = formatted_data[1] if len(formatted_data) > 1 else None
        paginator = Paginator(formatted_data, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        change = float(last_data['bags']) - float(pre_last_data['bags']) if last_data and pre_last_data else 0
        return render(request, 'market-agent/get-kc-stock-data.html', {
            'datas': page_obj, 
            'per_page_options': per_page_options, 
            'per_page': int(per_page),
            'last_data': last_data,
            'pre_last_data': pre_last_data,
            'change': change
        })

    def create(request):
        if request.method == 'POST':
            try: 
                date = request.POST.get('date', None)
                bags = request.POST.get('bags', None)
                transition = request.POST.get('transition', None)
                passed = request.POST.get('passed', None)
                failed = request.POST.get('failed', None)
                pending = request.POST.get('pending', None)
                tons = float(bags) * 60 / 1000
                if date and bags:
                    IceKCStockData.objects.create(date=date, bags=bags, tons=tons, transition=transition, passed=passed, failed=failed, pending=pending)
                    return JsonResponse({
                        "status": "success",
                        "message": "Tạo dữ liệu thành công!",
                        "redirect": "export-kc-stock-data"
                    }, status=200)
            except Exception as e:
                return JsonResponse({
                    "status": "error",
                    "message": f"Tạo dữ liệu thất bại: {str(e)}"
                }, status=400)
        return render(request, 'market-agent/create-kc-stock-data.html')

    def import_kc_stock_data(request):
        if request.method == 'POST':
            try:
                file = request.FILES.get('excel_file', None)
                if file:
                    if str(file.name).lower().endswith('.csv'):
                        df = pd.read_csv(file, encoding='utf-8-sig')
                    else:
                        df = pd.read_excel(file)
                    print(df)
                    for index, row in df.iterrows():
                        IceKCStockData.objects.create(date=row['date'], bags=row['bags'], tons=row['tons'], transition=row['transition'], passed=row['passed'], failed=row['failed'], pending=row['pending'])
                    
            except Exception as e:
                return JsonResponse({
                    "status": "error",
                    "message": f"Nhập dữ liệu thất bại: {str(e)}"
                }, status=400)
        return JsonResponse({
            "status": "success",
            "message": "Nhập dữ liệu thành công!",
            "redirect": "export-kc-stock-data"
        }, status=200)
    def import_kc_stock_from_folder(request):
        """Đọc toàn bộ file .xls/.xlsx trong media/kc_local_uploads và lưu vào IceKCStockData.
        Ngày đã tồn tại thì cập nhật dữ liệu."""
        if request.method != 'POST':
            return JsonResponse({"status": "error", "message": "Method không hợp lệ"}, status=405)

        folder = os.path.join(settings.MEDIA_ROOT, 'kc_local_uploads')
        if not os.path.isdir(folder):
            return JsonResponse({"status": "error", "message": f"Không tìm thấy thư mục {folder}"}, status=400)

        files = sorted(
            f for f in os.listdir(folder)
            if f.lower().endswith(('.xls', '.xlsx')) and not f.startswith('~$')
        )
        if not files:
            return JsonResponse({"status": "warning", "message": "Không có file .xls/.xlsx nào trong thư mục"}, status=200)

        created_count = 0
        updated_count = 0
        errors = []
        for file_name in files:
            try:
                parsed = parse_kc_stock_file(os.path.join(folder, file_name))
                bags = parsed['bags']
                _, created = IceKCStockData.objects.update_or_create(
                    date=parsed['date'],
                    defaults={
                        'bags': bags,
                        'tons': bags * 60 / 1000 if bags is not None else None,
                        'transition': parsed['transition'],
                        'passed': parsed['passed'],
                        'failed': parsed['failed'],
                        'pending': parsed['pending'],
                    }
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1
            except Exception as e:
                errors.append(f"{file_name}: {str(e)}")

        message = f"Đã đọc {len(files)} file: thêm mới {created_count}, cập nhật {updated_count}"
        if errors:
            message += f", lỗi {len(errors)}"
            print("Import KC stock errors:", errors)
        return JsonResponse({
            "status": "warning" if errors else "success",
            "message": message,
            "errors": errors,
        }, status=200)

    def delete(request):
        print("Delete KC Stock Data")
        data = json.loads(request.body)
        date = data.get('date', None)
        data = get_object_or_404(IceKCStockData, date=date)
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

class RCDataStockView(View):
    def post(request):
        if request.method == 'POST':
            try:
                EXPORT_DIR = os.path.join(settings.MEDIA_ROOT, 'ice_rc_stock_data_export')

                start_date = request.POST.get('start_date', None)
                end_date = request.POST.get('end_date', None)
                
                if start_date and end_date:
                    ice_rc_stock_datas = IceRCStockData.objects.filter(date__range=(start_date, end_date)).order_by('date')
                else:
                    ice_rc_stock_datas = IceRCStockData.objects.all().order_by('date')
                
                data = []
                
                for ice_rc_stock_data in ice_rc_stock_datas:
                    # Định dạng date: DateField của Django là datetime.date object
                    date_formatted = ice_rc_stock_data.date.strftime('%m/%d/%Y') if ice_rc_stock_data.date else ""
                    
                    # Xử lý trường hợp lots_with_val_cert là None (NULL)
                    lots_with_val_cert_value = str(ice_rc_stock_data.lots_with_val_cert) if ice_rc_stock_data.lots_with_val_cert is not None else ''
                    lots_non_tend_value = str(ice_rc_stock_data.lots_non_tend) if ice_rc_stock_data.lots_non_tend is not None else ''
                    lots_suspended_value = str(ice_rc_stock_data.lots_suspended) if ice_rc_stock_data.lots_suspended is not None else ''

                    data.append({
                        'date': date_formatted,
                        'lots_with_val_cert': lots_with_val_cert_value,
                        'lots_non_tend': lots_non_tend_value,
                        'lots_suspended': lots_suspended_value
                    })
                
                df = pd.DataFrame(data)
                
                # 2. Định nghĩa tên file và đường dẫn cục bộ
                timestamp = datetime.now().strftime('%Y_%m_%d_%H_%M')
                output_file = f"ice_rc_stock_data_export_{timestamp}.csv"
                output_path = os.path.join(settings.MEDIA_ROOT, 'ice_rc_stock_data_export', output_file)
                # 3. Tạo CSV file cục bộ
                with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    
                    # Dòng 1 và dòng 2: Tiêu đề "SCHEDULE"
                    writer.writerow(['SCHEDULE'])
                    writer.writerow([])
                    
                    # Dòng 3: Headers
                    headers = ['DATE', 'LOTS WITH VAL CERT', 'LOTS NON TEND', 'LOTS SUSPENDED']
                    writer.writerow(headers)
                    
                    # Ghi dữ liệu
                    if not df.empty:
                        for row_data in df.itertuples():
                            # ngày, lots_with_val_cert, lots_non_tend, lots_suspended (cột 1-4)
                            writer.writerow([row_data[1], row_data[2], row_data[3], row_data[4]])
                                
                return JsonResponse({
                    'status': 'success',
                    'message': 'Export dữ liệu thành công.',
                    'result': f"/media/ice_rc_stock_data_export/{output_file}", # Đường dẫn cục bộ trên server
                }, status=200)
            except Exception as e:
                return JsonResponse({
                    "status": "error",
                    "message": f"Lấy dữ liệu thất bại: {str(e)}"
                }, status=400)
        per_page_options = [10, 25, 50, 100]

        per_page = request.GET.get('per_page', 25)
        datas = IceRCStockData.objects.all().order_by('-date')
        last_data = datas.first()
        pre_last_data = datas[1] if len(datas) > 1 else None
        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        today = datetime.now().date()
        change = int(last_data.lots_with_val_cert) - int(pre_last_data.lots_with_val_cert)
        return render(request, 'market-agent/get-rc-stock-data.html', {'datas': page_obj, 'per_page_options': per_page_options, 'per_page': int(per_page), 'today': today, 'last_data': last_data, 'pre_last_data': pre_last_data, 'change': change})
