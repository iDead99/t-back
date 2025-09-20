from rest_framework import serializers
from .models import Teacher, SchoolLevel, PlatformSubject, TeachingSchedule, TeacherSubject, Address, Verification, Inquiry, Feedback, Comment, PushSubscription
from custom_user.serializers import UserSerializer

class TeacherSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Teacher
        fields = ['id', 'user', 'phone', 'gender', 'bio', 'highest_qualification', 'availability_status', 'profile_picture']

class SchoolLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolLevel
        fields = ['id', 'name', 'description']

class PlatformSubjectSerializer(serializers.ModelSerializer):
    school_level = SchoolLevelSerializer(read_only=True)
    school_level_id = serializers.PrimaryKeyRelatedField(
        queryset=SchoolLevel.objects.all(),
        source='school_level',
        write_only=True
    )

    class Meta:
        model = PlatformSubject
        fields = [
            'id',
            'name',
            'description',
            'school_level', 'school_level_id'
        ]

    def create(self, validated_data):
        name = validated_data.get('name')
        school_level = validated_data.get('school_level')

        # Check if a subject with same name exists under this level_course
        if PlatformSubject.objects.filter(name=name, school_level=school_level).exists():
            raise serializers.ValidationError({
                "detail": f"The subject '{name}' already exists for this school level."
            })

        return super().create(validated_data)
    

class TeachingScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeachingSchedule
        fields = ['id', 'day', 'start_time', 'end_time', 'is_occupied']

class TeacherSubjectSerializer(serializers.ModelSerializer):
    platform_subject = PlatformSubjectSerializer(read_only=True)
    platform_subject_id = serializers.PrimaryKeyRelatedField(
        queryset=PlatformSubject.objects.all(),
        source='platform_subject',
        write_only=True
    )
    schedule = TeachingScheduleSerializer(many=True)
    teacher = TeacherSerializer(read_only=True)

    class Meta:
        model = TeacherSubject
        fields = [
            'id',
            'price',
            'schedule',
            'platform_subject',
            'platform_subject_id',
            'teacher'
        ]
        read_only_fields = ['teacher']

    def validate(self, attrs):
        user = self.context['request'].user
        if not user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")

        teacher = Teacher.objects.get(user=user)
        platform_subject = attrs.get('platform_subject')

        # only check on create, not update
        if self.instance is None:
            if TeacherSubject.objects.filter(
                teacher=teacher,
                platform_subject=platform_subject
            ).exists():
                raise serializers.ValidationError(
                    {"platform_subject": "You have already added this subject."}
                )

        return attrs

    def create(self, validated_data):
        schedules_data = validated_data.pop('schedule', [])
        validated_data['teacher'] = Teacher.objects.get(user=self.context['request'].user)
        teacher_subject = TeacherSubject.objects.create(**validated_data)

        for schedule_data in schedules_data:
            schedule = TeachingSchedule.objects.create(**schedule_data)
            teacher_subject.schedule.add(schedule)

        return teacher_subject

    def update(self, instance, validated_data):
        schedules_data = validated_data.pop('schedule', [])
        
        # update simple fields
        instance.price = validated_data.get('price', instance.price)
        instance.platform_subject = validated_data.get('platform_subject', instance.platform_subject)
        instance.save()

        # clear and rebuild schedules
        instance.schedule.clear()
        for schedule_data in schedules_data:
            schedule = TeachingSchedule.objects.create(**schedule_data)
            instance.schedule.add(schedule)

        return instance


class AddressSerializer(serializers.ModelSerializer):
    teacher = TeacherSerializer(read_only=True)
    class Meta:
        model = Address
        fields = ['region', 'town', 'street', 'teacher']
        read_only_fields = ['teacher']

    def create(self, validated_data):
        user = self.context['request'].user
        if not user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")
        validated_data['teacher'] = Teacher.objects.get(user=user)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if instance.teacher.user != self.context['request'].user:
            raise serializers.ValidationError("You do not have permission to modify this data.")
        return super().update(instance, validated_data)

class VerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Verification
        fields = ['id_card', 'certificate', 'id_approved', 'teacher']
        read_only_fields = ['teacher']

    def create(self, validated_data):
        user = self.context['request'].user
        if not user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")
        validated_data['teacher'] = Teacher.objects.get(user=user)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if instance.teacher.user != self.context['request'].user:
            raise serializers.ValidationError("You do not have permission to modify this data.")
        return super().update(instance, validated_data)

class InquirySerializer(serializers.ModelSerializer):
    subject = PlatformSubjectSerializer(read_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=PlatformSubject.objects.all(),
        source='subject',
        write_only=True
    )
    class Meta:
        model = Inquiry
        fields = ['id', 'subject', 'subject_id', 'student_name', 'email', 'phone', 'message', 'teacher']

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ["id", "email", "message", "created_at"]

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'comment', 'commenter', 'rate']

class PushSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PushSubscription
        fields = ['id', 'endpoint', 'auth', 'p256dh']  # 👈 removed user

    def create(self, validated_data):
        request = self.context.get('request')
        user = request.user  # 👈 always link to authenticated user

        subscription, _ = PushSubscription.objects.update_or_create(
            user=user,
            endpoint=validated_data['endpoint'],
            defaults={
                'auth': validated_data['auth'],
                'p256dh': validated_data['p256dh'],
            }
        )
        return subscription

    
class TeacherSearchSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    address = AddressSerializer(read_only=True)
    teacher_subjects = TeacherSubjectSerializer(many=True, read_only=True)

    class Meta:
        model = Teacher
        fields = [
            'id',
            'user',
            'phone',
            'gender',
            'highest_qualification',
            'availability_status',
            'profile_picture',
            'bio',
            'address',
            'teacher_subjects',
        ]
