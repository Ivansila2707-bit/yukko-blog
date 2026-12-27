from django.contrib.auth.models import User
from .models import SiteSettings, Post, Comment

def site_context(request):
    settings_obj = SiteSettings.get_solo()
    is_owner = (
        request.user.is_authenticated
        and request.user.username == 'super_user0011'
    )
    all_tags = []
    seen = set()
    for raw in Post.objects.exclude(tags='').values_list('tags', flat=True):
        for t in raw.split(','):
            clean = t.strip()
            low = clean.lower()
            if clean and low not in seen:
                seen.add(low)
                all_tags.append(clean)

    return {
        'site_settings': settings_obj,
        'ordered_widgets': settings_obj.get_ordered_widgets(),
        'is_yukko_owner': is_owner,
        'stats_posts_count': Post.objects.count(),
        'stats_users_count': User.objects.filter(is_active=True).count(),
        'recent_comments': Comment.objects.select_related('author', 'post')[:4],
        'all_tags': all_tags[:20],
    }
