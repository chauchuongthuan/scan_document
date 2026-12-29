from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Pepper
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse, FileResponse
import re
import os
from django.core.files.storage import default_storage
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from django.utils import timezone
from django.urls import reverse
import datetime

class PepperView:
    @login_required(login_url="login_cms")
    def list_pepper(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = Pepper.objects.all().order_by('-date')

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'pepper/pepper_list.html', context)
    @login_required(login_url="login_cms")
    def create_pepper(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                gia_lai = request.POST.get('gia_lai')
                br_vt = request.POST.get('br_vt')
                dak_lak = request.POST.get('dak_lak')
                binh_phuoc = request.POST.get('binh_phuoc')
                dak_nong = request.POST.get('dak_nong')

                data = Pepper(
                    date=input_date,
                    gia_lai=gia_lai,
                    br_vt=br_vt,
                    dak_lak=dak_lak,
                    binh_phuoc=binh_phuoc,
                    dak_nong=dak_nong,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-pepper')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'pepper/pepper_create.html')

    @login_required(login_url="login_cms")
    def update_pepper(request, pk):
        data = get_object_or_404(Pepper, pk=pk)
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                gia_lai = request.POST.get('gia_lai')
                br_vt = request.POST.get('br_vt')
                dak_lak = request.POST.get('dak_lak')
                binh_phuoc = request.POST.get('binh_phuoc')
                dak_nong = request.POST.get('dak_nong')

                data.date = input_date
                data.gia_lai = gia_lai
                data.br_vt = br_vt
                data.dak_lak = dak_lak
                data.binh_phuoc = binh_phuoc
                data.dak_nong = dak_nong

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-pepper')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)  
        
        return render(request, 'pepper/pepper_update.html', {'data': data})

    @login_required(login_url="login_cms")
    def delete_pepper(request, pk):
        data = get_object_or_404(Pepper, pk=pk)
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
    def export_excel_pepper(request):
        try:
            pepper_datas = Pepper.objects.all().order_by('date')
            target_timezone = timezone.get_current_timezone()
            data = []
            for pepper_data in pepper_datas:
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
                    'Date': format_date(pepper_data.date),
                    'Gia Lai': pepper_data.gia_lai,
                    'BR VT': pepper_data.br_vt,
                    'Dak Lak': pepper_data.dak_lak,
                    'Binh Phuoc': pepper_data.binh_phuoc,
                    'Dak Nong': pepper_data.dak_nong,
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            )
            filename = f"pepper_data_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.xlsx"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo Excel file với cấu trúc giống file mẫu
            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                # Tạo workbook
                workbook = writer.book
                
                worksheet = workbook.create_sheet("Data", 0)
                
                # Xóa sheet mặc định nếu có
                if 'Sheet' in workbook.sheetnames:
                    del workbook['Sheet']
                
                # Dòng 3: Headers
                headers = [
                    'Date', 'Gia Lai', 'BR VT', 'Dak Lak', 'Binh Phuoc', 'Dak Nong'
                ]
                
                for col, header in enumerate(headers, 1):
                    cell = worksheet.cell(row=1, column=col, value=header)
                    # Có thể thêm style cho header nếu cần
                    cell.font = openpyxl.styles.Font(bold=True)
                
                # Ghi dữ liệu từ DataFrame (bắt đầu từ dòng 2)
                if not df.empty:
                    for row_idx, row_data in enumerate(df.itertuples(), 2):
                        for col_idx, value in enumerate(row_data[1:], 1):  # Bỏ qua index
                            worksheet.cell(row=row_idx, column=col_idx, value=value)
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)
