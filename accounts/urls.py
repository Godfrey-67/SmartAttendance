from django.urls import path
from .views import (
    RegisterView, LoginView, GenerateSessionTokenView, 
    VerifyAttendanceView, StudentAttendanceHistoryView, 
    LecturerRosterView, ExportAttendanceExcelView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    
    # Changed underscores to hyphens to fix the 404 errors:
    path('generate-session/', GenerateSessionTokenView.as_view(), name='generate_token'),
    path('verify-attendance/', VerifyAttendanceView.as_view(), name='verify_attendance'),
    path('student-history/', StudentAttendanceHistoryView.as_view(), name='student_history'),
    path('lecturer-roster/', LecturerRosterView.as_view(), name='lecturer_roster'),
    path('export-excel/', ExportAttendanceExcelView.as_view(), name='export_excel'),
]