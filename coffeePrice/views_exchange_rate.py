from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Currency, Country, ExchangeRate
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse, FileResponse
import re
import os
from django.core.files.storage import default_storage
import pandas as pd
import csv
from django.utils import timezone
from django.urls import reverse
from datetime import datetime, timedelta

today = datetime.now().date()
yesterday = today - timedelta(days=1)
CURRENCIES = ['BRL', 'COP', 'IDR', 'ETB', 'HNL', 'UGX', 'INR', 'PEN', 'MXN', ]
class ExchangeRateView:
    ##################### CURRENCY #####################
    @login_required(login_url="login_cms")
    def list_currency(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = Currency.objects.all().order_by('-created_at')

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'currency/currency_list.html', context)
    @login_required(login_url="login_cms")
    def create_currency(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                code = request.POST.get('code')
                name = request.POST.get('name')

                data = Currency(
                    code=code,
                    name=name,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-currency')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/currency_create.html')

    @login_required(login_url="login_cms")
    def update_currency(request, pk):
        data = get_object_or_404(Currency, pk=pk)
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                code = request.POST.get('code')
                name = request.POST.get('name')

                data.code = code
                data.name = name

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-currency')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/currency_update.html', {'data': data})

    @login_required(login_url="login_cms")
    def delete_currency(request, pk):
        data = get_object_or_404(Currency, pk=pk)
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
    
    @login_required(login_url="login_cms")
    def import_excel_currency(request):
        if request.method == 'POST' and request.FILES.get('excel_file'):
            try:
                excel_file = request.FILES['excel_file']

                # Save the uploaded file temporarily
                temp_file_path = default_storage.save('temp/' + excel_file.name, excel_file)
                file_path = os.path.join(default_storage.location, temp_file_path)

                # Read Excel file
                if str(excel_file.name).lower().endswith('.csv'):
                    df = pd.read_csv(file_path, header=0, encoding='utf-8-sig')
                else:
                    df = pd.read_excel(
                        file_path,
                        header=0,
                        engine='openpyxl',
                        engine_kwargs={'data_only': True} 
                    )

                df.columns = df.columns.str.strip().str.title()
                expected_columns = [
                    'Code', 'Name'
                ]
                missing_columns = [col for col in expected_columns if col not in df.columns]
                if missing_columns:
                    return JsonResponse({
                        'status': 'error',
                        'message': f'Các cột thiếu trong file Excel: {", ".join(missing_columns)}'
                    }, status=400)

                imported_count = 0
                error_count = 0
                errors = []

                for index, row in df.iterrows():
                    try:
                        currency, created = Currency.objects.get_or_create(
                            code=row['Code'],
                            name=row['Name'],
                        )
                       
                        currency.save()
                        imported_count += 1

                    except Exception as e:
                        error_count += 1
                        errors.append(f"Dòng {index + 1}: {str(e)}") 

                
                os.remove(file_path)    
                
                message = f'Import thành công {imported_count} bản ghi. {error_count} bản ghi lỗi: {errors}'

                if error_count > 0 and error_count < len(df):
                    return JsonResponse({
                        'status': 'warning',
                        'message': message,
                        'imported_count': imported_count,
                        'error_count': error_count,
                        'errors': errors
                    })
                elif error_count > 0 and error_count == len(df):
                    return JsonResponse({
                        'status': 'error',
                        'message': 'Import thất bại, tất cả các bản ghi đều lỗi',
                        'imported_count': imported_count,
                        'error_count': error_count,
                        'errors': errors
                    })
                elif error_count == 0:
                    return JsonResponse({
                        'status': 'success',
                        'message': message,
                        'imported_count': imported_count,
                        'error_count': error_count,
                        'errors': errors
                })

            except Exception as e:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi import file Excel: {str(e)}'
                }, status=400)

        return JsonResponse({
            'status': 'error',
            'message': 'Phương thức không được hỗ trợ hoặc thiếu file Excel'
        }, status=405)

    ##################### COUNTRY #####################
    @login_required(login_url="login_cms")
    def list_country(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = Country.objects.all().order_by('name')

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'currency/country_list.html', context)
    @login_required(login_url="login_cms")
    def create_country(request):
        currencies = Currency.objects.all()
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                name = request.POST.get('name')
                currency_str = request.POST.get('currency')

                currency = Currency.objects.get(code=currency_str)
                data = Country(
                    name=name,
                    currency=currency,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-country')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/country_create.html', {'currencies': currencies})

    @login_required(login_url="login_cms")
    def update_country(request, pk):
        data = get_object_or_404(Country, pk=pk)
        currencies = Currency.objects.all()
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                name = request.POST.get('name')
                currency_str = request.POST.get('currency')

                currency = Currency.objects.get(code=currency_str)
                data.name = name
                data.currency = currency

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-country')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/country_update.html', {'data': data, 'currencies': currencies})

    @login_required(login_url="login_cms")
    def delete_country(request, pk):
        data = get_object_or_404(Country, pk=pk)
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
    @login_required(login_url="login_cms")
    def import_excel_country(request):
        if request.method == 'POST' and request.FILES.get('excel_file'):
            try:
                excel_file = request.FILES['excel_file']

                # Save the uploaded file temporarily
                temp_file_path = default_storage.save('temp/' + excel_file.name, excel_file)
                file_path = os.path.join(default_storage.location, temp_file_path)

                # Read Excel file
                if str(excel_file.name).lower().endswith('.csv'):
                    df = pd.read_csv(file_path, header=0, encoding='utf-8-sig')
                else:
                    df = pd.read_excel(
                        file_path,
                        header=0,
                        engine='openpyxl',
                        engine_kwargs={'data_only': True} 
                    )

                df.columns = df.columns.str.strip().str.title()
                expected_columns = [
                    'Name', 'Currency'
                ]
                missing_columns = [col for col in expected_columns if col not in df.columns]
                if missing_columns:
                    return JsonResponse({
                        'status': 'error',
                        'message': f'Các cột thiếu trong file Excel: {", ".join(missing_columns)}'
                    }, status=400)

                imported_count = 0
                error_count = 0
                errors = []

                for index, row in df.iterrows():
                    try:
                        currency = Currency.objects.get(code=row['Currency'])
                        country, created = Country.objects.get_or_create(
                            name=row['Name'],
                            currency=currency,
                        )
                       
                        country.save()
                        imported_count += 1

                    except Exception as e:
                        error_count += 1
                        errors.append(f"Dòng {index + 1}: {str(e)}") 

                
                os.remove(file_path)    
                
                message = f'Import thành công {imported_count} bản ghi. {error_count} bản ghi lỗi: {errors}'

                if error_count > 0 and error_count < len(df):
                    return JsonResponse({
                        'status': 'warning',
                        'message': message,
                        'imported_count': imported_count,
                        'error_count': error_count,
                        'errors': errors
                    })
                elif error_count > 0 and error_count == len(df):
                    return JsonResponse({
                        'status': 'error',
                        'message': 'Import thất bại, tất cả các bản ghi đều lỗi',
                        'imported_count': imported_count,
                        'error_count': error_count,
                        'errors': errors
                    })
                elif error_count == 0:
                    return JsonResponse({
                        'status': 'success',
                        'message': message,
                        'imported_count': imported_count,
                        'error_count': error_count,
                        'errors': errors
                })

            except Exception as e:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi import file Excel: {str(e)}'
                }, status=400)

        return JsonResponse({
            'status': 'error',
            'message': 'Phương thức không được hỗ trợ hoặc thiếu file Excel'
        }, status=405)

    ##################### EXCHANGE RATE #####################
    @login_required(login_url="login_cms")
    def list_exchange_rate(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        code = request.GET.get('code') or request.POST.get('code', '')
        name = request.GET.get('name') or request.POST.get('name', '')
        start_date = request.GET.get('start_date') or request.POST.get('start_date', '')
        end_date = request.GET.get('end_date') or request.POST.get('end_date', '')

        datas = ExchangeRate.objects.all().order_by('-date')

        if code:
            datas = datas.filter(target_currency__code__icontains=code)
        if name:
            datas = datas.filter(target_currency__name__icontains=name)
        if start_date:
            datas = datas.filter(date__gte=start_date)
        if end_date:
            datas = datas.filter(date__lte=end_date)

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
            'code': code,
            'name': name,
            'start_date': start_date,
            'end_date': end_date,
        }
        
        return render(request, 'currency/exchange_rate_list.html', context)

    @login_required(login_url="login_cms")
    def export_exchange_rate(request):
        try:
            name_str = request.GET.get('name') or request.POST.get('name', '')
            code_str = request.GET.get('code') or request.POST.get('code', '')
            start_date = request.GET.get('start_date', '').strip()
            end_date = request.GET.get('end_date', '').strip()

            filters = {
                'name': name_str,
                'code': code_str,
                'start_date': start_date,
                'end_date': end_date,
            }

            file_name = f"exchange_rate_{datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            file_path = export_exchange_rate_service(output_directory="media/exchange_rate", file_name_str=file_name, filters=filters)
            
            if not file_path or not os.path.exists(file_path):
                return JsonResponse({
                    "status": "error",
                    "message": "Không tìm thấy dữ liệu phù hợp với bộ lọc để xuất file Excel!"
                }, status=400)

            file_name = os.path.basename(file_path)
            response = FileResponse(
                open(file_path, 'rb'), 
                content_type='text/csv; charset=utf-8'
            )
            response['Content-Disposition'] = f'attachment; filename="{file_name}"'
            return response

        except Exception as e:
            print(f"❌ [VIEW ERROR] Lỗi tại export_exchange_rate View: {str(e)}")
            return JsonResponse({
                "status": "error", 
                "message": f"Lỗi hệ thống khi export file: {str(e)}"
            }, status=500)

