from django.urls import path
from . import views

app_name = 'onlinecourse'
urlpatterns = [
    path('<int:course_id>/submission/<int:submission_id>/result/', views.show_exam_result, name='show_exam_result'),
    path('<int:course_id>/submit/', views.submit, name='submit'),
]
