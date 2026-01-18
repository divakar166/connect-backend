from django.urls import path
from . import views

urlpatterns = [
    path('add-job', views.add_job, name='add-job'),
    path('', views.get_all_jobs, name='get-all-jobs'),
    path('recruiter', views.get_jobs_by_recruiter, name='get-jobs-by-recruiter'),
    path('job-id/<str:job_id>', views.get_job_by_id, name='get-job-by-id'),
    path('latest', views.get_latest_jobs, name='get-latest-jobs'),
    path('recruiter/count', views.get_job_count_by_recruiter, name='get-job-count'),
    path('<uuid:id>/update/', views.update_job, name='update-job'),
    path('<uuid:id>/delete/', views.delete_job, name='delete-job'),
]
