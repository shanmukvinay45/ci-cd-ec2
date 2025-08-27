from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ItemViewSet, UserViewSet, InstructorProfileViewSet,
    CourseCategoryViewSet, CourseViewSet, ModuleViewSet,
    LessonViewSet, EnrollmentViewSet, ReviewViewSet,
    AssignmentViewSet, SubmissionViewSet, DiscussionThreadViewSet,
    PostViewSet, ResourceViewSet,
)

# Create router
router = DefaultRouter()

# Register all viewsets
router.register(r'items', ItemViewSet, basename='item')
router.register(r'users', UserViewSet, basename='user')
router.register(r'instructors', InstructorProfileViewSet, basename='instructor')
router.register(r'categories', CourseCategoryViewSet, basename='coursecategory')
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'modules', ModuleViewSet, basename='module')
router.register(r'lessons', LessonViewSet, basename='lesson')
router.register(r'enrollments', EnrollmentViewSet, basename='enrollment')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'assignments', AssignmentViewSet, basename='assignment')
router.register(r'submissions', SubmissionViewSet, basename='submission')
router.register(r'threads', DiscussionThreadViewSet, basename='discussionthread')
router.register(r'posts', PostViewSet, basename='post')
router.register(r'resources', ResourceViewSet, basename='resource')

# URL patterns
urlpatterns = [
    path('', include(router.urls)),
]
