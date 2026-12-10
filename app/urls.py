from django.urls import path
from . import views

urlpatterns =[
    path('', views.Index, name='Index'),
    path('MainMenu', views.MainMenu, name='MainMenu'),
    path('CustomerManagementMenu', views.CustomerManagementMenu, name='CustomerManagementMenu'),
    path('CustomerList', views.CustomerList, name='CustomerList'),
    path('CustomerSearch', views.CustomerSearch, name='CustomerSearch'),
    path('CustomerRegist', views.CustomerRegist, name='CustomerRegist'),
    path('CustomerDelete', views.CustomerDelete, name='CustomerDelete'),
    path('CustomerDeleteResult/<str:customer_code>', views.CustomerDeleteResult, name='CustomerDeleteResult'),
    path('CustomerUpdate', views.CustomerUpdate, name='CustomerUpdate'),
    path('CustomerUpdateResult/<str:customer_code>', views.CustomerUpdateResult, name='CustomerUpdateResult'),
    path('Login', views.Login, name='Login'),
    path('Logout', views.Logout, name='Logout'),
]