from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Course, Enrollment, Attendance, UserProfile
from .forms import CustomSignupForm, CourseForm, AttendanceForm
from django.contrib.auth.models import User
from django import forms

# --- Authentication ---
def signup_view(request):
    if request.method == 'POST':
        form = CustomSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomSignupForm()
    return render(request, 'signup.html', {'form': form})

@login_required
def dashboard_view(request):
    user = request.user
    # Check if user has a profile (Safety check)
    try:
        role = user.userprofile.role
    except:
        role = 'Student' # Default fallback

    if role == 'Admin':
        return admin_dashboard(request)
    elif role == 'Master':
        return master_dashboard(request)
    else:
        return student_dashboard(request)

# --- 1. ADMIN Logic ---
def admin_dashboard(request):
    courses = Course.objects.all()
    masters = UserProfile.objects.filter(role='Master')
    students = UserProfile.objects.filter(role='Student')
    
    if request.method == 'POST':
        # Example: Quick Course Add logic could go here, 
        # but for now we just show the list
        pass
        
    return render(request, 'dashboard_admin.html', {
        'courses': courses, 'masters': masters, 'students': students
    })

@login_required
def add_course(request):
    # Only Admin can add courses
    if request.user.userprofile.role != 'Admin': return redirect('dashboard')
    
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = CourseForm()
    return render(request, 'generic_form.html', {'form': form, 'title': 'Add Course'})

# --- 2. MASTER Logic ---
def master_dashboard(request):
    # Courses taught by this master
    my_courses = Course.objects.filter(master=request.user)
    # Pending enrollments for these courses
    pending_enrollments = Enrollment.objects.filter(course__in=my_courses, is_approved=False)
    
    return render(request, 'dashboard_master.html', {
        'courses': my_courses, 'pending_enrollments': pending_enrollments
    })

@login_required
def approve_enrollment(request, id):
    enrollment = get_object_or_404(Enrollment, id=id)
    # Security: Ensure current user is the master of this course or Admin
    if request.user == enrollment.course.master or request.user.userprofile.role == 'Admin':
        enrollment.is_approved = True
        enrollment.save()
    return redirect('dashboard')

@login_required
def mark_attendance(request, course_id):from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Course, Enrollment, Attendance

@login_required
def mark_attendance(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    # 1. GET THE DATE
    # We check the URL (?date=2025-01-01) first, then POST data, then default to Today.
    selected_date = request.GET.get('date') or request.POST.get('date') or timezone.now().strftime('%Y-%m-%d')

    # 2. GET STUDENTS
    enrolled_students = User.objects.filter(
        enrollments__course=course, 
        enrollments__is_approved=True
    ).order_by('first_name')

    # --- SAVE (If clicking the Save button) ---
    if request.method == 'POST':
        for student in enrolled_students:
            status_key = f"status_{student.id}"
            status = request.POST.get(status_key)
            
            if status:
                # update_or_create: Creates new if empty, updates if exists
                Attendance.objects.update_or_create(
                    student=student,
                    course=course,
                    date=selected_date,
                    defaults={'status': status}
                )
        
        messages.success(request, f"Attendance for {selected_date} saved!")
        # Redirect back to the View mode for the date we just saved
        return redirect(f'/attendance/mark/{course_id}/?date={selected_date}')

    # --- RETRIEVE (If viewing the page) ---
    # 1. Find any attendance records in DB for this specific Course + Date
    existing_records = Attendance.objects.filter(course=course, date=selected_date)
    
    # 2. Make a dictionary for fast lookup: { student_id : 'Present' }
    status_map = { att.student_id: att.status for att in existing_records }

    # 3. Loop through students and attach their saved status
    for student in enrolled_students:
        # If found in DB, student.attendance_status will be 'Present'/'Absent'. If not, None.
        student.attendance_status = status_map.get(student.id)

    return render(request, 'mark_attendance.html', {
        'course': course,
        'students': enrolled_students,
        'selected_date': selected_date
    })

# --- 3. STUDENT Logic ---
def student_dashboard(request):
    # Courses I am enrolled in (Approved only)
    my_enrollments = Enrollment.objects.filter(student=request.user, is_approved=True)
    my_courses = [e.course for e in my_enrollments]
    
    # Available courses to join (excluding ones already applied/joined)
    all_courses = Course.objects.exclude(id__in=[e.course.id for e in request.user.enrollments.all()])
    
    # My Attendance
    my_attendance = Attendance.objects.filter(student=request.user)
    
    return render(request, 'dashboard_student.html', {
        'my_courses': my_courses, 
        'available_courses': all_courses,
        'attendance': my_attendance
    })

@login_required
def join_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    Enrollment.objects.create(student=request.user, course=course)
    return redirect('dashboard')