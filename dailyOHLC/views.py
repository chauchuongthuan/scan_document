from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from django.urls import reverse
from django.utils.text import slugify

from .models import OHLCDataKCDaily, OHLCDataRCDaily, OHLCDataKCKDaily, OHLCDataRCKDaily, OHLCDataKCNDaily, OHLCDataRCNDaily, OHLCDataKCUDaily, OHLCDataRCUDaily, OHLCDataKCZDaily, OHLCDataRCFDaily, OHLCDataRCXDaily, ImpliedVolatility
from django.utils import timezone
import os
from django.core.files.storage import default_storage
from django.contrib.auth.decorators import login_required
import pandas as pd
import json
import csv
from django.utils import timezone
import datetime
import io
import re
from coffee.helpers import calculate_and_set_stdev
class OHLCDataKCDailyView:
    @login_required(login_url="login_cms")
    def list_data_kc(request):
        per_page_options = [10, 25, 50, 100]

        per_page = request.GET.get('per_page', 50)

        daily_datas = OHLCDataKCDaily.objects.all().order_by('-timestamp')
        
        for data in daily_datas:
            data.volatility_open = data.volatility_open * 100
            data.volatility_high = data.volatility_high * 100
            data.volatility_low = data.volatility_low * 100
            data.volatility_close = data.volatility_close * 100
            data.stdev_vol_open_20_days = data.stdev_vol_open_20_days * 100 if data.stdev_vol_open_20_days is not None else None
            data.stdev_vol_high_20_days = data.stdev_vol_high_20_days * 100 if data.stdev_vol_high_20_days is not None else None
            data.stdev_vol_low_20_days = data.stdev_vol_low_20_days * 100 if data.stdev_vol_low_20_days is not None else None
            data.stdev_vol_close_20_days = data.stdev_vol_close_20_days * 100 if data.stdev_vol_close_20_days is not None else None
        
        paginator = Paginator(daily_datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'daily_datas/kc_list.html', {'daily_datas': page_obj, 'per_page_options': per_page_options, 'per_page': int(per_page),})
    
    @login_required(login_url="login_cms")
    def create_data_kc(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                timestamp_str = request.POST.get('timestamp')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(timestamp_str, '%Y-%m-%d'))
                open = float(request.POST.get('open'))
                high = float(request.POST.get('high'))
                low = float(request.POST.get('low'))
                close = float(request.POST.get('close'))
                
                # 2. Lấy bản ghi có timestamp lớn nhất nhưng PHẢI NHỎ HƠN ngày đang nhập
                kc_daily_most_recent_date = OHLCDataKCDaily.objects.filter(
                    timestamp__lt=input_date
                ).order_by('-timestamp').first()
                if not kc_daily_most_recent_date:
                    return JsonResponse({'error': 'No previous data found'}, status=400)
                volatility_open = (open / kc_daily_most_recent_date.open) - 1
                volatility_high = (high / kc_daily_most_recent_date.high) - 1
                volatility_low = (low / kc_daily_most_recent_date.low) - 1
                volatility_close = (close / kc_daily_most_recent_date.close) - 1
                kc_daily = OHLCDataKCDaily(
                    timestamp=input_date,
                    open=open,
                    high=high,
                    low=low,
                    close=close,
                    volatility_open=volatility_open,
                    volatility_high=volatility_high,
                    volatility_low=volatility_low,
                    volatility_close=volatility_close,
                )
                calculate_and_set_stdev(kc_daily)
                kc_daily.save()
                
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('daily-ohlc-kc-list')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'daily_datas/kc_create.html')
    
    @login_required(login_url="login_cms")
    def import_excel_kc(request):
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
                    'Date', 'Open', 'High', 'Low', 'Close', 
                    'Volatility Open', 'Volatility High', 'Volatility Low', 'Volatility Close'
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
                        # 1. Tạo instance nhưng chưa save ngay để tính toán
                        kc_daily, created = OHLCDataKCDaily.objects.get_or_create(
                            timestamp=row['Date']
                        )
                        
                        kc_daily.open = row['Open']
                        kc_daily.high = row['High']
                        kc_daily.low = row['Low']
                        kc_daily.close = row['Close']
                        kc_daily.volatility_open = row['Volatility Open']
                        kc_daily.volatility_high = row['Volatility High']
                        kc_daily.volatility_low = row['Volatility Low']
                        kc_daily.volatility_close = row['Volatility Close']

                        # 2. Gọi hàm tính toán STDEV
                        calculate_and_set_stdev(kc_daily)

                        # 3. Lưu vào database
                        kc_daily.save()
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

    @login_required(login_url="login_cms")
    def export_excel(request):
        try:
            kc_daily_datas = OHLCDataKCDaily.objects.all().order_by('timestamp')
            target_timezone = timezone.get_current_timezone()
            data = []
            for kc_daily_data in kc_daily_datas:
                # Format date fields to dd/mm/yyyy
                def format_date(date_field):
                    if not date_field:
                        return ""
                    
                    # Nếu là datetime (có giờ phút giây)
                    if isinstance(date_field, datetime.datetime):
                        # Kiểm tra xem datetime đã có thông tin timezone (aware) chưa
                        if timezone.is_aware(date_field):
                            # Chuyển đổi chính xác sang GMT+7 trước khi format
                            date_field = timezone.localtime(date_field, target_timezone)
                        return date_field.strftime('%d/%m/%Y')
                    
                    # Nếu chỉ là object date thuần túy (không có giờ)
                    elif isinstance(date_field, datetime.date):
                        return date_field.strftime('%d/%m/%Y')
                    
                    # Nếu là string, ép kiểu và parse thử
                    try:
                        parsed_date = datetime.datetime.strptime(str(date_field), '%Y-%m-%d')
                        return parsed_date.strftime('%d/%m/%Y')
                    except ValueError:
                        return str(date_field)
                
                data.append({
                    'Date': format_date(kc_daily_data.timestamp),
                    'Open': kc_daily_data.open,
                    'High': kc_daily_data.high,
                    'Low': kc_daily_data.low,
                    'Close': kc_daily_data.close,
                    'Volatility open': kc_daily_data.volatility_open,
                    'Volatility high': kc_daily_data.volatility_high,
                    'Volatility low': kc_daily_data.volatility_low,
                    'Volatility close': kc_daily_data.volatility_close,
                    'STDEV open': kc_daily_data.stdev_vol_open_20_days if kc_daily_data.stdev_vol_open_20_days is not None else '',
                    'STDEV high': kc_daily_data.stdev_vol_high_20_days if kc_daily_data.stdev_vol_high_20_days is not None else '',
                    'STDEV low': kc_daily_data.stdev_vol_low_20_days if kc_daily_data.stdev_vol_low_20_days is not None else '',
                    'STDEV close': kc_daily_data.stdev_vol_close_20_days if kc_daily_data.stdev_vol_close_20_days is not None else ''
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"daily_ohlc_kch_export_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file (UTF-8 BOM để Excel hiển thị đúng)
            response.write('\ufeff')
            writer = csv.writer(response)
            
            # Headers
            headers = [
                'Date', 'Open', 'High', 'Low', 'Close', 
                'Volatility open', 'Volatility high', 'Volatility low', 'Volatility close',
                'STDEV open', 'STDEV high', 'STDEV low', 'STDEV close'
            ]
            writer.writerow(headers)
            
            # Ghi dữ liệu từ DataFrame
            if not df.empty:
                for row_data in df.itertuples(index=False):
                    writer.writerow(row_data)
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)
    @login_required(login_url="login_cms")
    def delete_data_kc(request, pk):
        data = get_object_or_404(OHLCDataKCDaily, pk=pk)
        if request.method == 'POST':
            try:    
                data.delete()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Xóa dữ liệu KC thành công!',
                }, status=200)
            except Exception as e:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi xóa dữ liệu KC: {str(e)}',
                }, status=400)

