from django.urls import path

from . import views

app_name = 'community'

urlpatterns = [
    path('communities/', views.section_list, name='section_list'),
    path('communities/create/', views.create_section, name='section_create'),
    path(
        'communities/request/',
        views.request_section,
        name='section_request_create',
    ),
    path(
        'communities/requests/',
        views.section_requests,
        name='section_requests',
    ),
    path(
        'communities/requests/<int:pk>/<slug:decision>/',
        views.review_section_request,
        name='section_request_review',
    ),
    path(
        'communities/<slug:section_slug>/archive/request/',
        views.request_section_archive,
        name='section_archive_request',
    ),
    path('communities/<slug:slug>/', views.SectionDetailView.as_view(), name='section_detail'),
    path('communities/<slug:section_slug>/follow/', views.toggle_follow, name='toggle_follow'),
    path('communities/<slug:section_slug>/discussions/new/', views.DiscussionCreateView.as_view(), name='section_discussion_create'),
    path('discussions/', views.DiscussionListView.as_view(), name='discussion_list'),
    path('discussions/<int:pk>/bookmark/', views.toggle_bookmark, name='bookmark_toggle'),
    path('tags/<int:pk>/', views.TagDiscussionListView.as_view(), name='tag_detail'),
    path('discussions/new/', views.DiscussionCreateView.as_view(), name='discussion_create'),
    path('discussions/<int:pk>/', views.DiscussionDetailView.as_view(), name='discussion_detail'),
    path('discussions/<int:pk>/reply/', views.add_reply, name='reply_create'),
    path('replies/<int:pk>/edit/', views.ReplyUpdateView.as_view(), name='reply_update'),
    path('replies/<int:pk>/delete/', views.delete_reply, name='reply_delete'),
    path('discussions/<int:pk>/report/', views.report_discussion, name='discussion_report'),
    path('replies/<int:pk>/report/', views.report_reply, name='reply_report'),
    path('discussions/<int:pk>/vote/', views.vote_discussion, name='discussion_vote'),
    path('replies/<int:pk>/vote/', views.vote_reply, name='reply_vote'),
    path('discussions/<int:pk>/edit/', views.DiscussionUpdateView.as_view(), name='discussion_update'),
    path('discussions/<int:pk>/delete/', views.DiscussionDeleteView.as_view(), name='discussion_delete'),
]
