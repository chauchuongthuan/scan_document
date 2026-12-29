import requests
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from .models import Currency, ExchangeRate
from datetime import datetime, timedelta
from django.utils import timezone

today = datetime.now().date()
yesterday = today - timedelta(days=1)

class GetExchangeRate(APIView):
    def get(self, request):
        try:
            records_to_upsert = []
            currencies_to_exchange = Currency.objects.exclude(code='USD')

            yesterday_str = yesterday.strftime('%Y-%m-%d')
            today_str = today.strftime('%Y-%m-%d')

            session = requests.Session()

            for currency in currencies_to_exchange:
                url = f"https://public-api.corporatefxservices.com/cc-api/currencies?base=USD&quote={currency.code}&data_type=general_currency_pair&start_date={yesterday_str}&end_date={today_str}"
                
                try:
                    response = session.get(url, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        
                        response_list = data.get("response", [])
                        if response_list:
                            item = response_list[0]
                            records_to_upsert.append(
                                ExchangeRate(
                                    date=today_str,
                                    base_currency_id='USD',
                                    target_currency=currency,
                                    buy_rate=item.get("average_ask"),
                                    sell_rate=item.get("average_bid")
                                )
                            )
                except requests.RequestException:
                    continue

            # Bulk create / Upsert vào database
            if records_to_upsert:
                ExchangeRate.objects.bulk_create(
                    records_to_upsert,
                    update_conflicts=True,
                    update_fields=['buy_rate', 'sell_rate'],
                    unique_fields=['date', 'base_currency', 'target_currency']
                )

            return Response({
                'status': 'success',
                'message': 'Đã cập nhật tỷ giá thành công'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'status': 'error',
                'message': f"Đã xảy ra lỗi trong quá trình xử lý: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
 