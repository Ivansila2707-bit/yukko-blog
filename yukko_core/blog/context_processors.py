from django.contrib.auth.models import User
from .models import SiteSettings, Post, Comment, UserProfile


def site_context(request):
    settings_obj = SiteSettings.get_solo()
    is_owner = (
        request.user.is_authenticated
        and request.user.username == 'super_user0011'
    )
    owner_user = User.objects.filter(username='super_user0011').select_related('profile').first()
    owner_profile = None
    if owner_user:
        owner_profile, _ = UserProfile.objects.get_or_create(user=owner_user)

    return {
        'site_settings': settings_obj,
        'ordered_widgets': settings_obj.get_ordered_widgets(),
        'is_yukko_owner': is_owner,
        'owner_profile': owner_profile,
        'stats_posts_count': Post.objects.count(),
        'stats_users_count': User.objects.filter(is_active=True).count(),
        'recent_comments': Comment.objects.select_related('author', 'author__profile', 'post')[:4],
    }
