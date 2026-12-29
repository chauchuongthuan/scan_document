from django.urls import path

from .views import OHLCDataKCDailyView, OHLCDataRCDailyView, ImpliedVolatilityView, OpenGapView
from .views_may import OHLCDataKCKDailyView, OHLCDataRCKDailyView
from .views_july import OHLCDataKCNDailyView, OHLCDataRCNDailyView
from .views_sep import OHLCDataKCUDailyView, OHLCDataRCUDailyView
from .views_nov_dec import OHLCDataKCZDailyView, OHLCDataRCXDailyView, OHLCDataRCFDailyView
from .views_1 import OHLCDataKC1DailyView, OHLCDataRC1DailyView
from .views_tvc_weekly import US10Y_US02YWeeklyView, VN10Y_VN02YWeeklyView
urlpatterns = [
    path('kc/', OHLCDataKCDailyView.list_data_kc, name='daily-ohlc-kc-list'),
    path('kc/create/', OHLCDataKCDailyView.create_data_kc, name='daily-ohlc-kc-create'),
    path('kc/import-excel/', OHLCDataKCDailyView.import_excel_kc, name='daily-ohlc-kc-import-excel'),
    path('kc/export-excel/', OHLCDataKCDailyView.export_excel, name='daily-ohlc-kc-export-excel'),
    path('<pk>/kc/delete/', OHLCDataKCDailyView.delete_data_kc, name='daily-ohlc-kc-delete'),

    path('rc/', OHLCDataRCDailyView.list_data_rc, name='daily-ohlc-rc-list'),
    path('rc/create/', OHLCDataRCDailyView.create_data_rc, name='daily-ohlc-rc-create'),
    path('rc/import-excel/', OHLCDataRCDailyView.import_excel_rc, name='daily-ohlc-rc-import-excel'),
    path('rc/export-excel/', OHLCDataRCDailyView.export_excel, name='daily-ohlc-rc-export-excel'),
    path('<pk>/rc/delete/', OHLCDataRCDailyView.delete_data_rc, name='daily-ohlc-rc-delete'),

    path('kck/', OHLCDataKCKDailyView.list_data_kck, name='daily-ohlc-kck-list'),
    path('kck/create/', OHLCDataKCKDailyView.create_data_kck, name='daily-ohlc-kck-create'),
    path('kck/import-excel/', OHLCDataKCKDailyView.import_excel_kck, name='daily-ohlc-kck-import-excel'),
    path('kck/export-excel/', OHLCDataKCKDailyView.export_excel, name='daily-ohlc-kck-export-excel'),
    path('<pk>/kck/delete/', OHLCDataKCKDailyView.delete_data_kck, name='daily-ohlc-kck-delete'),

    path('rck/', OHLCDataRCKDailyView.list_data_rck, name='daily-ohlc-rck-list'),
    path('rck/create/', OHLCDataRCKDailyView.create_data_rck, name='daily-ohlc-rck-create'),
    path('rck/import-excel/', OHLCDataRCKDailyView.import_excel_rck, name='daily-ohlc-rck-import-excel'),
    path('rck/export-excel/', OHLCDataRCKDailyView.export_excel, name='daily-ohlc-rck-export-excel'),
    path('<pk>/rck/delete/', OHLCDataRCKDailyView.delete_data_rck, name='daily-ohlc-rck-delete'),

    path('kcn/', OHLCDataKCNDailyView.list_data_kcn, name='daily-ohlc-kcn-list'),
    path('kcn/create/', OHLCDataKCNDailyView.create_data_kcn, name='daily-ohlc-kcn-create'),
    path('kcn/import-excel/', OHLCDataKCNDailyView.import_excel_kcn, name='daily-ohlc-kcn-import-excel'),
    path('kcn/export-excel/', OHLCDataKCNDailyView.export_excel, name='daily-ohlc-kcn-export-excel'),
    path('<pk>/kcn/delete/', OHLCDataKCNDailyView.delete_data_kcn, name='daily-ohlc-kcn-delete'),

    path('rcn/', OHLCDataRCNDailyView.list_data_rcn, name='daily-ohlc-rcn-list'),
    path('rcn/create/', OHLCDataRCNDailyView.create_data_rcn, name='daily-ohlc-rcn-create'),
    path('rcn/import-excel/', OHLCDataRCNDailyView.import_excel_rcn, name='daily-ohlc-rcn-import-excel'),
    path('rcn/export-excel/', OHLCDataRCNDailyView.export_excel, name='daily-ohlc-rcn-export-excel'),
    path('<pk>/rcn/delete/', OHLCDataRCNDailyView.delete_data_rcn, name='daily-ohlc-rcn-delete'),

    path('kcu/', OHLCDataKCUDailyView.list_data_kcu, name='daily-ohlc-kcu-list'),
    path('kcu/create/', OHLCDataKCUDailyView.create_data_kcu, name='daily-ohlc-kcu-create'),
    path('kcu/import-excel/', OHLCDataKCUDailyView.import_excel_kcu, name='daily-ohlc-kcu-import-excel'),
    path('kcu/export-excel/', OHLCDataKCUDailyView.export_excel, name='daily-ohlc-kcu-export-excel'),
    path('<pk>/kcu/delete/', OHLCDataKCUDailyView.delete_data_kcu, name='daily-ohlc-kcu-delete'),

    path('rcu/', OHLCDataRCUDailyView.list_data_rcu, name='daily-ohlc-rcu-list'),
    path('rcu/create/', OHLCDataRCUDailyView.create_data_rcu, name='daily-ohlc-rcu-create'),
    path('rcu/import-excel/', OHLCDataRCUDailyView.import_excel_rcu, name='daily-ohlc-rcu-import-excel'),
    path('rcu/export-excel/', OHLCDataRCUDailyView.export_excel, name='daily-ohlc-rcu-export-excel'),
    path('<pk>/rcu/delete/', OHLCDataRCUDailyView.delete_data_rcu, name='daily-ohlc-rcu-delete'),

    path('kcz/', OHLCDataKCZDailyView.list_data_kcz, name='daily-ohlc-kcz-list'),
    path('kcz/create/', OHLCDataKCZDailyView.create_data_kcz, name='daily-ohlc-kcz-create'),
    path('kcz/import-excel/', OHLCDataKCZDailyView.import_excel_kcz, name='daily-ohlc-kcz-import-excel'),
    path('kcz/export-excel/', OHLCDataKCZDailyView.export_excel, name='daily-ohlc-kcz-export-excel'),
    path('<pk>/kcz/delete/', OHLCDataKCZDailyView.delete_data_kcz, name='daily-ohlc-kcz-delete'),

    path('rcx/', OHLCDataRCXDailyView.list_data_rcx, name='daily-ohlc-rcx-list'),
    path('rcx/create/', OHLCDataRCXDailyView.create_data_rcx, name='daily-ohlc-rcx-create'),
    path('rcx/import-excel/', OHLCDataRCXDailyView.import_excel_rcx, name='daily-ohlc-rcx-import-excel'),
    path('rcx/export-excel/', OHLCDataRCXDailyView.export_excel, name='daily-ohlc-rcx-export-excel'),
    path('<pk>/rcx/delete/', OHLCDataRCXDailyView.delete_data_rcx, name='daily-ohlc-rcx-delete'),

    path('rcf/', OHLCDataRCFDailyView.list_data_rcf, name='daily-ohlc-rcf-list'),
    path('rcf/create/', OHLCDataRCFDailyView.create_data_rcf, name='daily-ohlc-rcf-create'),
    path('rcf/import-excel/', OHLCDataRCFDailyView.import_excel_rcf, name='daily-ohlc-rcf-import-excel'),
    path('rcf/export-excel/', OHLCDataRCFDailyView.export_excel, name='daily-ohlc-rcf-export-excel'),
    path('<pk>/rcf/delete/', OHLCDataRCFDailyView.delete_data_rcf, name='daily-ohlc-rcf-delete'),

    path('iv/', ImpliedVolatilityView.list_data_iv, name='daily-iv-list'),
    path('iv/create/', ImpliedVolatilityView.create_data_iv, name='daily-iv-create'),
    path('iv/import-excel/', ImpliedVolatilityView.import_excel_iv, name='daily-iv-import-excel'),
    path('iv/export-excel/', ImpliedVolatilityView.export_excel, name='daily-iv-export-excel'),
    path('iv/barchart/<str:product>/', ImpliedVolatilityView.export_barchart_options, name='daily-iv-barchart-export'),
    path('<pk>/iv/delete/', ImpliedVolatilityView.delete_data_iv, name='daily-iv-delete'),

    path('us10y-us02y/', US10Y_US02YWeeklyView.list_data_us10y_us02y, name='us10y-us02y-list'),
    path('us10y-us02y/export-excel/', US10Y_US02YWeeklyView.export_excel, name='us10y-us02y-export-excel'),
    path('<pk>/us10y-us02y/delete/', US10Y_US02YWeeklyView.delete_data_us10y_us02y, name='us10y-us02y-delete'),

    path('vn10y-vn02y/', VN10Y_VN02YWeeklyView.list_data_vn10y_vn02y, name='vn10y-vn02y-list'),
    path('vn10y-vn02y/export-excel/', VN10Y_VN02YWeeklyView.export_excel, name='vn10y-vn02y-export-excel'),
    path('<pk>/vn10y-vn02y/delete/', VN10Y_VN02YWeeklyView.delete_data_vn10y_vn02y, name='vn10y-vn02y-delete'),

    path('kc1/', OHLCDataKC1DailyView.list_data_kc1, name='daily-ohlc-kc1-list'),
    path('kc1/create/', OHLCDataKC1DailyView.create_data_kc1, name='daily-ohlc-kc1-create'),
    path('kc1/import-excel/', OHLCDataKC1DailyView.import_excel_kc1, name='daily-ohlc-kc1-import-excel'),
    path('kc1/export-excel/', OHLCDataKC1DailyView.export_excel, name='daily-ohlc-kc1-export-excel'),
    path('<pk>/kc1/delete/', OHLCDataKC1DailyView.delete_data_kc1, name='daily-ohlc-kc1-delete'),

    path('rc1/', OHLCDataRC1DailyView.list_data_rc1, name='daily-ohlc-rc1-list'),
    path('rc1/create/', OHLCDataRC1DailyView.create_data_rc1, name='daily-ohlc-rc1-create'),
    path('rc1/import-excel/', OHLCDataRC1DailyView.import_excel_rc1, name='daily-ohlc-rc1-import-excel'),
    path('rc1/export-excel/', OHLCDataRC1DailyView.export_excel, name='daily-ohlc-rc1-export-excel'),
    path('<pk>/rc1/delete/', OHLCDataRC1DailyView.delete_data_rc1, name='daily-ohlc-rc1-delete'),

    path('open-gap/', OpenGapView.calculate_open_gap, name='open-gap'),
]
