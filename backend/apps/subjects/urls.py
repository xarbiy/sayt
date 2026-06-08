from django.urls import path
from . import views

urlpatterns = [
    path('',                            views.SubjectListView.as_view(),      name='subject-list'),
    path('mandatory/',                  views.MandatorySubjectsView.as_view(), name='mandatory-subjects'),
    path('main/',                       views.MainSubjectsView.as_view(),      name='main-subjects'),
    path('<int:pk>/',                   views.SubjectDetailView.as_view(),     name='subject-detail'),
    path('<int:subject_id>/topics/',    views.TopicListView.as_view(),         name='topic-list'),
    path('questions/',                  views.QuestionListView.as_view(),      name='question-list'),
]
