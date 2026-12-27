from .models import SiteSettings


def site_settings(request):
    """Достаёт настройки дизайна один раз за запрос и кладёт их в контекст."""
    if not hasattr(request, '_yukko_site_settings'):
        try:
            request._yukko_site_settings = SiteSettings.load()
        except Exception:
            request._yukko_site_settings = None
    s = request._yukko_site_settings
    return {'site_settings': s}
