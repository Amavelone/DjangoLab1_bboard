from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import *

app_name = 'main'

urlpatterns = [
    # --- Пользователи ---
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', LogoutView.as_view(next_page='main:index'), name='logout'),
    path('change_pass/', UserPasswordChangeView.as_view(), name='change_pass'),
    path('change_name/', ChangeNameView.as_view(), name='change_name'),
    path('change_email/', ChangeEmailView.as_view(), name='change_email'),
    path('delete_profile/', DeleteProfileView.as_view(), name='delete_profile'),

    # --- Объявления ---
    path('my_announcements/', MyAnnouncementsView.as_view(), name='my_announcements'),
    path('add_announcement/', AnnouncementCreateView.as_view(), name='add_announcement'),
    path('announcement/<int:pk>/', AnnouncementDetailView.as_view(), name='announcement_detail'),
    path('announcement/<int:pk>/edit/', AnnouncementUpdateView.as_view(), name='announcement_edit'),
    path('announcement/<int:pk>/delete/', AnnouncementDeleteView.as_view(), name='announcement_delete'),

    # --- Комментарии ---
    path('comment/<int:pk>/edit/', CommentUpdateView.as_view(), name='comment_edit'),
    path('comment/<int:pk>/delete/', CommentDeleteView.as_view(), name='comment_delete'),

    # --- Категории и прочее ---
    path('category/<str:category>/', CategoryAnnouncementsView.as_view(), name='other'),
    path('<str:page>/', other_page, name='other'),
    path('', index, name='index'),
]
