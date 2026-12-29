from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CurrencyUSDToVND, CurrencyUSDToBRL, DomesticCoffeePrice
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse, FileResponse
import re
import os
from django.core.files.storage import default_storage
import pandas as pd
import csv
import openpyxl
import requests
import datetime
from django.utils import timezone
from django.urls import reverse

class CurrencyUSDToVNDView:
    @login_required(login_url="login_cms")
    def list_currency_usd_to_vnd(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = CurrencyUSDToVND.objects.all().order_by('-date')
        
        for data in datas:
            data.gov_difference_with_vcb = data.gov_difference_with_vcb * 100 if data.gov_difference_with_vcb else None

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'currency/currency_usd_to_vnd_list.html', context)
    
    @login_required(login_url="login_cms")
    def create_currency_usd_to_vnd(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                vcb_cash_buying = float(request.POST.get('vcb_cash_buying'))
                vcb_telegraphic_buying = float(request.POST.get('vcb_telegraphic_buying'))
                vcb_selling = float(request.POST.get('vcb_selling'))
                gov_currency = float(request.POST.get('gov_currency'))
                gov_difference_with_vcb = gov_currency / vcb_cash_buying

                data = CurrencyUSDToVND(
                    date=input_date,
                    vcb_cash_buying=vcb_cash_buying,
                    vcb_telegraphic_buying=vcb_telegraphic_buying,
                    vcb_selling=vcb_selling,
                    gov_currency=gov_currency,
                    gov_difference_with_vcb=gov_difference_with_vcb,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-currency-usd-to-vnd')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/currency_usd_to_vnd_create.html')

    @login_required(login_url="login_cms")
    def delete_currency_usd_to_vnd(request, pk):
        data = get_object_or_404(CurrencyUSDToVND, pk=pk)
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
    def import_excel_currency_usd_to_vnd(request):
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
                    'Date', 'Cash', 'Telegraphic', 'Sell', 'Gov', 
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
                        currency_usd_to_vnd, created = CurrencyUSDToVND.objects.get_or_create(
                            date=row['Date'],
                            vcb_cash_buying=row['Cash'],
                            vcb_telegraphic_buying=row['Telegraphic'],
                            vcb_selling=row['Sell'],
                            gov_currency=row['Gov'],
                            gov_difference_with_vcb=row['Gov'] / row['Cash']
                        )
                       
                        currency_usd_to_vnd.save()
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
    def export_excel_currency_usd_to_vnd(request):
        try:
            currency_usd_to_vnd_datas = CurrencyUSDToVND.objects.all().order_by('date')
            target_timezone = timezone.get_current_timezone()
            data = []
            for currency_usd_to_vnd_data in currency_usd_to_vnd_datas:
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
                    'Date': format_date(currency_usd_to_vnd_data.date),
                    'Mua tiền mặt VCB': currency_usd_to_vnd_data.vcb_cash_buying,
                    'Mua chuyển khoản': currency_usd_to_vnd_data.vcb_telegraphic_buying,
                    'Bán VCB': currency_usd_to_vnd_data.vcb_selling,
                    'Tỷ giá nhà nước': currency_usd_to_vnd_data.gov_currency,
                    'Nhà nước chênh lệch với VCB': f"{float(currency_usd_to_vnd_data.gov_difference_with_vcb * 100):.2f}%",
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            )
            filename = f"currency_usd_to_vnd_data_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.xlsx"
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
                    'Date', 'Mua tiền mặt VCB', 'Mua chuyển khoản', 'Bán VCB', 'Tỷ giá nhà nước', 'Nhà nước chênh lệch với VCB',
                    'Δ', 'σ (Volatility)'
                ]
                
                for col, header in enumerate(headers, 1):
                    cell = worksheet.cell(row=1, column=col, value=header)
                    # Có thể thêm style cho header nếu cần
                    cell.font = openpyxl.styles.Font(bold=True)
                
                # Số phiên dùng để tính σ (Volatility) - giống file mẫu: G3:G19 (17 phiên)
                VOLATILITY_WINDOW = 17
                percent_alignment = openpyxl.styles.Alignment(horizontal='right')

                # Ghi dữ liệu từ DataFrame (bắt đầu từ dòng 2)
                if not df.empty:
                    for row_idx, row_data in enumerate(df.itertuples(), 2):
                        for col_idx, value in enumerate(row_data[1:], 1):  # Bỏ qua index
                            worksheet.cell(row=row_idx, column=col_idx, value=value)

                        # Cột G - Δ: % thay đổi giá mua tiền mặt VCB so với ngày trước (từ dòng 3)
                        if row_idx >= 3:
                            delta_cell = worksheet.cell(
                                row=row_idx, column=7,
                                value=f"=B{row_idx}/B{row_idx - 1}-1"
                            )
                            delta_cell.number_format = '0.00%'
                            delta_cell.alignment = percent_alignment

                        # Cột H - σ (Volatility): độ lệch chuẩn của Δ trong cửa sổ trượt
                        # VOLATILITY_WINDOW dòng gần nhất, quy đổi theo năm (x sqrt(252))
                        start_row = row_idx - VOLATILITY_WINDOW + 1
                        if start_row >= 3:
                            sigma_cell = worksheet.cell(
                                row=row_idx, column=8,
                                value=f"=_xlfn.STDEV.S(G{start_row}:G{row_idx})*SQRT(252)"
                            )
                            sigma_cell.number_format = '0.00%'
                            sigma_cell.alignment = percent_alignment
            
            return response
            
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Export Excel thất bại: {str(e)}'
            }, status=400)

