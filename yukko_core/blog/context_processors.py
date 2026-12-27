from django.contrib.auth.models import User
from .models import SiteSettings, Post, Comment

def site_context(request):
    settings_obj = SiteSettings.get_solo()
    is_owner = (
        request.user.is_authenticated
        and request.user.username == 'super_user0011'
    )
    return {
        'site_settings': settings_obj,
        'ordered_widgets': settings_obj.get_ordered_widgets(),
        'is_yukko_owner': is_owner,
        'stats_posts_count': Post.objects.count(),
        'stats_users_count': User.objects.filter(is_active=True).count(),
        'recent_comments': Comment.objects.select_related('author', 'post')[:4],
    }
