from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db.models import Avg, Count
from .models import (
    InstructorProfile, CourseCategory, Course,
    Module, Lesson, Enrollment, Review,
    Assignment, Submission, DiscussionThread,
    Post, Resource,Item,
)

class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = '__all__'


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "full_name"]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()


class InstructorProfileSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = InstructorProfile
        fields = ["id", "user", "user_name", "bio", "expertise", "created_at", "updated_at"]

    def get_user_name(self, obj):
        return obj.user.username


# -------------------------------
# 📚 Course & Category
# -------------------------------
class CourseCategorySerializer(serializers.ModelSerializer):
    total_courses = serializers.SerializerMethodField()

    class Meta:
        model = CourseCategory
        fields = ["id", "name", "description", "total_courses"]

    def get_total_courses(self, obj):
        return obj.courses.count()


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    username = serializers.SerializerMethodField()
    sentiment = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ["id", "user", "username", "rating", "comment", "sentiment", "created_at"]

    def get_username(self, obj):
        return obj.user.username

    def get_sentiment(self, obj):
        return "positive" if obj.rating >= 4 else "negative"


class ModuleSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    course_title = serializers.SerializerMethodField()
    course_details = serializers.SerializerMethodField()
    total_lessons = serializers.SerializerMethodField()

    class Meta:
        model = Module
        fields = ["id", "course", "course_title", "course_details", "title", "order", "created_at", "total_lessons"]

    def get_course_title(self, obj):
        return obj.course.title if obj.course else ""

    def get_course_details(self, obj):
        if obj.course:
            return {
                "id": obj.course.id,
                "title": obj.course.title,
                "slug": obj.course.slug,
                "level": obj.course.level,
                "category": obj.course.category.name if obj.course.category else None
            }
        return None

    def get_total_lessons(self, obj):
        return obj.lessons.count()


class LessonSerializer(serializers.ModelSerializer):
    module = serializers.PrimaryKeyRelatedField(queryset=Module.objects.all())
    module_title = serializers.SerializerMethodField()
    short_content = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = ["id", "module", "module_title", "title", "order", "duration_minutes", "video_url", "content", "short_content"]

    def get_module_title(self, obj):
        return obj.module.title if obj.module else ""

    def get_short_content(self, obj):
        return obj.content[:50] + "..." if obj.content else ""


class CourseMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "title", "slug", "level", "price"]


class CourseSerializer(serializers.ModelSerializer):
    instructor = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    category = serializers.PrimaryKeyRelatedField(queryset=CourseCategory.objects.all())
    average_rating = serializers.SerializerMethodField()
    total_modules = serializers.SerializerMethodField()
    total_lessons = serializers.SerializerMethodField()
    is_free = serializers.SerializerMethodField()

    modules = ModuleSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            "id", "title", "slug", "description", "level", "price", "published",
            "category", "instructor", "average_rating",
            "total_modules", "total_lessons", "is_free",
            "modules", "reviews", "created_at"
        ]

    def get_average_rating(self, obj):
        return round(obj.reviews.aggregate(avg=Avg("rating"))["avg"] or 0, 2)

    def get_total_modules(self, obj):
        return obj.modules.count()

    def get_total_lessons(self, obj):
        return Lesson.objects.filter(module__course=obj).count()

    def get_is_free(self, obj):
        return obj.price == 0


# -------------------------------
# 🎓 Enrollment
# -------------------------------
class EnrollmentSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = ["id", "user", "course", "active", "started_at", "progress"]

    def get_progress(self, obj):
        # Example placeholder: % lessons completed
        total_lessons = Lesson.objects.filter(module__course=obj.course).count()
        completed = 0  # would come from a tracking model in real system
        return (completed / total_lessons * 100) if total_lessons > 0 else 0


# -------------------------------
# 📝 Assignments & Submissions
# -------------------------------
class AssignmentSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    total_submissions = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = ["id", "course", "title", "description", "due_date", "max_score", "total_submissions"]

    def get_total_submissions(self, obj):
        return obj.submissions.count()


class SubmissionSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    assignment = serializers.PrimaryKeyRelatedField(queryset=Assignment.objects.all())
    status = serializers.SerializerMethodField()

    class Meta:
        model = Submission
        fields = ["id", "assignment", "user", "text_answer", "score", "graded", "status"]

    def get_status(self, obj):
        if obj.graded:
            return f"Graded ({obj.score}/{obj.assignment.max_score})"
        return "Pending Review"


# -------------------------------
# 💬 Discussion Forum
# -------------------------------
class PostSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    username = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ["id", "user", "username", "content", "created_at"]

    def get_username(self, obj):
        return obj.user.username


class DiscussionThreadSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    posts = PostSerializer(many=True, read_only=True)
    total_posts = serializers.SerializerMethodField()

    class Meta:
        model = DiscussionThread
        fields = ["id", "course", "user", "title", "content", "posts", "total_posts", "created_at"]

    def get_total_posts(self, obj):
        return obj.posts.count()


# -------------------------------
# 📦 Resources
# -------------------------------
class ResourceSerializer(serializers.ModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    course_title = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        fields = ["id", "title", "link", "course", "course_title"]

    def get_course_title(self, obj):
        return obj.course.title