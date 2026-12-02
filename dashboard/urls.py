from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('member/', views.member_dashboard, name='member'),
    path('moderator/', views.moderator_dashboard, name='moderator'),
    path('administrator/', views.administrator_dashboard, name='administrator'),
    path('coming-soon/<slug:feature>/', views.coming_soon, name='coming_soon'),
    path('bookmarks/', views.bookmarks, name='bookmarks'),
    path('notifications/', views.notifications, name='notifications'),
    path(
        'notifications/<int:pk>/read/',
        views.mark_notification_read,
        name='mark_notification_read',
    ),
    path('administrator/users/', views.user_management, name='user_management'),
    path(
        'administrator/users/<int:pk>/role/',
        views.update_user_role,
        name='update_user_role',
    ),
    path('moderator/reports/', views.reported_content, name='reported_content'),
    path('moderator/reports/<int:pk>/review/', views.review_report, name='review_report'),
    path(
        'moderator/reports/<int:pk>/remove-reply/',
        views.remove_reported_reply,
        name='remove_reported_reply',
    ),
    path('moderator/activity-reports/', views.activity_reports, name='activity_reports'),
]
