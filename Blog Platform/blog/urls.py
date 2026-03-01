from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('verify-otp/', views.verify_otp, name='verify-otp'),
    path('verify-email/<uuid:token>/', views.verify_email, name='verify-email'),

    path('post/new/', views.create_post, name='create-post'),
    path('post/<slug:slug>/', views.post_detail, name='post-detail'),
    path('post/<slug:slug>/edit/', views.update_post, name='update-post'),
    path('post/<slug:slug>/delete/', views.delete_post, name='delete-post'),
    path('post/<slug:slug>/like/', views.like_post, name='like-post'),
    path('post/<slug:slug>/bookmark/', views.bookmark_post, name='bookmark-post'),
    path('post/<slug:slug>/ai-chat/', views.ai_chat, name='ai-chat'),

    path('category/<slug:slug>/', views.category_posts, name='category-posts'),
    path('tag/<slug:slug>/', views.tag_posts, name='tag-posts'),
    path('tags/autocomplete/', views.tag_autocomplete, name='tag-autocomplete'),

    path('author/<str:username>/', views.author_profile, name='author-profile'),
    path('profile/edit/', views.profile_edit, name='profile-edit'),
    path('bookmarks/', views.user_bookmarks, name='user-bookmarks'),

    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter-subscribe'),

    path('user/<str:username>/follow/', views.follow_user, name='follow-user'),
    path('follow-requests/', views.follow_requests, name='follow-requests'),
    path('follow/<int:follow_id>/accept/', views.accept_follow, name='accept-follow'),
    path('follow/<int:follow_id>/reject/', views.reject_follow, name='reject-follow'),
    path('user/<str:username>/followers/', views.followers_list, name='followers-list'),
    path('user/<str:username>/following/', views.following_list, name='following-list'),

    path('notifications/', views.notifications_list, name='notifications'),
    path('notifications/poll/', views.notifications_poll, name='notifications-poll'),
    path('notification/<int:notification_id>/read/', views.mark_notification_read, name='mark-notification-read'),
]
