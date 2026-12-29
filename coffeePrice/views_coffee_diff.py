from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CoffeeDiff
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse, FileResponse
import re
import os
from django.core.files.storage import default_storage
import pandas as pd
import csv
from django.utils import timezone
from django.urls import reverse
import datetime

class CoffeeDiffView:
    ##################### COFFEE DIFF #####################
    @login_required(login_url="login_cms")
    def list_coffee_diff(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = CoffeeDiff.objects.all().order_by('-date')

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'coffee_diff/coffee_diff_list.html', context)
    @login_required(login_url="login_cms")
    def create_coffee_diff(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                region = request.POST.get('region')
                grade = request.POST.get('grade')
                diff = request.POST.get('diff')

                data = CoffeeDiff(
                    date=input_date,
                    region=region,
                    grade=grade,
                    diff=diff,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-coffee-diff')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'coffee_diff/coffee_diff_create.html')

    @login_required(login_url="login_cms")
    def update_coffee_diff(request, pk):
        data = get_object_or_404(CoffeeDiff, pk=pk)
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                region = request.POST.get('region')
                grade = request.POST.get('grade')
                diff = request.POST.get('diff')

                data.date = input_date
                data.region = region
                data.grade = grade
                data.diff = diff

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-coffee-diff')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)  
        
        return render(request, 'coffee_diff/coffee_diff_update.html', {'data': data})

    @login_required(login_url="login_cms")
    def delete_coffee_diff(request, pk):
        data = get_object_or_404(CoffeeDiff, pk=pk)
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
    def export_excel_coffee_diff(request):
        try:
            coffee_diff_datas = CoffeeDiff.objects.all().order_by('date')
            target_timezone = timezone.get_current_timezone()
            data = []
            for coffee_diff_data in coffee_diff_datas:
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
                    'Date': format_date(coffee_diff_data.date),
                    'Region': coffee_diff_data.region,
                    'Grade': coffee_diff_data.grade,
                    'Diff': coffee_diff_data.diff,
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"coffee_diff_data_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file với cấu trúc giống file mẫu
            response.write('\ufeff')
            writer = csv.writer(response)

            # Dòng 1: Headers
            headers = [
                'Date', 'Region', 'Grade', 'Diff'
            ]
            writer.writerow(headers)

            # Ghi dữ liệu từ DataFrame (bắt đầu từ dòng 2)
            if not df.empty:
                for row_data in df.itertuples(index=False):
                    writer.writerow(row_data)
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)
