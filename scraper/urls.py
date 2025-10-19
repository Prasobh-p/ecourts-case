from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name='home'),


    path('search-case/', views.search_case, name='search_case'),
    path('download-cause-list/', views.download_cause_list, name='download_cause_list'),


    path('download-case-pdf/', views.download_case_pdf, name='download_case_pdf'),
    path('download-cause-list-file/', views.download_cause_list_file, name='download_cause_list_file'),


    path('search-logs/', views.search_logs, name='search_logs'),


    path('api/search-case/', views.api_search_case, name='api_search_case'),
    path('api/download-cause-list/', views.api_download_cause_list, name='api_download_cause_list'),

    path('api/states/', views.api_states, name='api_states'),
    path('api/districts/', views.api_districts, name='api_districts'),
    path('api/complexes/', views.api_complexes, name='api_complexes'),
]