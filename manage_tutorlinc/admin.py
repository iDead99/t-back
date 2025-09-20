from django.contrib import admin
from . models import Teacher, SchoolLevel, PlatformSubject, TeachingSchedule, TeacherSubject, Address, Verification, Inquiry, Feedback, Comment, PushSubscription

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display=['user', 'phone', 'gender', 'availability_status', 'highest_qualification', 'profile_picture']
    list_per_page=10
    list_select_related = ['user']
    list_filter=['user']
    ordering=['availability_status', 'user']
    search_fields=['phone']

@admin.register(SchoolLevel)
class SchoolLevelAdmin(admin.ModelAdmin):
    list_display=['name', 'description']
    list_per_page=10
    ordering=['name']
    search_fields=['name']

@admin.register(PlatformSubject)
class PlatformSubjectAdmin(admin.ModelAdmin):
    list_display=['name', 'description', 'school_level']
    list_per_page=10
    list_select_related = ['school_level']
    list_filter=['school_level']
    ordering=['name', 'school_level']
    search_fields=['name']

@admin.register(TeachingSchedule)
class TeachingScheduleAdmin(admin.ModelAdmin):
    list_display = ['day', 'start_time', 'end_time', 'is_occupied']
    list_per_page = 20
    list_filter = ['day']
    ordering = ['day', 'start_time', 'is_occupied']
    search_fields = ['day']

@admin.register(TeacherSubject)
class TeacherSubjectAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'price', 'platform_subject', 'get_schedules']
    list_per_page = 10
    list_select_related = ['teacher', 'platform_subject']  # ✅ no M2M here
    list_filter = ['teacher', 'platform_subject']
    ordering = ['price', 'platform_subject', 'teacher']
    search_fields = ['price', 'platform_subject__name', 'teacher__user__first_name', 'teacher__user__last_name']

    def get_schedules(self, obj):
        return ", ".join(
            [f"{s.day} {s.start_time}-{s.end_time}" for s in obj.schedule.all()]
        )
    get_schedules.short_description = "Schedules"


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display=['teacher', 'region', 'town', 'street']
    list_per_page=10
    list_select_related = ['teacher']
    list_filter=['teacher']
    ordering=['region', 'town', 'street']
    search_fields=['region__istartswith', 'town__istartswith', 'street__istartswith']

@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display=['teacher', 'id_card', 'certificate', 'id_approved']
    list_per_page=10
    list_select_related = ['teacher']
    list_filter=['teacher']
    ordering=['id_approved']

@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display=['teacher', 'subject', 'student_name', 'email', 'phone']
    list_per_page=10
    list_select_related = ['teacher']
    list_filter=['teacher']
    ordering=['subject', 'student_name', 'teacher']
    search_fields=['subject__name__istartswith', 'student_name__istartswith', 'email__istartswith', 'phone']

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ["email", "short_message", "created_at"]
    list_per_page = 10
    list_filter = ["created_at"]
    ordering = ["-created_at"]   # newest first
    search_fields = ["email", "message"]  # allow searching by email & content

    def short_message(self, obj):
        return (obj.message[:50] + "...") if len(obj.message) > 50 else obj.message
    short_message.short_description = "Message"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display=['comment', 'commenter', 'rate']
    list_per_page=10
    ordering=['commenter', 'rate']
    search_fields=['commenter__istartswith', 'phone']

@admin.register(PushSubscription)
class PushSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'endpoint', 'auth')
    search_fields = ('user__username', 'endpoint')
