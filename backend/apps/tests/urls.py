from django.urls import path
from . import views

urlpatterns = [
    path('configs/',                            views.ExamConfigListView.as_view(),     name='exam-configs'),
    path('start/',                              views.StartTestView.as_view(),           name='test-start'),
    path('history/',                            views.MyTestHistoryView.as_view(),       name='test-history'),
    path('<int:pk>/',                           views.TestSessionDetailView.as_view(),   name='test-session'),
    path('<int:pk>/result/',                    views.TestResultDetailView.as_view(),    name='test-result'),
    path('<int:session_id>/answer/',            views.SubmitAnswerView.as_view(),        name='submit-answer'),
    path('<int:session_id>/finish/',            views.FinishTestView.as_view(),          name='test-finish'),
]