def export_exchange_rate_service(output_directory: str, file_name_str: str, filters: dict = None) -> str:
    try:
        os.makedirs(output_directory, exist_ok=True)
        
        queryset = ExchangeRate.objects.all()
        
        # 1. Áp dụng các bộ lọc dữ liệu
        if filters:
            name = filters.get('name', '').strip() if filters.get('name') else ''
            code = filters.get('code', '').strip() if filters.get('code') else ''
            start_date = filters.get('start_date', '').strip() if filters.get('start_date') else ''
            end_date = filters.get('end_date', '').strip() if filters.get('end_date') else ''

            if name:
                queryset = queryset.filter(target_currency__name__icontains=name)
            if code:
                queryset = queryset.filter(target_currency__code__icontains=code)
            if start_date:
                queryset = queryset.filter(date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date__lte=end_date)
        
        if not queryset.exists():
            print(f"⚠️ [EXPORT LOG] Không tìm thấy dữ liệu phù hợp với bộ lọc: {filters}")
            return ""

        # 2. Thu thập và tổ chức dữ liệu
        raw_data = queryset.values('date', 'base_currency_id', 'target_currency_id', 'buy_rate', 'sell_rate')
        
        rate_map = {}
        target_currencies = set()
        base_currency_map = {}
        dates = set()

        for item in raw_data:
            d = item['date']
            t_curr = item['target_currency_id']
            b_curr = item['base_currency_id']
            
            dates.add(d)
            target_currencies.add(t_curr)
            base_currency_map[t_curr] = b_curr
            rate_map[(d, t_curr)] = (item['buy_rate'], item['sell_rate'])

        sorted_dates = sorted(list(dates))
        sorted_targets = sorted(list(target_currencies))

        # 3. Khởi tạo các dòng CSV
        rows = []

        # 4. Tạo Header Cột A
        row1 = ["Base Currency"]
        row2 = ["Target Currency"]
        row3 = [""]

        # 5. Ghi các cột Tiền tệ (Base Currency, Target Currency, Buy Rate, Sell Rate)
        for idx, target_code in enumerate(sorted_targets):
            base_code = base_currency_map.get(target_code, 'USD')

            # Row 1: Base Currency (ô gộp 2 cột -> ghi vào ô đầu)
            row1.extend([str(base_code), ""])

            # Row 2: Target Currency (ô gộp 2 cột -> ghi vào ô đầu)
            row2.extend([str(target_code), ""])

            # Row 3: Sub-headers (Buy Rate & Sell Rate)
            row3.extend(["Buy Rate", "Sell Rate"])

        rows.extend([row1, row2, row3])

        # 6. Ghi Ngày tháng và Giá trị tỷ giá
        for d_idx, date_val in enumerate(sorted_dates):
            date_str = date_val.strftime('%Y-%m-%d') if hasattr(date_val, 'strftime') else str(date_val)

            # Cột Ngày
            data_row = [date_str]

            # Tỷ giá từng cặp
            for t_idx, target_code in enumerate(sorted_targets):
                rates = rate_map.get((date_val, target_code), (None, None))
                buy_val = float(rates[0]) if rates[0] is not None else ""
                sell_val = float(rates[1]) if rates[1] is not None else ""
                data_row.extend([buy_val, sell_val])

            rows.append(data_row)

        # 7. Lưu file CSV
        full_path = os.path.join(output_directory, file_name_str)
        with open(full_path, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerows(rows)
        print(f"✅ [EXPORT LOG] Đã tạo thành công file Excel: {full_path}")
        return full_path

    except Exception as e:
        print(f"❌ [EXPORT ERROR] Lỗi trong quá trình export Excel: {str(e)}")
        return ""