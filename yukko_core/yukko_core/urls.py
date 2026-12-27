from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

original_has_permission = admin.site.has_permission
def owner_only_admin(request):
    return (
        original_has_permission(request)
        and request.user.username == 'super_user0011'
    )
admin.site.has_permission = owner_only_admin

def block_non_owner_admin(view_func):
    def wrapper(request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.username == 'super_user0011'):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper

admin.site.admin_view = lambda view, cacheable=False: block_non_owner_admin(view)

def custom_404(request, exception=None):
    return render(request, '404.html', status=404)

def custom_403(request, exception=None):
    return render(request, '403.html', status=403)

def custom_500(request):
    return render(request, '500.html', status=500)

handler404 = custom_404
handler403 = custom_403
handler500 = custom_500

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', include('blog.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Перехват любых несуществующих URL, чтобы красивый 404.html работал даже при DEBUG = True
urlpatterns += [
    re_path(r'^.*$', custom_404),
]
