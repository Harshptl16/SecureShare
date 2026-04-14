from django.urls import path
from .views import upload_view,download_view,dashboard
urlpatterns=[
path('',upload_view),
path('dashboard/',dashboard,name='dashboard'),
path('download/<uuid:file_id>/',download_view),
]
