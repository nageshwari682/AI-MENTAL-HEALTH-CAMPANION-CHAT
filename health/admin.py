from django.contrib import admin
from .models import UserProfile, ChatMessage, Exercise, ExerciseProgress, TriggerEntry, AutomaticThought, Mood, MoodContent, MoodCheckIn, DualChatSession, DualChatMessage, MedicalSymptom, MentalHealthResource, MicroLesson, UserMicroLessonProgress


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ('user', 'mood', 'wellness_score', 'updated_at')
	list_filter = ('mood', 'created_at')
	search_fields = ('user__email', 'user__username')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
	list_display = ('user', 'created_at', 'mood_before', 'mood_after')
	list_filter = ('created_at', 'mood_before', 'mood_after')
	search_fields = ('user__email', 'message')
	readonly_fields = ('created_at',)


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
	list_display = ('title', 'category', 'duration_minutes', 'difficulty', 'created_at')
	list_filter = ('category', 'difficulty')
	search_fields = ('title', 'description')


@admin.register(ExerciseProgress)
class ExerciseProgressAdmin(admin.ModelAdmin):
	list_display = ('user', 'exercise', 'completed', 'rating', 'completed_at')
	list_filter = ('completed', 'rating', 'created_at')
	search_fields = ('user__email', 'exercise__title')
	readonly_fields = ('created_at',)


@admin.register(TriggerEntry)
class TriggerEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'trigger_type', 'intensity', 'created_at')
    list_filter = ('trigger_type', 'intensity', 'created_at')
    search_fields = ('user__username', 'title', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AutomaticThought)
class AutomaticThoughtAdmin(admin.ModelAdmin):
	list_display = ('user', 'text', 'intensity', 'created_at')
	list_filter = ('intensity', 'created_at')
	search_fields = ('user__username', 'text')
	readonly_fields = ('created_at',)


@admin.register(Mood)
class MoodAdmin(admin.ModelAdmin):
	list_display = ('display_name', 'mood_type', 'emoji', 'color')
	list_filter = ('mood_type',)
	search_fields = ('display_name', 'description')
	readonly_fields = ('created_at', 'updated_at')
	fieldsets = (
		('Basic Info', {
			'fields': ('mood_type', 'display_name', 'emoji', 'color')
		}),
		('Details', {
			'fields': ('description', 'tips', 'recommended_activities')
		}),
		('Timestamps', {
			'fields': ('created_at', 'updated_at'),
			'classes': ('collapse',)
		}),
	)


@admin.register(DualChatSession)
class DualChatSessionAdmin(admin.ModelAdmin):
	list_display = ('user', 'title', 'session_type', 'is_active', 'total_messages', 'updated_at')
	list_filter = ('session_type', 'is_active', 'updated_at')
	search_fields = ('user__username', 'title')


@admin.register(DualChatMessage)
class DualChatMessageAdmin(admin.ModelAdmin):
	list_display = ('user', 'session', 'direction', 'is_emergency', 'requires_911', 'created_at')
	list_filter = ('direction', 'is_emergency', 'requires_911', 'created_at')
	search_fields = ('user__username', 'message', 'reply')


@admin.register(MedicalSymptom)
class MedicalSymptomAdmin(admin.ModelAdmin):
	list_display = ('name', 'typical_severity', 'created_at')
	search_fields = ('name', 'description')


@admin.register(MentalHealthResource)
class MentalHealthResourceAdmin(admin.ModelAdmin):
	list_display = ('title', 'resource_type', 'is_public', 'created_at')
	list_filter = ('resource_type', 'is_public')
	search_fields = ('title', 'description', 'contact')


@admin.register(MoodContent)
class MoodContentAdmin(admin.ModelAdmin):
	list_display = ('title', 'mood', 'content_type', 'is_featured', 'difficulty', 'created_at')
	list_filter = ('mood', 'content_type', 'difficulty', 'is_featured', 'created_at')
	search_fields = ('title', 'description', 'author')
	readonly_fields = ('created_at', 'updated_at')
	fieldsets = (
		('Basic Info', {
			'fields': ('mood', 'title', 'description')
		}),
		('Content Details', {
			'fields': ('content_type', 'difficulty', 'duration_minutes', 'author')
		}),
		('Resources', {
			'fields': ('url', 'image_url', 'tags')
		}),
		('Display Settings', {
			'fields': ('is_featured', 'order')
		}),
		('Timestamps', {
			'fields': ('created_at', 'updated_at'),
			'classes': ('collapse',)
		}),
	)


@admin.register(MicroLesson)
class MicroLessonAdmin(admin.ModelAdmin):
	list_display = ('title', 'category', 'icon', 'duration_minutes', 'is_published', 'order', 'created_at')
	list_filter = ('category', 'is_published', 'created_at')
	search_fields = ('title', 'description', 'content')
	readonly_fields = ('created_at', 'updated_at')
	fieldsets = (
		('Basic Info', {
			'fields': ('title', 'category', 'icon', 'description')
		}),
		('Content', {
			'fields': ('content', 'key_concepts', 'practical_exercises')
		}),
		('Settings', {
			'fields': ('duration_minutes', 'order', 'is_published')
		}),
		('Timestamps', {
			'fields': ('created_at', 'updated_at'),
			'classes': ('collapse',)
		}),
	)


@admin.register(UserMicroLessonProgress)
class UserMicroLessonProgressAdmin(admin.ModelAdmin):
	list_display = ('user', 'lesson', 'is_completed', 'time_spent_seconds', 'completed_at', 'started_at')
	list_filter = ('is_completed', 'started_at')
	search_fields = ('user__username', 'user__email', 'lesson__title')
	readonly_fields = ('started_at', 'last_accessed')
	fieldsets = (
		('User & Lesson', {
			'fields': ('user', 'lesson')
		}),
		('Progress', {
			'fields': ('is_completed', 'completed_at', 'time_spent_seconds')
		}),
		('Timestamps', {
			'fields': ('started_at', 'last_accessed'),
			'classes': ('collapse',)
		}),
	)
