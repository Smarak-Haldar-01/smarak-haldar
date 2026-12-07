from django.urls import path
from . import views

app_name = 'portfolio'

urlpatterns = [
    path('', views.portfolio_home, name='home'),
    path('api/portfolio/', views.portfolio_api, name='api_portfolio'),
    path('api/contact/', views.contact_submit_api, name='api_contact'),
]
