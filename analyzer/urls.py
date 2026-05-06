from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('analyze-face/', views.analyze_face_view, name='analyze_face'),
    path('analyze-audio/', views.analyze_audio_view, name='analyze_audio'),
    path('result/', views.get_result, name='result'),
]
