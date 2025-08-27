from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User

from .models import (
    InstructorProfile, CourseCategory, Course,
    Module, Lesson, Enrollment, Review,
    Assignment, Submission, DiscussionThread,
    Post, Resource, Item,
)
from .serializers import (
    ItemSerializer, UserSerializer, UserCreateSerializer, InstructorProfileSerializer,
    CourseCategorySerializer, CourseSerializer, ModuleSerializer,
    LessonSerializer, EnrollmentSerializer, ReviewSerializer,
    AssignmentSerializer, SubmissionSerializer,
    DiscussionThreadSerializer, PostSerializer, ResourceSerializer,
)


# -------------------------------
# Generic Base ViewSet
# -------------------------------
class BaseViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]


# -------------------------------
# 📦 Item
# -------------------------------
class ItemViewSet(BaseViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    search_fields = ['name']


# -------------------------------
# 👤 User
# -------------------------------
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['username', 'email']

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer

    def create(self, request, *args, **kwargs):
        """
        Create a new user (registration)
        """
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Return user data without password
            user_data = UserSerializer(user).data
            return Response(user_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], serializer_class=UserCreateSerializer)
    def register(self, request):
        """
        Custom action for user registration (alternative endpoint)
        """
        return self.create(request, *args, **kwargs)


# -------------------------------
# 🎓 Instructor Profile
# -------------------------------
class InstructorProfileViewSet(BaseViewSet):
    queryset = InstructorProfile.objects.all()
    serializer_class = InstructorProfileSerializer
    search_fields = ['bio', 'expertise']


# -------------------------------
# 📚 Course Category
# -------------------------------
class CourseCategoryViewSet(BaseViewSet):
    queryset = CourseCategory.objects.all()
    serializer_class = CourseCategorySerializer
    search_fields = ['name']


# -------------------------------
# 📖 Course
# -------------------------------
class CourseViewSet(BaseViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    filterset_fields = ['level', 'category', 'published']
    search_fields = ['title', 'description']
    ordering_fields = ['title', 'created_at', 'price']
    ordering = ['-created_at']


# -------------------------------
# 🧩 Module
# -------------------------------
class ModuleViewSet(BaseViewSet):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer
    filterset_fields = ['course']
    search_fields = ['title']
    ordering = ['order']

    @action(detail=False, methods=['get'])
    def available_courses(self, request):
        """
        Get list of available courses for module creation
        """
        from .serializers import CourseMiniSerializer
        courses = Course.objects.filter(published=True).order_by('title')
        serializer = CourseMiniSerializer(courses, many=True)
        return Response(serializer.data)


# -------------------------------
# 📘 Lesson
# -------------------------------
class LessonViewSet(BaseViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    filterset_fields = ['module']
    search_fields = ['title']
    ordering = ['order']

    @action(detail=False, methods=['get'])
    def available_modules(self, request):
        """
        Get list of available modules for lesson creation
        """
        from .serializers import ModuleSerializer
        modules = Module.objects.all().order_by('course__title', 'order')
        serializer = ModuleSerializer(modules, many=True)
        return Response(serializer.data)


# -------------------------------
# 📝 Enrollment
# -------------------------------
class EnrollmentViewSet(BaseViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    filterset_fields = ['course', 'active']


# -------------------------------
# ⭐ Review
# -------------------------------
class ReviewViewSet(BaseViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    filterset_fields = ['course', 'rating']
    search_fields = ['comment']
    ordering = ['-created_at']


# -------------------------------
# 📂 Assignment
# -------------------------------
class AssignmentViewSet(BaseViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer
    filterset_fields = ['course']
    search_fields = ['title']
    ordering = ['due_date']


# -------------------------------
# ✅ Submission
# -------------------------------
class SubmissionViewSet(BaseViewSet):
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer
    filterset_fields = ['assignment', 'graded']


# -------------------------------
# 💬 Discussion Thread
# -------------------------------
class DiscussionThreadViewSet(BaseViewSet):
    queryset = DiscussionThread.objects.all()
    serializer_class = DiscussionThreadSerializer
    filterset_fields = ['course']
    search_fields = ['title', 'content']
    ordering = ['-created_at']


# -------------------------------
# 🗨️ Post
# -------------------------------
class PostViewSet(BaseViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    filterset_fields = ['thread']
    ordering = ['created_at']


# -------------------------------
# 📦 Resource
# -------------------------------
class ResourceViewSet(BaseViewSet):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    filterset_fields = ['course']
    search_fields = ['title']
    
