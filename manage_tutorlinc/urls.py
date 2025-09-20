from rest_framework import routers
from .views import TeacherViewSet, SchoolLevelViewSet, PlatformSubjectViewSet, TeacherScheduleViewSet,  TeacherSubjectViewSet, AddressViewSet, VerificationViewSet, InquiryViewSet, FeedbackViewSet, CommentViewSet, PushSubscriptionViewSet

router=routers.DefaultRouter()

router.register('teachers', TeacherViewSet, basename='teacher')
router.register('school_levels', SchoolLevelViewSet, basename='School_level')
router.register('platform_subjects', PlatformSubjectViewSet, basename='platform_subject')
router.register('teacher_schedules', TeacherScheduleViewSet, basename='teacher_schedule')
router.register('teacher_subjects', TeacherSubjectViewSet, basename='teacher_subject')
router.register('addresses', AddressViewSet, basename='address')
router.register('verifications', VerificationViewSet, basename='verification')
router.register('inquiries', InquiryViewSet, basename='inquiry')
router.register('feedbacks', FeedbackViewSet, basename='feedback')
router.register('comments', CommentViewSet, basename='comment')
router.register('subscriptions', PushSubscriptionViewSet)

urlpatterns = router.urls