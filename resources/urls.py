from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    
    # Resources
    path('resources/', views.resource_list, name='resource_list'),
    path('resources/<int:pk>/', views.resource_detail, name='resource_detail'),
    path('resources/<int:pk>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
    path('resources/<int:pk>/download/', views.download_resource, name='download_resource'),
    
    # Categories
    path('categories/', views.category_list, name='category_list'),
    
    # Bookmarks
    path('my-bookmarks/', views.my_bookmarks, name='my_bookmarks'),
]