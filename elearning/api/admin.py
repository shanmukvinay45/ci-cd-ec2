from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    Item, InstructorProfile, CourseCategory, Course, Module, Lesson,
    Enrollment, Review, Assignment, Submission, DiscussionThread, Post, Resource
)


# Inline admin classes for better organization
class InstructorProfileInline(admin.StackedInline):
    model = InstructorProfile
    can_delete = False
    verbose_name_plural = 'Instructor Profile'


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 1
    fields = ('title', 'order')


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ('title', 'order', 'duration_minutes', 'video_url')


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 0
    readonly_fields = ('started_at', 'created_at')


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('created_at',)


class AssignmentInline(admin.TabularInline):
    model = Assignment
    extra = 1
    fields = ('title', 'due_date', 'max_score')


class ResourceInline(admin.TabularInline):
    model = Resource
    extra = 1
    fields = ('title', 'link')


class SubmissionInline(admin.TabularInline):
    model = Submission
    extra = 0
    readonly_fields = ('created_at', 'updated_at')


class PostInline(admin.TabularInline):
    model = Post
    extra = 1
    fields = ('user', 'content')


# Extend User admin to include InstructorProfile
class UserAdmin(BaseUserAdmin):
    inlines = (InstructorProfileInline,)


# Admin classes
@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    readonly_fields = ('created_at',)


@admin.register(InstructorProfile)
class InstructorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'expertise', 'created_at')
    list_filter = ('created_at', 'expertise')
    search_fields = ('user__username', 'user__email', 'expertise', 'bio')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CourseCategory)
class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name', 'description')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'level', 'price', 'published', 'created_at')
    list_filter = ('category', 'level', 'published', 'created_at', 'instructor')
    search_fields = ('title', 'description', 'instructor__username')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at', 'average_rating')
    inlines = [ModuleInline, EnrollmentInline, ReviewInline, AssignmentInline, ResourceInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'instructor', 'category', 'level')
        }),
        ('Content', {
            'fields': ('description', 'price', 'published')
        }),
        ('Timestamps & Stats', {
            'fields': ('created_at', 'updated_at', 'average_rating'),
            'classes': ('collapse',)
        })
    )


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'created_at')
    list_filter = ('course', 'created_at')
    search_fields = ('title', 'course__title')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'duration_minutes', 'created_at')
    list_filter = ('module__course', 'created_at')
    search_fields = ('title', 'content', 'module__title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'active', 'started_at', 'created_at')
    list_filter = ('active', 'started_at', 'course', 'created_at')
    search_fields = ('user__username', 'course__title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'rating', 'created_at')
    list_filter = ('rating', 'course', 'created_at')
    search_fields = ('user__username', 'course__title', 'comment')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'due_date', 'max_score', 'created_at')
    list_filter = ('course', 'due_date', 'created_at')
    search_fields = ('title', 'description', 'course__title')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [SubmissionInline]


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'assignment', 'score', 'graded', 'created_at')
    list_filter = ('graded', 'assignment__course', 'created_at')
    search_fields = ('user__username', 'assignment__title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(DiscussionThread)
class DiscussionThreadAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'user', 'created_at')
    list_filter = ('course', 'created_at')
    search_fields = ('title', 'content', 'user__username', 'course__title')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [PostInline]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('user', 'thread', 'created_at')
    list_filter = ('thread__course', 'created_at')
    search_fields = ('content', 'user__username', 'thread__title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'link', 'created_at')
    list_filter = ('course', 'created_at')
    search_fields = ('title', 'course__title')
    readonly_fields = ('created_at', 'updated_at')


# Re-register User admin with the extended version
admin.site.unregister(User)
admin.site.register(User, UserAdmin)