class OHLCDataRCDailyView:
    @login_required(login_url="login_cms")
    def list_data_rc(request):
        per_page_options = [10, 25, 50, 100]

        per_page = request.GET.get('per_page', 50)

        daily_datas = OHLCDataRCDaily.objects.all().order_by('-timestamp')
        
        for data in daily_datas:
            data.volatility_open = data.volatility_open * 100
            data.volatility_high = data.volatility_high * 100
            data.volatility_low = data.volatility_low * 100
            data.volatility_close = data.volatility_close * 100
            data.stdev_vol_open_20_days = data.stdev_vol_open_20_days * 100 if data.stdev_vol_open_20_days is not None else None
            data.stdev_vol_high_20_days = data.stdev_vol_high_20_days * 100 if data.stdev_vol_high_20_days is not None else None
            data.stdev_vol_low_20_days = data.stdev_vol_low_20_days * 100 if data.stdev_vol_low_20_days is not None else None
            data.stdev_vol_close_20_days = data.stdev_vol_close_20_days * 100 if data.stdev_vol_close_20_days is not None else None
        
        paginator = Paginator(daily_datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'daily_datas/rc_list.html', {'daily_datas': page_obj, 'per_page_options': per_page_options, 'per_page': int(per_page),})
    
    @login_required(login_url="login_cms")
    def create_data_rc(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                timestamp_str = request.POST.get('timestamp')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(timestamp_str, '%Y-%m-%d'))
                open = float(request.POST.get('open'))
                high = float(request.POST.get('high'))
                low = float(request.POST.get('low'))
                close = float(request.POST.get('close'))
                
                # 2. Lấy bản ghi có timestamp lớn nhất nhưng PHẢI NHỎ HƠN ngày đang nhập
                rc_daily_most_recent_date = OHLCDataRCDaily.objects.filter(
                    timestamp__lt=input_date
                ).order_by('-timestamp').first()
                if not rc_daily_most_recent_date:
                    return JsonResponse({'error': 'No previous data found'}, status=400)
                volatility_open = (open / rc_daily_most_recent_date.open) - 1
                volatility_high = (high / rc_daily_most_recent_date.high) - 1
                volatility_low = (low / rc_daily_most_recent_date.low) - 1
                volatility_close = (close / rc_daily_most_recent_date.close) - 1
                rc_daily = OHLCDataRCDaily(
                    timestamp=input_date,
                    open=open,
                    high=high,
                    low=low,
                    close=close,
                    volatility_open=volatility_open,
                    volatility_high=volatility_high,
                    volatility_low=volatility_low,
                    volatility_close=volatility_close,
                )
                calculate_and_set_stdev(rc_daily)
                rc_daily.save()
                
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('daily-ohlc-rc-list')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'daily_datas/rc_create.html')
    
    @login_required(login_url="login_cms")
    def import_excel_rc(request):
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
                    'Date', 'Open', 'High', 'Low', 'Close', 
                    'Volatility Open', 'Volatility High', 'Volatility Low', 'Volatility Close'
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
                        # 1. Tạo instance nhưng chưa save ngay để tính toán
                        rc_daily, created = OHLCDataRCDaily.objects.get_or_create(
                            timestamp=row['Date']
                        )
                        
                        rc_daily.open = row['Open']
                        rc_daily.high = row['High']
                        rc_daily.low = row['Low']
                        rc_daily.close = row['Close']
                        rc_daily.volatility_open = row['Volatility Open']
                        rc_daily.volatility_high = row['Volatility High']
                        rc_daily.volatility_low = row['Volatility Low']
                        rc_daily.volatility_close = row['Volatility Close']

                        # 2. Gọi hàm tính toán STDEV
                        calculate_and_set_stdev(rc_daily)

                        # 3. Lưu vào database
                        rc_daily.save()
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

    @login_required(login_url="login_cms")
    def export_excel(request):
        try:
            rc_daily_datas = OHLCDataRCDaily.objects.all().order_by('timestamp')
            target_timezone = timezone.get_current_timezone()
            data = []
            for rc_daily_data in rc_daily_datas:
                # Format date fields to dd/mm/yyyy
                def format_date(date_field):
                    if not date_field:
                        return ""
                    
                    # Nếu là datetime (có giờ phút giây)
                    if isinstance(date_field, datetime.datetime):
                        # Kiểm tra xem datetime đã có thông tin timezone (aware) chưa
                        if timezone.is_aware(date_field):
                            # Chuyển đổi chính xác sang GMT+7 trước khi format
                            date_field = timezone.localtime(date_field, target_timezone)
                        return date_field.strftime('%d/%m/%Y')
                    
                    # Nếu chỉ là object date thuần túy (không có giờ)
                    elif isinstance(date_field, datetime.date):
                        return date_field.strftime('%d/%m/%Y')
                    
                    # Nếu là string, ép kiểu và parse thử
                    try:
                        parsed_date = datetime.datetime.strptime(str(date_field), '%Y-%m-%d')
                        return parsed_date.strftime('%d/%m/%Y')
                    except ValueError:
                        return str(date_field)
                
                data.append({
                    'Date': format_date(rc_daily_data.timestamp),
                    'Open': rc_daily_data.open,
                    'High': rc_daily_data.high,
                    'Low': rc_daily_data.low,
                    'Close': rc_daily_data.close,
                    'Volatility open': rc_daily_data.volatility_open,
                    'Volatility high': rc_daily_data.volatility_high,
                    'Volatility low': rc_daily_data.volatility_low,
                    'Volatility close': rc_daily_data.volatility_close,
                    'STDEV open': rc_daily_data.stdev_vol_open_20_days if rc_daily_data.stdev_vol_open_20_days is not None else '',
                    'STDEV high': rc_daily_data.stdev_vol_high_20_days if rc_daily_data.stdev_vol_high_20_days is not None else '',
                    'STDEV low': rc_daily_data.stdev_vol_low_20_days if rc_daily_data.stdev_vol_low_20_days is not None else '',
                    'STDEV close': rc_daily_data.stdev_vol_close_20_days if rc_daily_data.stdev_vol_close_20_days is not None else ''
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"daily_ohlc_rch_export_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file (UTF-8 BOM để Excel hiển thị đúng)
            response.write('\ufeff')
            writer = csv.writer(response)
            
            # Headers
            headers = [
                'Date', 'Open', 'High', 'Low', 'Close', 
                'Volatility open', 'Volatility high', 'Volatility low', 'Volatility close',
                'STDEV open', 'STDEV high', 'STDEV low', 'STDEV close',
            ]
            writer.writerow(headers)
            
            # Ghi dữ liệu từ DataFrame
            if not df.empty:
                for row_data in df.itertuples(index=False):
                    writer.writerow(row_data)
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)

    @login_required(login_url="login_cms")
    def delete_data_rc(request, pk):
        data = get_object_or_404(OHLCDataRCDaily, pk=pk)
        if request.method == 'POST':
            try:    
                data.delete()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Xóa dữ liệu RC thành công!',
                }, status=200)
            except Exception as e:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi xóa dữ liệu RC: {str(e)}',
                }, status=400)

