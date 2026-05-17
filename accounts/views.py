import time
import hashlib
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from django.contrib.auth import authenticate
from django.http import HttpResponse

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework.authtoken.models import Token

from .models import User, AttendanceRecord
from .serializers import UserRegisterSerializer

# ==========================================
# 1. USER IDENTITY REGISTRATION NODE
# ==========================================
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==========================================
# 2. USER AUTHENTICATION GATEWAY (LOGIN)
# ==========================================
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        user = authenticate(username=email, password=password)
        if user is not None:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "token": token.key,
                "role": user.role,
                "full_name": user.full_name
            }, status=status.HTTP_200_OK)
        
        return Response({"error": "Invalid credentials provided."}, status=status.HTTP_401_UNAUTHORIZED)


# ==========================================
# 3. CRYPTOGRAPHIC BEACON SESSION GENERATOR
# ==========================================
class GenerateSessionTokenView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        course_code = request.data.get('course_code', 'CS-301')
        timestamp = int(time.time())
        time_bucket = timestamp - (timestamp % 15) 
        
        secret_salt = "SmartAttendanceSystemToken2026"
        raw_signature = f"{course_code}-{time_bucket}-{secret_salt}"
        secure_hash = hashlib.sha256(raw_signature.encode()).hexdigest()
        
        return Response({
            "course_code": course_code,
            "token": secure_hash,
            "expires_in": 15 - (timestamp % 15)
        }, status=status.HTTP_200_OK)


# ==========================================
# 4. ATTENDANCE SCAN TRANSACTION VERIFIER
# ==========================================
class VerifyAttendanceView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        scanned_token = request.data.get('token')
        course_code = request.data.get('course_code')
        student_email = request.data.get('email')

        if not scanned_token or not course_code or not student_email:
            return Response({"error": "Malformed payload packet."}, status=status.HTTP_400_BAD_REQUEST)

        timestamp = int(time.time())
        current_bucket = timestamp - (timestamp % 15)
        previous_bucket = current_bucket - 15
        
        secret_salt = "SmartAttendanceSystemToken2026"
        
        hash_current = hashlib.sha256(f"{course_code}-{current_bucket}-{secret_salt}".encode()).hexdigest()
        hash_previous = hashlib.sha256(f"{course_code}-{previous_bucket}-{secret_salt}".encode()).hexdigest()

        if scanned_token == hash_current or scanned_token == hash_previous:
            try:
                student_user = User.objects.get(email=student_email)
                
                AttendanceRecord.objects.create(
                    student=student_user,
                    course_code=course_code
                )
                
                return Response({
                    "status": "VERIFIED",
                    "message": f"Successfully logged into {course_code}.",
                    "timestamp": timestamp
                }, status=status.HTTP_200_OK)
                
            except User.DoesNotExist:
                return Response({"error": "Student node identification failed."}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            "status": "REJECTED",
            "error": "Expired or fraudulent security token sequence."
        }, status=status.HTTP_403_FORBIDDEN)


# ==========================================
# 5. STUDENT ATTENDANCE HISTORY FEED
# ==========================================
class StudentAttendanceHistoryView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        email = request.query_params.get('email')
        if not email:
            return Response({"error": "Missing student identification parameter."}, status=status.HTTP_400_BAD_REQUEST)
        
        records = AttendanceRecord.objects.filter(student__email=email)
        
        history_list = []
        for record in records:
            history_list.append({
                "course_code": record.course_code,
                "timestamp": record.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            })
            
        return Response({"history": history_list}, status=status.HTTP_200_OK)


# ==========================================
# 6. LECTURER LIVE ATTENDANCE ROSTER
# ==========================================
class LecturerRosterView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        course_code = request.query_params.get('course_code')
        if not course_code:
            return Response({"error": "Missing course code selection parameter."}, status=status.HTTP_400_BAD_REQUEST)
        
        records = AttendanceRecord.objects.filter(course_code=course_code)
        
        roster_list = []
        for record in records:
            roster_list.append({
                "student_name": record.student.full_name,
                "student_email": record.student.email,
                "timestamp": record.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            })
            
        return Response({"roster": roster_list}, status=status.HTTP_200_OK)


# ==========================================
# 7. EXCEL SPREADSHEET EXPORT DOCUMENT ENGINE
# ==========================================
class ExportAttendanceExcelView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        course_code = request.query_params.get('course_code', 'CS-301')
        
        records = AttendanceRecord.objects.filter(course_code=course_code).select_related('student')
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance Roster"
        ws.views.sheetView[0].showGridLines = True
        
        font_family = "Segoe UI"
        header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
        header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
        title_font = Font(name=font_family, size=16, bold=True, color="1E1B4B")
        regular_font = Font(name=font_family, size=10, color="333333")
        
        thin_side = Side(border_style="thin", color="E5E7EB")
        data_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
        
        ws['A1'] = f"Official Attendance Roster: {course_code}"
        ws['A1'].font = title_font
        ws.merge_cells('A1:C1')
        ws.row_dimensions[1].height = 30
        
        ws.append([]) 
        
        headers = ["Student Name", "Email Address", "Checked-In Timestamp"]
        ws.append(headers)
        
        ws.row_dimensions[3].height = 24
        for col_idx, text in enumerate(headers, start=1):
            cell = ws.cell(row=3, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="left", vertical="center")
            cell.border = data_border
            
        for record in records:
            row_data = [
                record.student.full_name,
                record.student.email,
                record.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            ]
            ws.append(row_data)
            
            current_row = ws.max_row
            ws.row_dimensions[current_row].height = 20
            for col_idx in range(1, 4):
                cell = ws.cell(row=current_row, column=col_idx)
                cell.font = regular_font
                cell.border = data_border
                cell.alignment = Alignment(vertical="center")

        for col in ws.columns:
            max_len = 0
            col_idx = col[0].column
            col_letter = get_column_letter(col_idx)
            
            for cell in col:
                if cell.row == 1:
                    continue
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = max(max_len + 4, 15)
            
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="Attendance_{course_code}.xlsx"'
        
        wb.save(response)
        return response