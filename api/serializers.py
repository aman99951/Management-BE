from rest_framework import serializers
from .models import Employee, Meeting, Task, Comment, FathomConfig, GoogleCalendarToken, ScheduledMeeting, Notification, BacklogItem

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'

class MeetingSerializer(serializers.ModelSerializer):
    tasks = serializers.SerializerMethodField()
    transcript_formatted = serializers.CharField(read_only=True)

    class Meta:
        model = Meeting
        fields = '__all__'

    def get_tasks(self, obj):
        return TaskSerializer(obj.tasks.all(), many=True).data

class GoogleCalendarTokenSerializer(serializers.ModelSerializer):
    connected = serializers.SerializerMethodField()

    class Meta:
        model = GoogleCalendarToken
        fields = ['connected']

    def get_connected(self, obj):
        return bool(obj.access_token)

class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = '__all__'
        extra_kwargs = {
            'task': {'required': False},
            'created_at': {'required': False},
        }

    def get_author_name(self, obj):
        return obj.author.name if obj.author else None

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.name', read_only=True, default=None)
    meeting_title = serializers.CharField(source='meeting.title', read_only=True, default=None)
    comments = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = '__all__'
        extra_kwargs = {
            'created_at': {'required': False},
        }

    def get_comments(self, obj):
        # The task board only needs comments when a task detail is opened.
        # Serializing all comments for every task makes the list response very
        # large and issues a separate query for each task.
        view = self.context.get('view')
        if getattr(view, 'action', None) == 'retrieve':
            return CommentSerializer(obj.comments.all(), many=True).data
        return []

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['is_ai_generated'] = instance.pk and True
        return data


class TaskBoardSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.name', read_only=True, default=None)
    meeting_title = serializers.CharField(source='meeting.title', read_only=True, default=None)
    has_description = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'assigned_to', 'assigned_to_name', 'meeting',
            'meeting_title', 'status', 'priority', 'source', 'created_at',
            'has_description',
        ]

    def get_has_description(self, obj):
        return bool(obj.description)

class FathomConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = FathomConfig
        fields = ['api_key', 'api_keys', 'webhook_secret', 'email_notifications_enabled']
        extra_kwargs = {
            'api_key': {'write_only': True, 'required': False},
            'api_keys': {'write_only': True, 'required': False},
            'webhook_secret': {'write_only': True},
            'email_notifications_enabled': {'read_only': False},
        }

class ScheduledMeetingSerializer(serializers.ModelSerializer):
    attendees_details = EmployeeSerializer(source='attendees', many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True, default=None)

    class Meta:
        model = ScheduledMeeting
        fields = '__all__'
        extra_kwargs = {
            'created_by': {'read_only': True},
        }


class NotificationSerializer(serializers.ModelSerializer):
    recipient_name = serializers.CharField(source='recipient.name', read_only=True)
    meeting_title = serializers.CharField(source='meeting.title', read_only=True, default=None)

    class Meta:
        model = Notification
        fields = '__all__'
        extra_kwargs = {
            'is_read': {'required': False},
        }


class BacklogItemSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.name', read_only=True, default=None)
    task_id = serializers.IntegerField(source='created_task.id', read_only=True, default=None)
    task_title = serializers.CharField(source='created_task.title', read_only=True, default=None)
    task_status = serializers.CharField(source='created_task.status', read_only=True, default=None)

    class Meta:
        model = BacklogItem
        fields = '__all__'

