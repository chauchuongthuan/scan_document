from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from django.urls import reverse
from django.utils.text import slugify

from chartOHLC.models import US10Y_US02YWeekly, VN10Y_VN02YWeekly
from django.utils import timezone
import os
from django.core.files.storage import default_storage
from django.contrib.auth.decorators import login_required
import pandas as pd
import json
import csv
from django.utils import timezone
import datetime
from coffee.helpers import calculate_and_set_stdev

class US10Y_US02YWeeklyView:
    @login_required(login_url="login_cms")
    def list_data_us10y_us02y(request):
        per_page_options = [10, 25, 50, 100]

        per_page = request.GET.get('per_page', 50)

        datas = US10Y_US02YWeekly.objects.all().order_by('-timestamp')
        
        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'tvc_weekly/us10y_us02y_list.html', {'datas': page_obj, 'per_page_options': per_page_options, 'per_page': int(per_page),})
    
    @login_required(login_url="login_cms")
    def export_excel(request):
        try:
            weekly_datas = US10Y_US02YWeekly.objects.all().order_by('timestamp')
            target_timezone = timezone.get_current_timezone()
            data = []
            for weekly_data in weekly_datas:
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
                    'Date': format_date(weekly_data.timestamp),
                    'Open': round(float(weekly_data.open), 3),
                    'High': round(float(weekly_data.high), 3),
                    'Low': round(float(weekly_data.low), 3),
                    'Close': round(float(weekly_data.close), 3),
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"us10y_us02y_export_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file (UTF-8 BOM để Excel hiển thị đúng)
            response.write('\ufeff')
            writer = csv.writer(response)
            
            # Headers
            headers = [
                'Date', 'Open', 'High', 'Low', 'Close', 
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
    def delete_data_us10y_us02y(request, pk):
        data = get_object_or_404(US10Y_US02YWeekly, pk=pk)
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

class VN10Y_VN02YWeeklyView:
    @login_required(login_url="login_cms")
    def list_data_vn10y_vn02y(request):
        per_page_options = [10, 25, 50, 100]

        per_page = request.GET.get('per_page', 50)

        datas = VN10Y_VN02YWeekly.objects.all().order_by('-timestamp')
        
        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'tvc_weekly/vn10y_vn02y_list.html', {'datas': page_obj, 'per_page_options': per_page_options, 'per_page': int(per_page),})
    
    @login_required(login_url="login_cms")
    def export_excel(request):
        try:
            weekly_datas = VN10Y_VN02YWeekly.objects.all().order_by('timestamp')
            target_timezone = timezone.get_current_timezone()
            data = []
            for weekly_data in weekly_datas:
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
                    'Date': format_date(weekly_data.timestamp),
                    'Open': round(float(weekly_data.open), 3),
                    'High': round(float(weekly_data.high), 3),
                    'Low': round(float(weekly_data.low), 3),
                    'Close': round(float(weekly_data.close), 3),
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"vn10y_vn02y_export_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file (UTF-8 BOM để Excel hiển thị đúng)
            response.write('\ufeff')
            writer = csv.writer(response)
            
            # Headers
            headers = [
                'Date', 'Open', 'High', 'Low', 'Close', 
            ]
            writer.writerow(headers)
            
            # Ghi dữ liệu từ DataFrame
            if not df.empty:
                for row_data in df.itertuples(index=False):
                    writer.writerow(row_data)
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'statvn': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, statvn=400)
    
    @login_required(login_url="login_cms")
    def delete_data_vn10y_vn02y(request, pk):
        data = get_object_or_404(VN10Y_VN02YWeekly, pk=pk)
        if request.method == 'POST':
            try:    
                data.delete()
                return JsonResponse({
                    'statvn': 'success',
                    'message': 'Xóa dữ liệu thành công!',
                }, statvn=200)
            except Exception as e:
                return JsonResponse({
                    'statvn': 'error',
                    'message': f'Lỗi khi xóa dữ liệu: {str(e)}',
                }, statvn=400)


