from django.urls import path
from . import views

urlpatterns = [
    path('',                views.ResultListView.as_view(),     name='result-list'),
    path('<int:pk>/',       views.ResultDetailView.as_view(),   name='result-detail'),
    path('progress/',       views.ProgressView.as_view(),       name='progress'),
    path('weak-topics/',    views.WeakTopicsView.as_view(),     name='weak-topics'),
    path('daily/',          views.DailyActivityView.as_view(),  name='daily-activity'),
]
