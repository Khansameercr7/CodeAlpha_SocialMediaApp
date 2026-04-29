from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Home / Feed
    path('', views.home_view, name='home'),

    # Posts
    path('post/<int:post_id>/', views.post_detail_view, name='post_detail'),
    path('post/<int:post_id>/delete/', views.delete_post_view, name='delete_post'),
    path('post/<int:post_id>/like/', views.like_post_view, name='like_post'),

    # Profile
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/edit/me/', views.edit_profile_view, name='edit_profile'),

    # Follow
    path('follow/<str:username>/', views.follow_user_view, name='follow_user'),

    # Search
    path('search/', views.search_view, name='search'),
]
