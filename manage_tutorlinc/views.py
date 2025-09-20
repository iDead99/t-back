from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.db.models import Count
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from .models import Teacher, SchoolLevel, PlatformSubject, TeachingSchedule, TeacherSubject, Address, Verification, Inquiry, Feedback, Comment, PushSubscription
from .serializers import (
    TeacherSerializer,
    SchoolLevelSerializer,
    PlatformSubjectSerializer,
    TeachingScheduleSerializer,
    TeacherSubjectSerializer,
    AddressSerializer,
    VerificationSerializer,
    InquirySerializer,
    FeedbackSerializer,
    CommentSerializer,
    TeacherSearchSerializer,
    PushSubscriptionSerializer
)
from . service import send_push_notification
from django.core.mail import send_mail

class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.select_related('user') \
        .filter(user__is_superuser=False, user__is_staff=False, verifications__id_approved=True) \
        .order_by('-id')
    serializer_class = TeacherSearchSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['user__id']
    search_fields = ['user__first_name', 'user__last_name', 'phone']

    # ✅ Search action
    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        Search teachers by location (region/town/street) and/or subject
        Example:
        /api/teachers/search/?location=Accra&subject_name=Biology
        """
        location = request.query_params.get('location')
        subject_id = request.query_params.get('subject_id')
        subject_name = request.query_params.get('subject_name')

        queryset = self.queryset

        # 🔎 Flexible location filter (region, town, or street)
        if location:
            queryset = queryset.filter(
                Q(address__region__icontains=location) |
                Q(address__town__icontains=location) |
                Q(address__street__icontains=location)
            )

        # 🔎 Subject filters
        if subject_id:
            queryset = queryset.filter(teacher_subjects__platform_subject_id=subject_id)
        if subject_name:
            queryset = queryset.filter(
                teacher_subjects__platform_subject__name__icontains=subject_name
            )

        queryset = queryset.distinct()
        serializer = TeacherSearchSerializer(queryset, many=True)
        return Response(serializer.data)

    # ✅ Me action
    @action(detail=False, methods=['GET', 'PUT', 'PATCH'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        teacher = Teacher.objects.get(user_id=request.user.id)

        if request.method == 'GET':
            serializer = TeacherSerializer(teacher)
            return Response(serializer.data)
        elif request.method in ['PUT', 'PATCH']:
            serializer = TeacherSerializer(
                teacher, data=request.data, partial=(request.method == 'PATCH')
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

class SchoolLevelViewSet(viewsets.ModelViewSet):
    queryset = SchoolLevel.objects.all().order_by('name')
    serializer_class = SchoolLevelSerializer
    # permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]

class PlatformSubjectViewSet(viewsets.ModelViewSet):
    queryset = PlatformSubject.objects.select_related('school_level').all().order_by('name')
    serializer_class = PlatformSubjectSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['school_level__id']

class TeacherScheduleViewSet(viewsets.ModelViewSet):
    queryset = TeachingSchedule.objects.all()
    serializer_class = TeachingScheduleSerializer
    # permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['day', 'start_time', 'end_time', 'is_occupied']
    search_fields = ['day', 'start_time', 'end_time']

class TeacherSubjectViewSet(viewsets.ModelViewSet):
    queryset = TeacherSubject.objects.select_related('teacher').all().order_by('-id')
    serializer_class = TeacherSubjectSerializer
    # permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['platform_subject__id', 'teacher__id']

class AddressViewSet(viewsets.ModelViewSet):
    queryset = Address.objects.select_related('teacher').all()
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['teacher__id']
    search_fields = ['region', 'town', 'street']

class VerificationViewSet(viewsets.ModelViewSet):
    queryset = Verification.objects.select_related('teacher').all()
    serializer_class = VerificationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class InquiryViewSet(viewsets.ModelViewSet):
    queryset = Inquiry.objects.select_related('teacher').all().order_by('-id')
    serializer_class = InquirySerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['subject__id', 'teacher__id']

    def perform_create(self, serializer):
        inquiry = serializer.save()
        send_push_notification(inquiry)

class FeedbackViewSet(viewsets.ModelViewSet):
    queryset = Feedback.objects.all().order_by("-created_at")
    serializer_class = FeedbackSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        feedback = serializer.save()

        # Send email
        subject = "New Student Feedback"
        message = feedback.message
        from_email = feedback.email or "no-reply@tutorlinc.com"
        recipient_list = ["manyofrederick99@gamil.com"]

        send_mail(subject, message, from_email, recipient_list)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by('-id')
    serializer_class = CommentSerializer

class PushSubscriptionViewSet(viewsets.ModelViewSet):
    queryset = PushSubscription.objects.all()
    serializer_class = PushSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
