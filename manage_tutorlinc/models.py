import os
from django.db import models
from django.contrib import admin
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.core.files.storage import default_storage
from .validators import validate_file_size
import cloudinary.uploader

class Teacher(models.Model):
    active = 'Active'
    inactive = 'Inactive'
    AVAILABILITY_CHOICES = [
        (active, active),
        (inactive, inactive)
    ]
    female = 'Female'
    male = 'Male'
    GENDER_CHOICES = [
        (female, female),
        (male, male)
    ]

    phone = models.CharField(max_length=15)
    highest_qualification = models.CharField(max_length=50)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    availability_status = models.CharField(max_length=10, choices=AVAILABILITY_CHOICES, default=active)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        validators=[validate_file_size],                                
        default='profile_pictures/default-image.png'
    )
    # profile_picture = models.URLField(blank=True, null=True)
           
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_index=True)

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name}'

    @admin.display(ordering='user__first_name')
    def first_name(self):
        return self.user.first_name

    @admin.display(ordering='user__last_name')
    def last_name(self):
        return self.user.last_name

    class Meta:
        ordering = ['user__first_name', 'user__last_name']

class SchoolLevel(models.Model):
    name = models.CharField(max_length=20)  # e.g. Basic, SHS
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name

# class LevelCourse(models.Model):
#     name = models.CharField(max_length=50, unique=True)  # e.g. General Science, Business, General Arts
#     description = models.TextField(null=True, blank=True)
#     school_level = models.ForeignKey( SchoolLevel, on_delete=models.CASCADE, related_name='courses' )

#     def __str__(self):
#         return f"{self.name} ({self.school_level.name})"

class PlatformSubject(models.Model):
    name = models.CharField(max_length=255)  # e.g. English, Physics, Economics
    description = models.TextField(null=True, blank=True)
    school_level = models.ForeignKey( SchoolLevel, on_delete=models.CASCADE, related_name='platform_subjects' )
    # level_course = models.ForeignKey( LevelCourse, on_delete=models.CASCADE, null=True, blank=True, related_name='platform_subjects' )

    def __str__(self):
        return self.name
    
    @admin.display(ordering='name')
    def first_name(self):
        return self.name

# class TeacherSubject(models.Model):
#     price = models.DecimalField(max_digits=5, decimal_places=2)
#     day_to_teach = models.CharField(max_length=255)
#     start_time = models.TimeField()
#     end_time = models.TimeField()
#     platform_subject = models.ForeignKey(PlatformSubject, on_delete=models.CASCADE, db_index=True, related_name='teacher_subjects')
#     teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, db_index=True, related_name='teacher_subjects')

class TeachingSchedule(models.Model):
    sunday = 'Sunday'
    monday = 'Monday'
    tuesday = 'Tuesday'
    wednesday = 'Wednesday'
    thursday = 'Thursday'
    friday = 'Friday'
    saturday = 'Saturday'
    DAY_CHOICES = [
        (sunday, sunday),
        (monday, monday),
        (tuesday, tuesday),
        (wednesday, wednesday),
        (thursday, thursday),
        (friday, friday),
        (saturday, saturday),
    ]
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_occupied = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.day} {self.start_time} - {self.end_time}"

class TeacherSubject(models.Model):
    price = models.DecimalField(max_digits=5, decimal_places=2)
    platform_subject = models.ForeignKey( PlatformSubject, on_delete=models.CASCADE, db_index=True, related_name='teacher_subjects' )
    teacher = models.ForeignKey( Teacher, on_delete=models.CASCADE, db_index=True, related_name='teacher_subjects' )
    schedule = models.ManyToManyField( TeachingSchedule, related_name='teacher_subjects', blank=True )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['teacher', 'platform_subject'],
                name='unique_teacher_subject'
            )
        ]

    def __str__(self):
        return f"{self.teacher} - {self.platform_subject}"


class Address(models.Model):
    region = models.CharField(max_length=255, db_index=True)
    town = models.CharField(max_length=255, db_index=True)
    street = models.CharField(max_length=255, db_index=True)
    teacher = models.OneToOneField(Teacher, on_delete=models.CASCADE, primary_key=True, db_index=True, related_name='address')

# class Verification(models.Model):
#     ALLOWED_FILE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'pdf']

#     id_card = models.FileField(
#         upload_to='verification_certificates/',
#         validators=[FileExtensionValidator(allowed_extensions=ALLOWED_FILE_EXTENSIONS), validate_file_size]
#     )
#     certificate = models.FileField(
#         upload_to='verification_certificates/',
#         validators=[FileExtensionValidator(allowed_extensions=ALLOWED_FILE_EXTENSIONS), validate_file_size]
#     )
#     id_approved = models.BooleanField(default=False)
#     teacher = models.OneToOneField(Teacher, on_delete=models.CASCADE, primary_key=True, db_index=True, related_name='verifications')

class Verification(models.Model):
    id_card = models.URLField()  # Cloudinary URL for ID card
    certificate = models.URLField()  # Cloudinary URL for certificate
    id_approved = models.BooleanField(default=False)
    teacher = models.OneToOneField(Teacher, on_delete=models.CASCADE, primary_key=True, db_index=True, related_name='verifications')

class Inquiry(models.Model):
    subject = models.ForeignKey(PlatformSubject, on_delete=models.CASCADE, db_index=True, related_name='inquiries')
    student_name = models.CharField(max_length=255)
    email = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=15, db_index=True)
    message = models.TextField()
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, db_index=True, related_name='inquiries')

class Feedback(models.Model):
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.email or 'Anonymous'}"

class Comment(models.Model):
    comment = models.TextField()
    commenter = models.CharField(max_length=255, null=True, blank=True)
    rate = models.IntegerField(default=0, null=True, blank=True)

class PushSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions')
    endpoint = models.TextField()
    auth = models.CharField(max_length=255)
    p256dh = models.CharField(max_length=255)

    def __str__(self):
        return f"Subscription for {self.user.email}"
