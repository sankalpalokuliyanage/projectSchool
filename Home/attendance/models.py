from django.db import models
from django.contrib.auth.models import User

# 1. User Profile to store Roles
class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('Admin', 'Admin'),
        ('Master', 'Course Master'),
        ('Student', 'Student'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

# 2. Course Model
class Course(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    # Linked to a Course Master
    master = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'userprofile__role': 'Master'})

    def __str__(self):
        return self.name

# 3. Enrollment (Student requests to join Course)
class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    is_approved = models.BooleanField(default=False) # False = Pending, True = Approved

    class Meta:
        unique_together = ('student', 'course')

# 4. Attendance
class Attendance(models.Model):
    STATUS_CHOICES = [('Present', 'Present'), ('Absent', 'Absent')]
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.student} - {self.course} - {self.date}"