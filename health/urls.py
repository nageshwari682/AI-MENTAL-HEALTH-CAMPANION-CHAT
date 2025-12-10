from django.urls import path, reverse_lazy
from django.contrib.auth.views import LogoutView
from . import views
from . import dual_chatbot_views
from . import backend_data_views
from django.urls import include

urlpatterns = [
    # Template routes
    path('', views.home, name='home'),
    path('home/', views.home, name='home_alias'),
    path('login/', views.login, name='login'),
    # Chatbot routes (require authentication)
    path('chat/', views.chat_page, name='chat'),
    path('chatbot/', views.dual_chatbot, name='chatbot'),
    path('exercises/', views.exercises_, name='exercises'),
    path('homework/', views.homework, name='homework'),
    path('lessons/', views.lessons, name='lessons'),
    path('video-guide/', views.video_guide, name='video_guide'),
    path('audio-guide/', views.audio_guide, name='audio_guide'),
    path('micro-lessons/', views.micro_lessons, name='micro_lessons'),
    path('summary/', views.summary, name='summary'),
    path('assessments/', views.assessments, name='assessments'),
    path('meditations/', views.meditations, name='meditations'),
    path('favorites/', views.favorites, name='favorites'),
    path('more/', views.more, name='more'),
    path('identify-trigger/', views.identify_trigger_page, name='identify_trigger'),
    path('automatic-thoughts-page/', views.automatic_thoughts_page, name='automatic_thoughts_page'),
    path('challenge-thoughts-page/', views.challenge_thoughts_page, name='challenge_thoughts_page'),
    path('worry-patterns/', views.worry_patterns, name='worry_patterns'),
    path('mixed-up-thoughts/', views.mixed_up_thoughts, name='mixed_up_thoughts'),
    path('identify-thoughts/', views.identify_thoughts, name='identify_thoughts'),
    path('cognitive-model/', views.cognitive_model, name='cognitive_model'),
    path('unhelpful-beliefs/', views.unhelpful_beliefs, name='unhelpful_beliefs'),
    path('exploring-core-beliefs/', views.exploring_core_beliefs, name='exploring_core_beliefs'),
    path('how-you-feel/', views.how_you_feel, name='how_you_feel'),
    path('mood-record/', views.mood_record, name='mood_record'),
    path('activity-record/', views.activity_record, name='activity_record'),
    # The dedicated pages for Worried About and cognitive-distortions were removed during revert.
    path('quiz/', views.quiz, name='quiz'),
    path('mood/', views.mood, name='mood'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('_health/', views.health_check, name='health_check'),

    # Public template routes
    path('profile/', views.profile, name='profile'),
    path('logout/', LogoutView.as_view(next_page=reverse_lazy('home')), name='logout'),

    # Auth API endpoints
    path('api/register/', views.api_register, name='api_register'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/logout/', views.api_logout, name='api_logout'),

    # Profile API endpoints
    path('api/profile/', views.api_profile_get, name='api_profile_get'),
    path('api/profile/update/', views.api_profile_update, name='api_profile_update'),

    # Chat API endpoints
    path('api/chat/', views.api_chat, name='api_chat'),
    # Chat history endpoint removed (moved to backup)
    path('api/chat/clear/', views.api_chat_clear, name='api_chat_clear'),
    # Gemini Chatbot frontend + API removed (static files and views moved to backup)

    # Exercise API endpoints
    path('api/exercises/', views.api_exercises_list, name='api_exercises_list'),
    path('api/exercises/progress/', views.api_exercises_progress, name='api_exercises_progress'),
    path('api/exercises/<int:exercise_id>/complete/', views.api_exercise_complete, name='api_exercise_complete'),

    # Trigger API endpoints
    path('api/triggers/', views.api_triggers_list, name='api_triggers_list'),
    path('api/triggers/create/', views.api_triggers_create, name='api_triggers_create'),
    # Automatic thoughts API
    path('api/automatic-thoughts/', views.api_automatic_thoughts_list, name='api_automatic_thoughts_list'),
    path('api/automatic-thoughts/create/', views.api_automatic_thoughts_create, name='api_automatic_thoughts_create'),
    # Challenge thoughts API
    path('api/challenge-thoughts/create/', views.api_challenge_thoughts_create, name='api_challenge_thoughts_create'),
    path('api/challenge-thoughts/', views.api_challenge_thoughts_list, name='api_challenge_thoughts_list'),
    # Mood CheckIns API
    path('api/mood-checkins/', views.api_mood_checkins_list, name='api_mood_checkins_list'),
    path('api/mood-checkins/create/', views.api_mood_checkins_create, name='api_mood_checkins_create'),
    path('api/mood-checkins/<int:checkin_id>/delete/', views.api_mood_checkins_delete, name='api_mood_checkins_delete'),
    path('api/mood-checkins/<int:checkin_id>/update/', views.api_mood_checkins_update, name='api_mood_checkins_update'),
    # Activity record API
    path('api/activity-records/', views.api_activity_records_list, name='api_activity_records_list'),
    path('api/activity-records/create/', views.api_activity_records_create, name='api_activity_records_create'),
    path('api/activity-records/<int:rec_id>/delete/', views.api_activity_records_delete, name='api_activity_records_delete'),
    # Goal Setting routes
    path('goal-setting/', views.goal_setting, name='goal_setting'),
    path('api/goals/', views.api_goals_list, name='api_goals_list'),
    path('api/goals/create/', views.api_goals_create, name='api_goals_create'),
    path('api/goals/<int:goal_id>/update/', views.api_goals_update, name='api_goals_update'),
    path('api/goals/<int:goal_id>/delete/', views.api_goals_delete, name='api_goals_delete'),
    # Guided Imagery routes
    path('guided-imagery/', views.guided_imagery, name='guided_imagery'),
    path('api/guided-imagery/', views.api_guided_imagery_list, name='api_guided_imagery_list'),
    path('api/guided-imagery/create/', views.api_guided_imagery_create, name='api_guided_imagery_create'),
    path('api/guided-imagery/<int:session_id>/update/', views.api_guided_imagery_update, name='api_guided_imagery_update'),
    path('api/guided-imagery/<int:session_id>/delete/', views.api_guided_imagery_delete, name='api_guided_imagery_delete'),
    # Face Your Fears routes
    path('face-your-fears/', views.face_your_fears, name='face_your_fears'),
    path('api/face-fears/', views.api_face_fears_list, name='api_face_fears_list'),
    path('api/face-fears/create/', views.api_face_fears_create, name='api_face_fears_create'),
    path('api/face-fears/<int:exercise_id>/update/', views.api_face_fears_update, name='api_face_fears_update'),
    path('api/face-fears/<int:exercise_id>/delete/', views.api_face_fears_delete, name='api_face_fears_delete'),
    # Worry Exploration routes
    path('worry-exploration/', views.worry_exploration, name='worry_exploration'),
    path('api/worry-exploration/', views.api_worry_exploration_list, name='api_worry_exploration_list'),
    path('api/worry-exploration/create/', views.api_worry_exploration_create, name='api_worry_exploration_create'),
    path('api/worry-exploration/<int:worry_id>/delete/', views.api_worry_exploration_delete, name='api_worry_exploration_delete'),
    # Challenging Rules routes
    path('challenging-rules/', views.challenging_rules, name='challenging_rules'),
    path('api/challenge-rules/', views.api_challenge_rules_list, name='api_challenge_rules_list'),
    path('api/challenge-rules/create/', views.api_challenge_rules_create, name='api_challenge_rules_create'),
    path('api/challenge-rules/<int:rule_id>/delete/', views.api_challenge_rules_delete, name='api_challenge_rules_delete'),
    # Visualization routes
    path('visualization/', views.visualization_page, name='visualization_page'),
    path('api/visualization/', views.api_visualization_list, name='api_visualization_list'),
    path('api/visualization/create/', views.api_visualization_create, name='api_visualization_create'),
    path('api/visualization/<int:viz_id>/update/', views.api_visualization_update, name='api_visualization_update'),
    path('api/visualization/<int:viz_id>/delete/', views.api_visualization_delete, name='api_visualization_delete'),
    # What-If Exercise routes
    path('whatif-exercise/', views.whatif_exercise, name='whatif_exercise'),
    path('api/whatif/', views.api_whatif_list, name='api_whatif_list'),
    path('api/whatif/create/', views.api_whatif_create, name='api_whatif_create'),
    path('api/whatif/<int:exercise_id>/delete/', views.api_whatif_delete, name='api_whatif_delete'),
    
    # Self-Management routes
    path('self-management/', views.self_management_page, name='self_management'),
    path('api/self-management/', views.api_self_management_list, name='api_self_management_list'),
    path('api/self-management/create/', views.api_self_management_create, name='api_self_management_create'),
    path('api/self-management/<int:entry_id>/update/', views.api_self_management_update, name='api_self_management_update'),
    path('api/self-management/<int:entry_id>/delete/', views.api_self_management_delete, name='api_self_management_delete'),
    
    # Self-Compassion routes
    path('self-compassion/', views.self_compassion_page, name='self_compassion'),
    path('api/self-compassion/', views.api_self_compassion_list, name='api_self_compassion_list'),
    path('api/self-compassion/create/', views.api_self_compassion_create, name='api_self_compassion_create'),
    path('api/self-compassion/<int:entry_id>/update/', views.api_self_compassion_update, name='api_self_compassion_update'),
    path('api/self-compassion/<int:entry_id>/delete/', views.api_self_compassion_delete, name='api_self_compassion_delete'),
    
    # Positive Self-Talk routes
    path('positive-self-talk/', views.positive_self_talk_page, name='positive_self_talk'),
    path('api/positive-self-talk/', views.api_positive_self_talk_list, name='api_positive_self_talk_list'),
    path('api/positive-self-talk/create/', views.api_positive_self_talk_create, name='api_positive_self_talk_create'),
    path('api/positive-self-talk/<int:entry_id>/update/', views.api_positive_self_talk_update, name='api_positive_self_talk_update'),
    path('api/positive-self-talk/<int:entry_id>/delete/', views.api_positive_self_talk_delete, name='api_positive_self_talk_delete'),
    
    # Recovery Plan routes
    path('recovery-plan/', views.recovery_plan_page, name='recovery_plan'),
    path('api/recovery-plan/', views.api_recovery_plan_list, name='api_recovery_plan_list'),
    path('api/recovery-plan/create/', views.api_recovery_plan_create, name='api_recovery_plan_create'),
    path('api/recovery-plan/<int:entry_id>/update/', views.api_recovery_plan_update, name='api_recovery_plan_update'),
    path('api/recovery-plan/<int:entry_id>/delete/', views.api_recovery_plan_delete, name='api_recovery_plan_delete'),

    # Worried entries API removed during revert

        # Mood Content API routes
        path('api/moods/', views.api_moods, name='api_moods'),
        path('api/moods/<int:mood_id>/', views.api_mood_detail, name='api_mood_detail'),
        path('api/moods/<int:mood_id>/content/', views.api_mood_content, name='api_mood_content'),
        path('api/moods/type/<str:mood_type>/', views.api_mood_by_type, name='api_mood_by_type'),
        path('api/mood-checkin/create/', views.api_mood_checkin, name='api_mood_checkin'),
        path('api/mood-history/', views.api_mood_history, name='api_mood_history'),

    # Dual Chatbot API endpoints
    path('api/dual-chat/', dual_chatbot_views.api_dual_chat, name='api_dual_chat'),

    # Micro Lessons API endpoints
    path('api/micro-lessons/complete/', views.api_mark_lesson_complete, name='api_mark_lesson_complete'),
    path('api/micro-lessons/<int:lesson_id>/details/', views.api_lesson_details, name='api_lesson_details'),
    
    # Backend Data API endpoints - 100% FREE, NO SUBSCRIPTIONS
    path('api/medical-conditions/', backend_data_views.api_medical_conditions, name='api_medical_conditions'),
    path('api/medical-conditions/<str:condition_id>/', backend_data_views.api_medical_condition_detail, name='api_medical_condition_detail'),
    path('api/mental-health-conditions/', backend_data_views.api_mental_health_conditions, name='api_mental_health_conditions'),
    path('api/mental-health-conditions/<str:condition_id>/', backend_data_views.api_mental_health_condition_detail, name='api_mental_health_condition_detail'),
    path('api/health-tips/', backend_data_views.api_health_tips, name='api_health_tips'),
    path('api/health-categories/', backend_data_views.api_health_categories, name='api_health_categories'),
]
