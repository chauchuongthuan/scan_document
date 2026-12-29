from django.urls import path

from .views import RCOpenGapCalculatorView
urlpatterns = [
    path('rc/', RCOpenGapCalculatorView.post, name='rc-open-gap-calculator'),
]