class CurrencyUSDToBRLView:
    @login_required(login_url="login_cms")
    def list_currency_usd_to_brl(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = CurrencyUSDToBRL.objects.all().order_by('-date')
        
        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'currency/currency_usd_to_brl_list.html', context)
    
    @login_required(login_url="login_cms")
    def create_currency_usd_to_brl(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                brl_buy = float(request.POST.get('brl_buy')) if request.POST.get('brl_buy') else None
                brl_sell = float(request.POST.get('brl_sell')) if request.POST.get('brl_sell') else None

                data = CurrencyUSDToBRL(
                    date=input_date,
                    brl_buy=brl_buy,
                    brl_sell=brl_sell,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-currency-usd-to-brl')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/currency_usd_to_brl_create.html')
    @login_required(login_url="login_cms")
    def update_currency_usd_to_brl(request, pk):
        data = get_object_or_404(CurrencyUSDToBRL, pk=pk)
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                brl_buy = float(request.POST.get('brl_buy')) if request.POST.get('brl_buy') else None
                brl_sell = float(request.POST.get('brl_sell')) if request.POST.get('brl_sell') else None

                data.date = input_date
                data.brl_buy = brl_buy
                data.brl_sell = brl_sell

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-currency-usd-to-brl')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)  
        
        return render(request, 'currency/currency_usd_to_brl_update.html', {'data': data})

    @login_required(login_url="login_cms")
    def delete_currency_usd_to_brl(request, pk):
        data = get_object_or_404(CurrencyUSDToBRL, pk=pk)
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
    def import_excel_currency_usd_to_brl(request):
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
                    'Date', 'Buy', 'Sell'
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
                        currency_usd_to_brl, created = CurrencyUSDToBRL.objects.get_or_create(
                            date=row['Date'],
                            brl_buy=row['Buy'],
                            brl_sell=row['Sell'],
                        )
                       
                        currency_usd_to_brl.save()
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
    def export_excel_currency_usd_to_brl(request):
        try:
            currency_usd_to_brl_datas = CurrencyUSDToBRL.objects.all().order_by('date')
            target_timezone = timezone.get_current_timezone()
            data = []
            for currency_usd_to_brl_data in currency_usd_to_brl_datas:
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
                    'Date': format_date(currency_usd_to_brl_data.date),
                    'BRL buy': currency_usd_to_brl_data.brl_buy,
                    'BRL sell': currency_usd_to_brl_data.brl_sell,
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='text/csv; charset=utf-8',
            )
            filename = f"currency_usd_to_brl_data_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.csv"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo CSV file với cấu trúc giống file mẫu
            response.write('\ufeff')
            writer = csv.writer(response)

            # Dòng 1: Headers
            headers = [
                'Date', 'BRL buy', 'BRL sell'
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

class DomesticCoffeePriceView:
    @login_required(login_url="login_cms")
    def list_domestic_coffee_price(request):
        per_page_options = [10, 25, 50, 100]
        per_page = request.GET.get('per_page', 50)

        datas = DomesticCoffeePrice.objects.all().order_by('-date')

        paginator = Paginator(datas, per_page)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'datas': page_obj,
            'per_page_options': per_page_options,
            'per_page': int(per_page),
        }
        return render(request, 'coffee_price/domestic_coffee_price_list.html', context)
    
    @login_required(login_url="login_cms")
    def create_domestic_coffee_price(request):
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                brazil = float(request.POST.get('brazil'))
                vn_dak_lak = float(request.POST.get('vn_dak_lak'))
                vn_gia_lai = float(request.POST.get('vn_gia_lai'))
                vn_lam_dong = float(request.POST.get('vn_lam_dong'))
                vn_dak_nong = float(request.POST.get('vn_dak_nong'))

                data = DomesticCoffeePrice(
                    date=input_date,
                    brazil=brazil,
                    vn_dak_lak=vn_dak_lak,
                    vn_gia_lai=vn_gia_lai,
                    vn_lam_dong=vn_lam_dong,
                    vn_dak_nong=vn_dak_nong,
                )
                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Thêm thành công!',
                    'redirect': reverse('list-domestic-coffee-price')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi thêm: {str(e)}'
                }, status=400)  
        
        return render(request, 'coffee_price/domestic_coffee_price_create.html')

    @login_required(login_url="login_cms")
    def update_domestic_coffee_price(request, pk):
        data = get_object_or_404(DomesticCoffeePrice, pk=pk)
        if request.method == 'POST':
            try:
                # Lấy dữ liệu từ request.POST
                date_str = request.POST.get('date')
                # 1. Chuyển string thành object datetime "aware" (có múi giờ)
                input_date = timezone.make_aware(datetime.datetime.strptime(date_str, '%Y-%m-%d'))
                brazil = float(request.POST.get('brazil')) if request.POST.get('brazil') else None
                vn_dak_lak = float(request.POST.get('vn_dak_lak')) if request.POST.get('vn_dak_lak') else None
                vn_gia_lai = float(request.POST.get('vn_gia_lai')) if request.POST.get('vn_gia_lai') else None
                vn_lam_dong = float(request.POST.get('vn_lam_dong')) if request.POST.get('vn_lam_dong') else None
                vn_dak_nong = float(request.POST.get('vn_dak_nong')) if request.POST.get('vn_dak_nong') else None

                data.date = input_date
                data.brazil = brazil
                data.vn_dak_lak = vn_dak_lak
                data.vn_gia_lai = vn_gia_lai
                data.vn_lam_dong = vn_lam_dong
                data.vn_dak_nong = vn_dak_nong

                data.save()
                return JsonResponse({
                    'status': 'success',
                    'message': 'Cập nhật thành công!',
                    'redirect': reverse('list-domestic-coffee-price')
                })
            except Exception as e:
                print("Error:", str(e))
                return JsonResponse({
                    'status': 'error',
                    'message': f'Lỗi khi cập nhật: {str(e)}'
                }, status=400)  
        
        return render(request, 'coffee_price/domestic_coffee_price_update.html', {'data': data})

    @login_required(login_url="login_cms")
    def delete_domestic_coffee_price(request, pk):
        data = get_object_or_404(DomesticCoffeePrice, pk=pk)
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
    def import_excel_domestic_coffee_price(request):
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
                    'Date', 'Brazil', 'Daklak', 'Gialai', 'Lamdong', 'Daknong'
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
                        domestic_coffee_price, created = DomesticCoffeePrice.objects.get_or_create(
                            date=row['Date'],
                            brazil=row['Brazil'],
                            vn_dak_lak=row['Daklak'],
                            vn_gia_lai=row['Gialai'],
                            vn_lam_dong=row['Lamdong'],
                            vn_dak_nong=row['Daknong'],
                        )
                       
                        domestic_coffee_price.save()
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

    # Mapping: key trong prices -> history[].prices của API  ->  field trong model DomesticCoffeePrice
    UGANDA_API_URL = 'https://ugandacoffeeprices.com/data/market-data.json'
    UGANDA_FIELD_MAPPING = {
        'screen_18': 'uganda_screen_18',
        'screen_15': 'uganda_screen_15',
        'screen_12': 'uganda_screen_12',
        'bugisu_aa': 'uganda_bugisu_aa',
        'bugisu_a': 'uganda_bugisu_a',
        'bugisu_pb': 'uganda_bugisu_pb',
        'bugisu_b': 'uganda_bugisu_b',
        'wugar': 'uganda_wugar',
        'drugar': 'uganda_drugar',
        'kiboko': 'uganda_kiboko',
        'faq': 'uganda_faq',
        'arabica_parchment': 'uganda_arabica_parchment',
    }

    @login_required(login_url="login_cms")
    def sync_uganda_coffee_price(request):
        if request.method != 'POST':
            return JsonResponse({
                'status': 'error',
                'message': 'Phương thức không được hỗ trợ'
            }, status=405)
        try:
            # 1. Gọi API lấy dữ liệu giá cà phê Uganda
            api_response = requests.get(
                DomesticCoffeePriceView.UGANDA_API_URL,
                headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'},
                timeout=30,
            )
            api_response.raise_for_status()
            history = (api_response.json().get('prices') or {}).get('history') or []

            if not history:
                return JsonResponse({
                    'status': 'warning',
                    'message': 'API không trả về dữ liệu history nào',
                })

            created_count = 0
            updated_count = 0
            error_count = 0
            errors = []

            # 2. Duyệt từng ngày trong history: timestamp -> date, prices -> các field uganda_*
            for index, item in enumerate(history):
                try:
                    timestamp = item.get('timestamp')
                    prices = item.get('prices') or {}
                    if not timestamp:
                        raise ValueError('Thiếu timestamp')

                    # Chuyển timestamp (ISO, UTC) sang ngày theo múi giờ hiện tại của hệ thống
                    parsed_timestamp = datetime.datetime.fromisoformat(timestamp)
                    if timezone.is_aware(parsed_timestamp):
                        parsed_timestamp = timezone.localtime(parsed_timestamp)
                    record_date = parsed_timestamp.date()

                    # Chỉ cập nhật các field có trong dữ liệu trả về, không đụng tới các field khác
                    defaults = {}
                    for api_key, model_field in DomesticCoffeePriceView.UGANDA_FIELD_MAPPING.items():
                        if api_key in prices:
                            value = prices.get(api_key)
                            defaults[model_field] = float(value) if value is not None else None

                    _, created = DomesticCoffeePrice.objects.update_or_create(
                        date=record_date,
                        defaults=defaults,
                    )
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

                except Exception as e:
                    error_count += 1
                    errors.append(f"Dòng {index + 1}: {str(e)}")

            message = f'Đồng bộ Uganda: tạo mới {created_count}, cập nhật {updated_count}, lỗi {error_count}.'
            return JsonResponse({
                'status': 'success' if error_count == 0 else 'warning',
                'message': message,
                'created_count': created_count,
                'updated_count': updated_count,
                'error_count': error_count,
                'errors': errors,
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Lỗi khi lấy dữ liệu Uganda: {str(e)}'
            }, status=400)

    @login_required(login_url="login_cms")
    def export_excel_domestic_coffee_price(request):
        try:
            domestic_coffee_price_datas = DomesticCoffeePrice.objects.all().order_by('date')
            target_timezone = timezone.get_current_timezone()
            data = []
            for domestic_coffee_price_data in domestic_coffee_price_datas:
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
                    'Date': format_date(domestic_coffee_price_data.date),
                    'Brazil': domestic_coffee_price_data.brazil,
                    'Daklak': domestic_coffee_price_data.vn_dak_lak,
                    'Gialai': domestic_coffee_price_data.vn_gia_lai,
                    'Lamdong': domestic_coffee_price_data.vn_lam_dong,
                    'Daknong': domestic_coffee_price_data.vn_dak_nong,
                    'Uganda Screen 18': domestic_coffee_price_data.uganda_screen_18,
                    'Uganda Screen 15': domestic_coffee_price_data.uganda_screen_15,
                    'Uganda Screen 12': domestic_coffee_price_data.uganda_screen_12,
                    'Uganda Bugisu AA': domestic_coffee_price_data.uganda_bugisu_aa,
                    'Uganda Bugisu A': domestic_coffee_price_data.uganda_bugisu_a,
                    'Uganda Bugisu PB': domestic_coffee_price_data.uganda_bugisu_pb,
                    'Uganda Bugisu B': domestic_coffee_price_data.uganda_bugisu_b,
                    'Uganda Wugar': domestic_coffee_price_data.uganda_wugar,
                    'Uganda Drugar': domestic_coffee_price_data.uganda_drugar,
                    'Uganda Kiboko': domestic_coffee_price_data.uganda_kiboko,
                    'Uganda FAQ': domestic_coffee_price_data.uganda_faq,
                    'Uganda Arabica Parchment': domestic_coffee_price_data.uganda_arabica_parchment,
                })
            
            df = pd.DataFrame(data)
            # Tạo HTTP response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            )
            filename = f"domestic_coffee_price_data_{datetime.datetime.now().strftime('%Y_%m_%d_%H_%M')}.xlsx"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            # Tạo Excel file với cấu trúc giống file mẫu
            with pd.ExcelWriter(response, engine='openpyxl') as writer:
                # Tạo workbook
                workbook = writer.book
                
                worksheet = workbook.create_sheet("Data", 0)
                
                # Xóa sheet mặc định nếu có
                if 'Sheet' in workbook.sheetnames:
                    del workbook['Sheet']
                
                # Dòng 1: Headers
                headers = [
                    'Date', 'Brazil', 'Daklak', 'Gialai', 'Lamdong', 'Daknong',
                    'Uganda Screen 18', 'Uganda Screen 15', 'Uganda Screen 12',
                    'Uganda Bugisu AA', 'Uganda Bugisu A', 'Uganda Bugisu PB', 'Uganda Bugisu B',
                    'Uganda Wugar', 'Uganda Drugar', 'Uganda Kiboko', 'Uganda FAQ',
                    'Uganda Arabica Parchment',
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
 