class ImpliedVolatilityView:
    @login_required(login_url="login_cms")
    def list_data_iv(request):
        per_page_options = [10, 25, 50, 100]

        per_page = request.GET.get('per_page', 50)

        daily_datas = ImpliedVolatility.objects.all().order_by('-timestamp')
        
        for data in daily_datas:
            data.implied_volatility_rc = data.implied_volatility_rc * 100 if data.implied_volatility_rc is not None else None
            data.implied_volatility_kc = data.implied_volatility_kc * 100 if data.implied_volatility_kc is not None else None
            data.rv_passed_value_kc = data.rv_passed_value_kc * 100 if data.rv_passed_value_kc is not None else None
            data.rv_passed_value_rc = data.rv_passed_value_rc * 100 if data.rv_passed_value_rc is not None else None

            data.implied_volatility_rck = data.implied_volatility_rck * 100 if data.implied_volatility_rck is not None else None
            data.implied_volatility_kck = data.implied_volatility_kck * 100 if data.implied_volatility_kck is not None else None
            data.rv_passed_value_kck = data.rv_passed_value_kck * 100 if data.rv_passed_value_kck is not None else None
            data.rv_passed_value_rck = data.rv_passed_value_rck * 100 if data.rv_passed_value_rck is not None else None

            data.implied_volatility_rcn = data.implied_volatility_rcn * 100 if data.implied_volatility_rcn is not None else None
            data.implied_volatility_kcn = data.implied_volatility_kcn * 100 if data.implied_volatility_kcn is not None else None
            data.rv_passed_value_kcn = data.rv_passed_value_kcn * 100 if data.rv_passed_value_kcn is not None else None
            data.rv_passed_value_rcn = data.rv_passed_value_rcn * 100 if data.rv_passed_value_rcn is not None else None

            data.implied_volatility_rcu = data.implied_volatility_rcu * 100 if data.implied_volatility_rcu is not None else None
            data.implied_volatility_kcu = data.implied_volatility_kcu * 100 if data.implied_volatility_kcu is not None else None
            data.rv_passed_value_kcu = data.rv_passed_value_kcu * 100 if data.rv_passed_value_kcu is not None else None
            data.rv_passed_value_rcu = data.rv_passed_value_rcu * 100 if data.rv_passed_value_rcu is not None else None

            data.implied_volatility_kcz = data.implied_volatility_kcz * 100 if data.implied_volatility_kcz is not None else None

            data.implied_volatility_rcf = data.implied_volatility_rcf * 100 if data.implied_volatility_rcf is not None else None

            data.implied_volatility_rcx = data.implied_volatility_rcx * 100 if data.implied_volatility_rcx is not None else None

            data.rv_passed_value_kcz = data.rv_passed_value_kcz * 100 if data.rv_passed_value_kcz is not None else None

            data.rv_passed_value_rcf = data.rv_passed_value_rcf * 100 if data.rv_passed_value_rcf is not None else None

            data.rv_passed_value_rcx = data.rv_passed_value_rcx * 100 if data.rv_passed_value_rcx is not None else None
        
        paginator = Paginator(daily_datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'daily_datas/iv_list.html', {'daily_datas': page_obj, 'per_page_options': per_page_options, 'per_page': int(per_page),})
    
    @login_required(login_url="login_cms")
    def create_data_iv(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                timestamp_str = request.POST.get('timestamp')
                input_date = timezone.make_aware(datetime.datetime.strptime(timestamp_str, '%Y-%m-%d'))

                implied_volatility_rc = round(float(request.POST.get('implied_volatility_rc')) / 100, 4) if request.POST.get('implied_volatility_rc') else None
                implied_volatility_kc = round(float(request.POST.get('implied_volatility_kc')) / 100, 4) if request.POST.get('implied_volatility_kc') else None

                implied_volatility_kck = round(float(request.POST.get('implied_volatility_kck')) / 100, 4) if request.POST.get('implied_volatility_kck') else None
                implied_volatility_rck = round(float(request.POST.get('implied_volatility_rck')) / 100, 4) if request.POST.get('implied_volatility_rck') else None

                implied_volatility_kcn = round(float(request.POST.get('implied_volatility_kcn')) / 100, 4) if request.POST.get('implied_volatility_kcn') else None
                implied_volatility_rcn = round(float(request.POST.get('implied_volatility_rcn')) / 100, 4) if request.POST.get('implied_volatility_rcn') else None
                
                implied_volatility_kcu = round(float(request.POST.get('implied_volatility_kcu')) / 100, 4) if request.POST.get('implied_volatility_kcu') else None
                implied_volatility_rcu = round(float(request.POST.get('implied_volatility_rcu')) / 100, 4) if request.POST.get('implied_volatility_rcu') else None

                implied_volatility_kcz = round(float(request.POST.get('implied_volatility_kcz')) / 100, 4) if request.POST.get('implied_volatility_kcz') else None

                implied_volatility_rcf = round(float(request.POST.get('implied_volatility_rcf')) / 100, 4) if request.POST.get('implied_volatility_rcf') else None

                implied_volatility_rcx = round(float(request.POST.get('implied_volatility_rcx')) / 100, 4) if request.POST.get('implied_volatility_rcx') else None

                rc_passed = False
                kc_passed = False

                kck_passed = False
                rck_passed = False
                
                kcn_passed = False
                rcn_passed = False
                
                kcu_passed = False
                rcu_passed = False

                kcz_passed = False

                rcf_passed = False

                rcx_passed = False

                rv_passed_value_rc = None
                rv_passed_value_kc = None

                rv_passed_value_kck = None
                rv_passed_value_rck = None

                rv_passed_value_kcn = None
                rv_passed_value_rcn = None
                
                rv_passed_value_kcu = None
                rv_passed_value_rcu = None

                rv_passed_value_kcz = None

                rv_passed_value_rcf = None

                rv_passed_value_rcx = None

                # Kiểm tra điều kiện cho RC (Robusta Coffee Mar)
                if implied_volatility_rc:
                    ohlc_rc = OHLCDataRCDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_rc:
                        # Lấy tất cả các chỉ số STDEV, lọc bỏ giá trị None
                        stdev_values_rc = [
                            ohlc_rc.stdev_vol_open_20_days,
                            ohlc_rc.stdev_vol_high_20_days,
                            ohlc_rc.stdev_vol_low_20_days,
                            ohlc_rc.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_rc
                        if any(v is not None and v > implied_volatility_rc for v in stdev_values_rc):
                            rc_passed = True
                            rv_passed_value_rc = max(v for v in stdev_values_rc if v is not None) - implied_volatility_rc

                # Kiểm tra điều kiện cho KC (Arabica Coffee Mar)
                if implied_volatility_kc:
                    ohlc_kc = OHLCDataKCDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_kc:
                        stdev_values_kc = [
                            ohlc_kc.stdev_vol_open_20_days,
                            ohlc_kc.stdev_vol_high_20_days,
                            ohlc_kc.stdev_vol_low_20_days,
                            ohlc_kc.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_kc
                        if any(v is not None and v > implied_volatility_kc for v in stdev_values_kc):
                            kc_passed = True
                            rv_passed_value_kc = max(v for v in stdev_values_kc if v is not None) - implied_volatility_kc
                
                # Kiểm tra điều kiện cho KCK (Arabica Coffee May)
                if implied_volatility_kck:
                    ohlc_kck = OHLCDataKCKDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_kck:
                        stdev_values_kck = [
                            ohlc_kck.stdev_vol_open_20_days,
                            ohlc_kck.stdev_vol_high_20_days,
                            ohlc_kck.stdev_vol_low_20_days,
                            ohlc_kck.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_kc
                        if any(v is not None and v > implied_volatility_kck for v in stdev_values_kck):
                            kck_passed = True
                            rv_passed_value_kck = max(v for v in stdev_values_kck if v is not None) - implied_volatility_kck

                # Kiểm tra điều kiện cho RCK (Robusta Coffee May)
                if implied_volatility_rck:
                    ohlc_rck = OHLCDataRCKDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_rck:
                        # Lấy tất cả các chỉ số STDEV, lọc bỏ giá trị None
                        stdev_values_rck = [
                            ohlc_rck.stdev_vol_open_20_days,
                            ohlc_rck.stdev_vol_high_20_days,
                            ohlc_rck.stdev_vol_low_20_days,
                            ohlc_rck.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_rck
                        if any(v is not None and v > implied_volatility_rck for v in stdev_values_rck):
                            rck_passed = True
                            rv_passed_value_rck = max(v for v in stdev_values_rck if v is not None) - implied_volatility_rck

                # Kiểm tra điều kiện cho KCN (Arabica Coffee July)
                if implied_volatility_kcn:
                    ohlc_kcn = OHLCDataKCNDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_kcn:
                        stdev_values_kcn = [
                            ohlc_kcn.stdev_vol_open_20_days,
                            ohlc_kcn.stdev_vol_high_20_days,
                            ohlc_kcn.stdev_vol_low_20_days,
                            ohlc_kcn.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_kc
                        if any(v is not None and v > implied_volatility_kcn for v in stdev_values_kcn):
                            kcn_passed = True
                            rv_passed_value_kcn = max(v for v in stdev_values_kcn if v is not None) - implied_volatility_kcn

                # Kiểm tra điều kiện cho RCN (Robusta Coffee July)
                if implied_volatility_rcn:
                    ohlc_rcn = OHLCDataRCNDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_rcn:
                        # Lấy tất cả các chỉ số STDEV, lọc bỏ giá trị None
                        stdev_values_rcn = [
                            ohlc_rcn.stdev_vol_open_20_days,
                            ohlc_rcn.stdev_vol_high_20_days,
                            ohlc_rcn.stdev_vol_low_20_days,
                            ohlc_rcn.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_rcn
                        if any(v is not None and v > implied_volatility_rcn for v in stdev_values_rcn):
                            rcn_passed = True
                            rv_passed_value_rcn = max(v for v in stdev_values_rcn if v is not None) - implied_volatility_rcn


                # Kiểm tra điều kiện cho KCU (Arabica Coffee Sep)
                if implied_volatility_kcu:
                    ohlc_kcu = OHLCDataKCUDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_kcu:
                        stdev_values_kcu = [
                            ohlc_kcu.stdev_vol_open_20_days,
                            ohlc_kcu.stdev_vol_high_20_days,
                            ohlc_kcu.stdev_vol_low_20_days,
                            ohlc_kcu.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_kc
                        if any(v is not None and v > implied_volatility_kcu for v in stdev_values_kcu):
                            kcu_passed = True
                            rv_passed_value_kcu = max(v for v in stdev_values_kcu if v is not None) - implied_volatility_kcu

                # Kiểm tra điều kiện cho RCU (Robusta Coffee Sep)
                if implied_volatility_rcu:
                    ohlc_rcu = OHLCDataRCUDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_rcu:
                        # Lấy tất cả các chỉ số STDEV, lọc bỏ giá trị None
                        stdev_values_rcu = [
                            ohlc_rcu.stdev_vol_open_20_days,
                            ohlc_rcu.stdev_vol_high_20_days,
                            ohlc_rcu.stdev_vol_low_20_days,
                            ohlc_rcu.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_rcu
                        if any(v is not None and v > implied_volatility_rcu for v in stdev_values_rcu):
                            rcu_passed = True
                            rv_passed_value_rcu = max(v for v in stdev_values_rcu if v is not None) - implied_volatility_rcu

                # Kiểm tra điều kiện cho KCZ (Arabica Coffee Dec)
                if implied_volatility_kcz:
                    ohlc_kcz = OHLCDataKCZDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_kcz:
                        stdev_values_kcz = [
                            ohlc_kcz.stdev_vol_open_20_days,
                            ohlc_kcz.stdev_vol_high_20_days,
                            ohlc_kcz.stdev_vol_low_20_days,
                            ohlc_kcz.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_kc
                        if any(v is not None and v > implied_volatility_kcz for v in stdev_values_kcz):
                            kcz_passed = True
                            rv_passed_value_kcz = max(v for v in stdev_values_kcz if v is not None) - implied_volatility_kcz

                # Kiểm tra điều kiện cho RCX (Robusta Coffee Nov)
                if implied_volatility_rcx:
                    ohlc_rcx = OHLCDataRCXDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_rcx:
                        # Lấy tất cả các chỉ số STDEV, lọc bỏ giá trị None
                        stdev_values_rcx = [
                            ohlc_rcx.stdev_vol_open_20_days,
                            ohlc_rcx.stdev_vol_high_20_days,
                            ohlc_rcx.stdev_vol_low_20_days,
                            ohlc_rcx.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_rcx
                        if any(v is not None and v > implied_volatility_rcx for v in stdev_values_rcx):
                            rcx_passed = True
                            rv_passed_value_rcx = max(v for v in stdev_values_rcx if v is not None) - implied_volatility_rcx

                # Kiểm tra điều kiện cho RCF (Robusta Coffee Jan)
                if implied_volatility_rcf:
                    ohlc_rcf = OHLCDataRCFDaily.objects.filter(timestamp__date=input_date).first()
                    if ohlc_rcf:
                        # Lấy tất cả các chỉ số STDEV, lọc bỏ giá trị None
                        stdev_values_rcf = [
                            ohlc_rcf.stdev_vol_open_20_days,
                            ohlc_rcf.stdev_vol_high_20_days,
                            ohlc_rcf.stdev_vol_low_20_days,
                            ohlc_rcf.stdev_vol_close_20_days
                        ]
                        # Nếu bất kỳ giá trị STDEV nào > implied_volatility_rcf
                        if any(v is not None and v > implied_volatility_rcf for v in stdev_values_rcf):
                            rcf_passed = True
                            rv_passed_value_rcf = max(v for v in stdev_values_rcf if v is not None) - implied_volatility_rcf
                iv_daily = ImpliedVolatility(
                    timestamp=input_date,
                    implied_volatility_rc=implied_volatility_rc,
                    implied_volatility_kc=implied_volatility_kc,

                    implied_volatility_kck=implied_volatility_kck,
                    implied_volatility_rck=implied_volatility_rck,

                    implied_volatility_kcn=implied_volatility_kcn,
                    implied_volatility_rcn=implied_volatility_rcn,

                    implied_volatility_kcu=implied_volatility_kcu,
                    implied_volatility_rcu=implied_volatility_rcu,

                    implied_volatility_kcz=implied_volatility_kcz,

                    implied_volatility_rcf=implied_volatility_rcf,

                    implied_volatility_rcx=implied_volatility_rcx,

                    realized_volatility_rc_has_passed=rc_passed,
                    realized_volatility_kc_has_passed=kc_passed,

                    realized_volatility_kck_has_passed=kck_passed,
                    realized_volatility_rck_has_passed=rck_passed,

                    realized_volatility_kcn_has_passed=kcn_passed,
                    realized_volatility_rcn_has_passed=rcn_passed,

                    realized_volatility_kcu_has_passed=kcu_passed,
                    realized_volatility_rcu_has_passed=rcu_passed,

                    realized_volatility_kcz_has_passed=kcz_passed,

                    realized_volatility_rcf_has_passed=rcf_passed,

                    realized_volatility_rcx_has_passed=rcx_passed,
                    
                    rv_passed_value_rc=rv_passed_value_rc,
                    rv_passed_value_kc=rv_passed_value_kc,
                    
                    rv_passed_value_kck=rv_passed_value_kck,
                    rv_passed_value_rck=rv_passed_value_rck,
                    
                    rv_passed_value_kcn=rv_passed_value_kcn,
                    rv_passed_value_rcn=rv_passed_value_rcn,
                    
                    rv_passed_value_kcu=rv_passed_value_kcu,
                    rv_passed_value_rcu=rv_passed_value_rcu,

                    rv_passed_value_kcz=rv_passed_value_kcz,

                    rv_passed_value_rcf=rv_passed_value_rcf,

                    rv_passed_value_rcx=rv_passed_value_rcx,
                )
                iv_daily.save()
                
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('daily-iv-list')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'daily_datas/iv_create.html')
    
    @login_required(login_url="login_cms")
    def import_excel_iv(request):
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

                df.columns = df.columns.str.strip()
                expected_columns = [
                    'Date','RMH26','KCH26'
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
                        rc_val = clean_percentage(row['RMH26'])
                        kc_val = clean_percentage(row['KCH26'])
                        iv = ImpliedVolatility.objects.update_or_create(
                            timestamp=row['Date'],
                            defaults={
                                'implied_volatility_rc': rc_val,
                                'implied_volatility_kc': kc_val,
                            }
                        )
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

    @login_required(login_url="login_cms")
    def export_excel(request):
        try:
            iv_daily_datas = ImpliedVolatility.objects.all().order_by('timestamp')
            target_timezone = timezone.get_current_timezone()
            data = []
            for iv_daily_data in iv_daily_datas:
                # Format date fields to dd/mm/yyyy
                def format_date(date_field):
                    if not date_field:
                        return ""
                    
                    # Nếu là datetime (có giờ phút giây)
                    if isinstance(date_field, datetime.datetime):
                        # Kiểm tra xem datetime đã có thông tin timezone (aware) chưa
                        if timezone.is_aware(date_field):
                            # Chuyển đổi chính xác sang GMT+7 trước khi format
                            date_field = timezone.localtime(date_field, target_timezone)
                        return date_field.strftime('%d/%m/%Y')
                    
                    # Nếu chỉ là object date thuần túy (không có giờ)
                    elif isinstance(date_field, datetime.date):
                        return date_field.strftime('%d/%m/%Y')
                    
                    # Nếu là string, ép kiểu và parse thử
                    try:
                        parsed_date = datetime.datetime.strptime(str(date_field), '%Y-%m-%d')
                        return parsed_date.strftime('%d/%m/%Y')
                    except ValueError:
                        return str(date_field)
                
                data.append({
                    'Date': format_date(iv_daily_data.timestamp),
                    'KCH': iv_daily_data.implied_volatility_kc * 100 if iv_daily_data.implied_volatility_kc else "",
                    'RCH': iv_daily_data.implied_volatility_rc * 100 if iv_daily_data.implied_volatility_rc else "",
                    'KCK': iv_daily_data.implied_volatility_kck * 100 if iv_daily_data.implied_volatility_kck else "",
                    'RCK': iv_daily_data.implied_volatility_rck * 100 if iv_daily_data.implied_volatility_rck else "",
                    'KCN': iv_daily_data.implied_volatility_kcn * 100 if iv_daily_data.implied_volatility_kcn else "",
                    'RCN': iv_daily_data.implied_volatility_rcn * 100 if iv_daily_data.implied_volatility_rcn else "",
                    'KCU': iv_daily_data.implied_volatility_kcu * 100 if iv_daily_data.implied_volatility_kcu else "",
                    'RCU': iv_daily_data.implied_volatility_rcu * 100 if iv_daily_data.implied_volatility_rcu else "",
                    'KCZ': iv_daily_data.implied_volatility_kcz * 100 if iv_daily_data.implied_volatility_kcz else "",
                    'RCF': iv_daily_data.implied_volatility_rcf * 100 if iv_daily_data.implied_volatility_rcf else "",
                    'RCX': iv_daily_data.implied_volatility_rcx * 100 if iv_daily_data.implied_volatility_rcx else "",
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"iv_daily_data__{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file (UTF-8 BOM để Excel hiển thị đúng)
            response.write('\ufeff')
            writer = csv.writer(response)
            
            # Headers
            headers = [
                'Date', 'KCH', 'RCH', 'KCK', 'RCK', 'KCN', 'RCN', 'KCU', 'RCU', 'KCZ', 'RCF', 'RCX'
            ]
            writer.writerow(headers)
            
            # Ghi dữ liệu từ DataFrame
            if not df.empty:
                for row_data in df.itertuples(index=False):
                    writer.writerow(row_data)
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)
    
    @login_required(login_url="login_cms")
    def delete_data_iv(request, pk):
        data = get_object_or_404(ImpliedVolatility, pk=pk)
        if request.method == 'POST':
            try:    
                data.delete()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Xóa dữ liệu IV thành công!',
                }, status=200)
            except Exception as e:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi xóa dữ liệu IV: {str(e)}',
                }, status=400)

    @login_required(login_url="login_cms")
    def export_barchart_options(request, product):
        """Dùng Playwright vào Barchart, lấy 2 bảng Calls + Puts và export ra 1 file xlsx.

        product: 'RM' (Robusta) hoặc 'KC' (Arabica) - tương ứng nút "Get RM IV" / "Get KC IV".
        """
        # ===== ĐỔI LINK THỦ CÔNG TẠI ĐÂY KHI CẦN (ví dụ chuyển sang kỳ hạn khác) =====
        BARCHART_URLS = {
            'RM': 'https://www.barchart.com/futures/quotes/RMH27/options/mar-27?futuresOptionsView=merged&moneyness=allRows',
            'KC': 'https://www.barchart.com/futures/quotes/KCH27/options/mar-27?futuresOptionsView=merged&moneyness=allRows',
        }
        # ==========================================================================

        product = (product or '').upper()
        url = BARCHART_URLS.get(product)
        if not url:
            return JsonResponse({
                'status': 'error',
                'message': f'Không hỗ trợ mã {product}. Chỉ có: {", ".join(BARCHART_URLS.keys())}'
            }, status=400)

        try:
            rows = scrape_barchart_options(url)
            if not rows:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Không lấy được dữ liệu từ Barchart (bảng rỗng hoặc trang bị chặn).'
                }, status=400)

            match = re.search(r'/quotes/([^/]+)/options', url)
            contract = match.group(1).upper() if match else product
            content = build_barchart_options_excel(rows, sheet_name=f'{contract} Options')

            filename = f"{contract}_options_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.xlsx"
            response = HttpResponse(
                content,
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            response['Access-Control-Expose-Headers'] = 'Content-Disposition'
            return response
        except Exception as e:
            print("Barchart scrape error:", str(e))
            return JsonResponse({
                'status': 'error',
                'message': f'Lấy dữ liệu {product} từ Barchart thất bại: {str(e)}'
            }, status=400)

class OpenGapView:
    @login_required(login_url="login_cms")
    def calculate_open_gap(request):
        result = 0
        if request.method == 'POST':
            open_index = request.POST.get('open_index')
            symbol = request.POST.get('symbol', 'KC')
            
            if symbol == 'KCH':
                last_data = OHLCDataKCDaily.objects.order_by('-timestamp').first()            
            elif symbol == 'RCH':
                last_data = OHLCDataRCDaily.objects.order_by('-timestamp').first()
            elif symbol == 'KCK':
                last_data = OHLCDataKCKDaily.objects.order_by('-timestamp').first()
            elif symbol == 'RCK':
                last_data = OHLCDataRCKDaily.objects.order_by('-timestamp').first()
            elif symbol == 'KCU':
                last_data = OHLCDataKCUDaily.objects.order_by('-timestamp').first()
            elif symbol == 'RCU':
                last_data = OHLCDataRCUDaily.objects.order_by('-timestamp').first()
            elif symbol == 'KCZ':
                last_data = OHLCDataKCZDaily.objects.order_by('-timestamp').first()
            elif symbol == 'RCF':
                last_data = OHLCDataRCFDaily.objects.order_by('-timestamp').first()
            elif symbol == 'RCX':
                last_data = OHLCDataRCXDaily.objects.order_by('-timestamp').first()

            if last_data:
                result = float(open_index) - float(last_data.close)
            else:
                result = 0
            
            print("last_data.timestamp,", timezone.localtime(last_data.timestamp))
            return JsonResponse({
                'status': 'success',
                'message': 'Tính toán thành công',
                'last_day_close': float(last_data.close) if last_data else 0.0,
                'last_day': timezone.localtime(last_data.timestamp).strftime('%Y-%m-%d') if last_data else '',
                'open_index': float(open_index) if open_index else 0.0,
                'result': result
            })

        return render(request, 'daily_datas/open_gap.html')


# ===================== Barchart options scraper (Playwright) =====================
# Thứ tự cột trong file Excel (đã bỏ cột Links). Key = field Barchart dùng cho từng cột.
BARCHART_OPTION_COLUMNS = [
    ('strike', 'Strike'),
    ('openPrice', 'Open'),
    ('highPrice', 'High'),
    ('lowPrice', 'Low'),
    ('lastPrice', 'Latest'),
    ('priceChange', 'Change'),
    ('bidPrice', 'Bid'),
    ('askPrice', 'Ask'),
    ('volume', 'Volume'),
    ('openInterest', 'Open Int'),
    ('premium', 'Premium'),
    ('tradeTime', 'Time'),
]
# Các giá trị hiển thị trên web sẽ để trống trong Excel
BARCHART_BLANK_VALUES = {'', 'n/a', 'na', 'unch', '-', '--'}
BARCHART_USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
)


def _barchart_to_number(text):
    """'1,900C' -> 1900, '989s' -> 989, '+32' -> 32, '12.50' -> 12.5. Không parse được thì trả về text."""
    cleaned = text.replace(',', '').replace('+', '').strip()
    cleaned = re.sub(r'[A-Za-z]+$', '', cleaned)
    try:
        number = float(cleaned)
    except ValueError:
        return text
    return int(number) if number.is_integer() else number


def _barchart_clean_value(field, formatted, raw=None):
    text = '' if formatted is None else str(formatted).strip()
    if text.lower() in BARCHART_BLANK_VALUES:
        return None
    if field == 'tradeTime':
        return text  # giữ nguyên như trên web, ví dụ '12/24/26' hoặc '10:35 ET'
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return int(raw) if float(raw).is_integer() else raw
    return _barchart_to_number(text)


def _barchart_build_row(option_type, item, raw=None):
    raw = raw or {}
    row = {'Type': option_type}
    for field, column in BARCHART_OPTION_COLUMNS:
        row[column] = _barchart_clean_value(field, item.get(field), raw.get(field))
    return row


def scrape_barchart_options(url, timeout_ms=60000, headless=True):
    """Mở trang options của Barchart bằng Playwright và trả về list các dòng (Calls trước, Puts sau).

    Trang Barchart render 2 bảng Calls/Puts bằng web component <bc-data-grid> (Shadow DOM),
    dữ liệu được trang tự tải qua XHR `proxies/core-api/v1/quotes/get`. Ta bắt response đó
    (chính là dữ liệu hiển thị trên 2 bảng); nếu không bắt được thì fallback đọc trực tiếp DOM.
    """
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

    def is_options_response(resp):
        return '/proxies/core-api/v1/quotes/get' in resp.url and 'futures.options' in resp.url

    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        try:
            context = browser.new_context(
                viewport={'width': 1440, 'height': 900},
                locale='en-US',
                user_agent=BARCHART_USER_AGENT,
            )
            page = context.new_page()

            api_data = None
            try:
                with page.expect_response(is_options_response, timeout=timeout_ms) as resp_info:
                    page.goto(url, wait_until='domcontentloaded', timeout=timeout_ms)
                api_data = resp_info.value.json()
            except PlaywrightTimeoutError:
                api_data = None

            groups = (api_data or {}).get('data') or {}
            if isinstance(groups, dict) and (groups.get('Call') or groups.get('Put')):
                for option_type in ('Call', 'Put'):
                    for item in groups.get(option_type) or []:
                        rows.append(_barchart_build_row(option_type, item, item.get('raw')))
                return rows

            # ---- Fallback: đọc 2 bảng trong Shadow DOM ----
            page.wait_for_function(
                """() => [...document.querySelectorAll('bc-data-grid')]
                    .filter(g => g.shadowRoot && g.shadowRoot.querySelectorAll('.row').length > 1).length >= 2""",
                timeout=timeout_ms,
            )
            page.wait_for_timeout(1500)
            fields = [field for field, _ in BARCHART_OPTION_COLUMNS]
            tables = page.evaluate(
                """(fields) => {
                    const deepText = (el) => {
                        let txt = (el.innerText || el.textContent || '').trim();
                        if (txt) return txt;
                        for (const child of el.querySelectorAll('*')) {
                            if (child.shadowRoot) {
                                txt = (child.shadowRoot.textContent || '').trim();
                                if (txt) return txt;
                            }
                        }
                        return '';
                    };
                    return [...document.querySelectorAll('bc-data-grid')].slice(0, 2).map(grid => {
                        const root = grid.shadowRoot;
                        return [...root.querySelectorAll('.row')].map(row => {
                            const item = {};
                            for (const cell of row.children) {
                                const field = fields.find(f => cell.classList.contains(f));
                                if (field) item[field] = deepText(cell);
                            }
                            return item;
                        }).filter(item => item.strike);
                    });
                }""",
                fields,
            )
            for option_type, items in zip(('Call', 'Put'), tables):
                for item in items:
                    rows.append(_barchart_build_row(option_type, item))
        finally:
            browser.close()
    return rows


def build_barchart_options_excel(rows, sheet_name='Options'):
    """Tạo file xlsx (bytes) gồm 2 sheet:

    1. `<CONTRACT> Options`: Calls + Puts gộp 1 bảng, thêm cột Probability = Open Int / TOTAL Open Int,
       cuối bảng có dòng TOTAL (cách 1 dòng trống) = SUM(Open Int).
    2. `Summary`: tổng Probability theo Strike cho Call (F:G), Put (I:J), Net = Call - Put (L:M),
       kèm line chart Net theo Strike.
    Toàn bộ số liệu tổng hợp đều là công thức Excel nên sửa data ở sheet Options sẽ tự cập nhật.
    """
    from openpyxl import Workbook
    from openpyxl.chart import LineChart, Reference
    from openpyxl.chart.axis import ChartLines
    from openpyxl.chart.series import SeriesLabel
    from openpyxl.chart.shapes import GraphicalProperties
    from openpyxl.chart.text import RichText
    from openpyxl.drawing.line import LineProperties
    from openpyxl.drawing.text import CharacterProperties, Paragraph, ParagraphProperties, RichTextProperties
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter, quote_sheetname

    columns = ['Type'] + [column for _, column in BARCHART_OPTION_COLUMNS] + ['Probability']
    col_idx = {name: idx for idx, name in enumerate(columns, start=1)}
    type_col = get_column_letter(col_idx['Type'])          # A
    strike_col = get_column_letter(col_idx['Strike'])      # B
    oi_col = get_column_letter(col_idx['Open Int'])        # K
    prob_col = get_column_letter(col_idx['Probability'])   # N

    sheet_name = re.sub(r'[\\/*?:\[\]]', '', sheet_name)[:31] or 'Options'
    header_font = Font(bold=True)
    header_fill = PatternFill(start_color='DBEAFE', end_color='DBEAFE', fill_type='solid')
    header_align = Alignment(horizontal='center')
    thin = Side(style='thin')
    header_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    percent_fmt = '0.0%'

    wb = Workbook()

    # ======================= Sheet 1: <CONTRACT> Options =======================
    ws = wb.active
    ws.title = sheet_name
    for idx, name in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=idx, value=name)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = header_border

    first_row = 2
    last_row = first_row + len(rows) - 1
    total_row = last_row + 2  # chừa 1 dòng trống giống file mẫu
    for r, row in enumerate(rows, start=first_row):
        for name in columns[:-1]:
            value = row.get(name)
            if value is not None and not (isinstance(value, float) and pd.isna(value)):
                ws.cell(row=r, column=col_idx[name], value=value)
        prob_cell = ws.cell(row=r, column=col_idx['Probability'],
                            value=f'=IFERROR({oi_col}{r}/${oi_col}${total_row},0)')
        prob_cell.number_format = percent_fmt

    ws.cell(row=total_row, column=col_idx['Type'], value='TOTAL').font = header_font
    total_cell = ws.cell(row=total_row, column=col_idx['Open Int'],
                         value=f'=SUM({oi_col}{first_row}:{oi_col}{last_row})')
    total_cell.font = header_font

    for idx, name in enumerate(columns, start=1):
        values = [str(row.get(name)) for row in rows if row.get(name) is not None]
        width = max([len(name)] + [len(v) for v in values]) + 2
        ws.column_dimensions[get_column_letter(idx)].width = min(max(width, 6), 20)
    ws.freeze_panes = 'A2'

    # ============================ Sheet 2: Summary ============================
    ss = wb.create_sheet('Summary')
    strikes = sorted({row['Strike'] for row in rows if isinstance(row.get('Strike'), (int, float))})
    src = quote_sheetname(sheet_name)
    type_rng = f"{src}!${type_col}${first_row}:${type_col}${last_row}"
    strike_rng = f"{src}!${strike_col}${first_row}:${strike_col}${last_row}"
    prob_rng = f"{src}!${prob_col}${first_row}:${prob_col}${last_row}"

    head_row = 4
    s_first = head_row + 1
    s_last = head_row + max(len(strikes), 1)
    left = Alignment(horizontal='left')

    # Header dòng 4: Call | tổng Call, Put | tổng Put, Net
    for label_col, value_col, label in (('F', 'G', 'Call'), ('I', 'J', 'Put')):
        label_cell = ss[f'{label_col}{head_row}']
        label_cell.value = label
        label_cell.font = header_font
        label_cell.alignment = left
        sum_cell = ss[f'{value_col}{head_row}']
        sum_cell.value = f'=SUM({value_col}{s_first}:{value_col}{s_last})'
        sum_cell.font = header_font
        sum_cell.number_format = percent_fmt
    ss[f'L{head_row}'] = 'Net'
    ss[f'L{head_row}'].font = header_font

    for i, strike in enumerate(strikes):
        r = s_first + i
        for strike_letter, value_letter, option_type in (('F', 'G', 'Call'), ('I', 'J', 'Put')):
            strike_cell = ss[f'{strike_letter}{r}']
            strike_cell.value = strike
            strike_cell.alignment = left
            value_cell = ss[f'{value_letter}{r}']
            value_cell.value = f'=SUMIFS({prob_rng},{type_rng},"{option_type}",{strike_rng},{strike_letter}{r})'
            value_cell.number_format = percent_fmt
        ss[f'L{r}'] = strike
        ss[f'L{r}'].alignment = left
        ss[f'M{r}'] = f'=G{r}-J{r}'
        ss[f'M{r}'].number_format = percent_fmt

    for letter in ('F', 'I', 'L'):
        ss.column_dimensions[letter].width = 10
    for letter in ('G', 'J', 'M'):
        ss.column_dimensions[letter].width = 10

    # Line chart: Net theo Strike (style giống file mẫu)
    if strikes:
        chart = LineChart()

        # openpyxl chưa hỗ trợ autoTitleDeleted -> tự thêm để Excel không tự hiện tiêu đề 'Net'
        original_write = chart._write

        def _write_without_auto_title():
            from openpyxl.xml.constants import CHART_NS
            from openpyxl.xml.functions import Element
            tree = original_write()
            chart_el = tree.find('chart')
            if chart_el is None:
                chart_el = tree.find(f'{{{CHART_NS}}}chart')
            if chart_el is not None and chart_el.find('autoTitleDeleted') is None:
                chart_el.insert(0, Element('autoTitleDeleted', val='1'))
            return tree

        chart._write = _write_without_auto_title
        chart.title = None
        chart.roundedCorners = False
        chart.style = 2
        chart.height = 13
        chart.width = 24
        chart.legend = None  # bỏ chú thích bên dưới chart

        data_ref = Reference(ss, min_col=13, min_row=s_first, max_row=s_last)   # M
        cats_ref = Reference(ss, min_col=12, min_row=s_first, max_row=s_last)   # L
        chart.add_data(data_ref, titles_from_data=False)
        chart.set_categories(cats_ref)
        series = chart.series[0]
        series.tx = SeriesLabel(v='Net')
        series.smooth = False
        series.marker.symbol = 'none'
        series.graphicalProperties.line.solidFill = 'C0504D'  # đỏ
        series.graphicalProperties.line.width = 28575  # 2.25pt

        light_gray = 'D9D9D9'
        axis_text = RichText(
            bodyPr=RichTextProperties(),
            p=[Paragraph(pPr=ParagraphProperties(defRPr=CharacterProperties(sz=900, solidFill='595959')),
                         r=[], endParaRPr=CharacterProperties())],
        )
        # Trục Y: lằn ngang mờ màu xám nhạt, không có đường trục
        chart.y_axis.majorGridlines = ChartLines(
            spPr=GraphicalProperties(ln=LineProperties(solidFill=light_gray, w=9525))
        )
        chart.y_axis.graphicalProperties = GraphicalProperties(ln=LineProperties(noFill=True))
        chart.y_axis.number_format = percent_fmt
        chart.y_axis.majorTickMark = 'none'
        chart.y_axis.txPr = axis_text
        # Trục X: đường trục xám nhạt, không tick
        chart.x_axis.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill=light_gray, w=9525))
        chart.x_axis.axPos = 'b'
        chart.x_axis.majorTickMark = 'none'
        chart.x_axis.number_format = 'General'
        chart.x_axis.txPr = axis_text
        chart.x_axis.delete = False
        chart.y_axis.delete = False
        # Viền chart xám nhạt, nền trắng
        chart.graphical_properties = GraphicalProperties(
            solidFill='FFFFFF', ln=LineProperties(solidFill=light_gray, w=9525)
        )
        ss.add_chart(chart, 'O4')

    output = io.BytesIO()
    wb.save(output)
    return output.getvalue()


def clean_percentage(value):
    if pd.isna(value) or value == '':
        return None  # Hoặc None nếu field trong Model cho phép null
    
    # Chuyển về string để xử lý dấu %
    str_val = str(value).strip()
    
    if '%' in str_val:
        # Nếu có dấu %: Xóa %, chuyển sang float rồi chia 100
        return float(str_val.replace('%', '')) / 100
    else:
        # Nếu không có dấu %: Kiểm tra xem nó là 35.88 hay 0.3588
        val = float(str_val)
        # Nếu giá trị > 1 (ví dụ 35.88) thì chia 100, nếu đã là 0.3588 thì giữ nguyên
        # (Lưu ý: Logic này tùy thuộc vào việc file của bạn ghi số nguyên hay số thập phân)
        return val / 100 if val > 1 else val