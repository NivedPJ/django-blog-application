from django.urls import path
from blog import views
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('about/', views.AboutView.as_view(), name='about'),

    path('post/<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),

    path('post/new/', views.PostCreateView.as_view(), name='post_new'),
    path('post/<int:pk>/edit/', views.PostUpdateView.as_view(), name='post_edit'),
    path('post/<int:pk>/remove/', views.PostDeleteView.as_view(), name='post_remove'),

    path('drafts/', views.DraftListView.as_view(), name='post_draft_list'),

    path('post/<int:pk>/comment/', views.add_comment_to_post, name='add_comment_to_post'),
    path('comment/<int:pk>/remove/', views.comment_remove, name='comment_remove'),

    path('post/<int:pk>/publish/', views.post_publish, name='post_publish'),
    path('category/<int:pk>/',views.CategoryPostListView.as_view(),name='category_posts'),

    path('my-posts/', views.MyPostsView.as_view(), name='my_posts'),
    path('profile/', views.profile_view, name='profile'),

    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.public_profile, name='public_profile'),

    path( 'accounts/password-change/',auth_views.PasswordChangeView.as_view( template_name='blog/password_change.html',success_url=reverse_lazy('post_list')), name='password_change'),
    path('accounts/password-reset/',auth_views.PasswordResetView.as_view(template_name='blog/password_reset.html'),name='password_reset'),


    path('accounts/password-reset/done/',auth_views.PasswordResetDoneView.as_view(template_name='blog/password_reset_done.html'),name='password_reset_done'),
    path('accounts/reset/<uidb64>/<token>/',auth_views.PasswordResetConfirmView.as_view(template_name='blog/password_reset_confirm.html'),name='password_reset_confirm'),

    path('accounts/reset/done/',auth_views.PasswordResetCompleteView.as_view(template_name='blog/password_reset_complete.html'),name='password_reset_complete'),
    path('register/', views.register, name='register'),
    path('accounts/activate/<uidb64>/<token>',views.activate,name='activate'),
    path('register/', views.register, name='register'),

]
