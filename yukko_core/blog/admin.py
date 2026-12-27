from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Post, Comment, SiteSettings

admin.site.register(Comment)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'dark_accent', 'light_accent', 'radius', 'content_width')

    def has_add_permission(self, request):
        # singleton: нельзя создать вторую запись
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

# --- Посты ---
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('thumbnail', 'title', 'author', 'created_at')
    list_filter = ('created_at', 'author')
    search_fields = ('title', 'content')
    readonly_fields = ('created_at',)

    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:40px;border-radius:4px;" />', obj.image.url)
        return "—"
    thumbnail.short_description = "Картинка"

# --- Пользователи с баном ---
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'groups')
    actions = ['ban_users', 'unban_users']

    @admin.action(description='Забанить выбранных (is_active=False)')
    def ban_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'Забанено пользователей: {updated}')

    @admin.action(description='Разбанить выбранных (is_active=True)')
    def unban_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'Разбанено пользователей: {updated}')

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)