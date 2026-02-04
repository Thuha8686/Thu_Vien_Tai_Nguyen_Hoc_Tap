from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Resource, Comment, Bookmark, ResourceRequest, DownloadHistory


# Custom User Admin
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'is_staff', 'date_joined']
    list_filter = ['role', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'avatar', 'bio')}),
    )


# Category Admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'created_at']
    search_fields = ['name']
    list_per_page = 20


# Resource Admin
@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'resource_type', 'author', 'status', 'views_count', 'downloads_count', 'created_at']
    list_filter = ['status', 'resource_type', 'category', 'created_at']
    search_fields = ['title', 'description', 'author__username']
    list_editable = ['status']
    readonly_fields = ['views_count', 'downloads_count', 'created_at', 'updated_at']
    list_per_page = 20
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['title', 'description', 'category', 'resource_type']
        }),
        ('Files & Links', {
            'fields': ['file', 'external_link', 'thumbnail']
        }),
        ('Metadata', {
            'fields': ['author', 'status', 'views_count', 'downloads_count']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        }),
    ]


# Comment Admin
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'rating', 'content_preview', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'resource__title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


# Bookmark Admin
@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'resource__title']
    readonly_fields = ['created_at']
    list_per_page = 20


# ResourceRequest Admin
@admin.register(ResourceRequest)
class ResourceRequestAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'category', 'status', 'created_at']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['title', 'description', 'user__username']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20
    
    fieldsets = [
        ('Request Information', {
            'fields': ['user', 'title', 'description', 'category']
        }),
        ('Admin Review', {
            'fields': ['status', 'admin_note']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        }),
    ]


# DownloadHistory Admin
@admin.register(DownloadHistory)
class DownloadHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'ip_address', 'downloaded_at']
    list_filter = ['downloaded_at']
    search_fields = ['user__username', 'resource__title', 'ip_address']
    readonly_fields = ['downloaded_at']
    list_per_page = 20