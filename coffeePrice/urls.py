from django.urls import path

from .views_coffee_diff import CoffeeDiffView
from .views_pepper import PepperView
from .views_fertilizer import FertilizerView
from .views_petrol import PetrolView

from .views import CurrencyUSDToVNDView, CurrencyUSDToBRLView, DomesticCoffeePriceView

from .views_exchange_rate import ExchangeRateView
from .api import GetExchangeRate

urlpatterns = [
    path('list-currency-usd-to-vnd/', CurrencyUSDToVNDView.list_currency_usd_to_vnd, name='list-currency-usd-to-vnd'),
    path('currency-usd-to-vnd/create/', CurrencyUSDToVNDView.create_currency_usd_to_vnd, name='currency-usd-to-vnd-create'),
    path('currency-usd-to-vnd/import-excel/', CurrencyUSDToVNDView.import_excel_currency_usd_to_vnd, name='currency-usd-to-vnd-import-excel'),
    path('currency-usd-to-vnd/export-excel/', CurrencyUSDToVNDView.export_excel_currency_usd_to_vnd, name='currency-usd-to-vnd-export-excel'),
    path('<pk>/currency-usd-to-vnd/delete/', CurrencyUSDToVNDView.delete_currency_usd_to_vnd, name='currency-usd-to-vnd-delete'),
    
    path('list-domestic-coffee-price/', DomesticCoffeePriceView.list_domestic_coffee_price, name='list-domestic-coffee-price'),
    path('domestic-coffee-price/create/', DomesticCoffeePriceView.create_domestic_coffee_price, name='domestic-coffee-price-create'),
    path('domestic-coffee-price/update/<pk>', DomesticCoffeePriceView.update_domestic_coffee_price, name='domestic-coffee-price-update'),
    path('domestic-coffee-price/import-excel/', DomesticCoffeePriceView.import_excel_domestic_coffee_price, name='domestic-coffee-price-import-excel'),
    path('domestic-coffee-price/export-excel/', DomesticCoffeePriceView.export_excel_domestic_coffee_price, name='domestic-coffee-price-export-excel'),
    path('domestic-coffee-price/sync-uganda/', DomesticCoffeePriceView.sync_uganda_coffee_price, name='domestic-coffee-price-sync-uganda'),
    path('<pk>/domestic-coffee-price/delete/', DomesticCoffeePriceView.delete_domestic_coffee_price, name='domestic-coffee-price-delete'),

    path('list-currency/', ExchangeRateView.list_currency, name='list-currency'),
    path('currency/create/', ExchangeRateView.create_currency, name='currency-create'),
    path('currency/import-excel/', ExchangeRateView.import_excel_currency, name='currency-import-excel'),
    path('currency/update/<pk>', ExchangeRateView.update_currency, name='currency-update'),
    path('<pk>/currency/delete/', ExchangeRateView.delete_currency, name='currency-delete'),

    path('list-country/', ExchangeRateView.list_country, name='list-country'),
    path('country/create/', ExchangeRateView.create_country, name='country-create'),
    path('country/import-excel/', ExchangeRateView.import_excel_country, name='country-import-excel'),
    path('country/update/<pk>', ExchangeRateView.update_country, name='country-update'),
    path('<pk>/country/delete/', ExchangeRateView.delete_country, name='country-delete'),

    path('get-exchange-rate/', GetExchangeRate.as_view(), name='get-exchange-rate'),
    path('list-exchange-rate/', ExchangeRateView.list_exchange_rate, name='list-exchange-rate'),
    path('export-exchange-rate/', ExchangeRateView.export_exchange_rate, name='export-exchange-rate'),

    path('list-coffee-diff/', CoffeeDiffView.list_coffee_diff, name='list-coffee-diff'),
    path('coffee-diff/create/', CoffeeDiffView.create_coffee_diff, name='coffee-diff-create'),
    path('coffee-diff/update/<pk>', CoffeeDiffView.update_coffee_diff, name='coffee-diff-update'),
    path('<pk>/coffee-diff/delete/', CoffeeDiffView.delete_coffee_diff, name='coffee-diff-delete'),
    path('coffee-diff/export-excel/', CoffeeDiffView.export_excel_coffee_diff, name='coffee-diff-export-excel'),

    path('list-pepper/', PepperView.list_pepper, name='list-pepper'),
    path('pepper/create/', PepperView.create_pepper, name='pepper-create'),
    path('pepper/update/<pk>', PepperView.update_pepper, name='pepper-update'),
    path('<pk>/pepper/delete/', PepperView.delete_pepper, name='pepper-delete'),
    path('pepper/export-excel/', PepperView.export_excel_pepper, name='pepper-export-excel'),

    path('list-fertilizer/', FertilizerView.list_fertilizer, name='list-fertilizer'),
    path('fertilizer/create/', FertilizerView.create_fertilizer, name='fertilizer-create'),
    path('fertilizer/update/<pk>', FertilizerView.update_fertilizer, name='fertilizer-update'),
    path('<pk>/fertilizer/delete/', FertilizerView.delete_fertilizer, name='fertilizer-delete'),
    path('fertilizer/export-excel/', FertilizerView.export_excel_fertilizer, name='fertilizer-export-excel'),

    path('list-petrol/', PetrolView.list_petrol, name='list-petrol'),
    path('petrol/create/', PetrolView.create_petrol, name='petrol-create'),
    path('petrol/update/<pk>', PetrolView.update_petrol, name='petrol-update'),
    path('<pk>/petrol/delete/', PetrolView.delete_petrol, name='petrol-delete'),
    path('petrol/export-excel/', PetrolView.export_excel_petrol, name='petrol-export-excel'),
]
