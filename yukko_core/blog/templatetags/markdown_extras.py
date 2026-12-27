import markdown as md
import bleach
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

ALLOWED_TAGS = [
    'p', 'br', 'strong', 'em', 'b', 'i', 'u', 's', 'del',
    'h1', 'h2', 'h3', 'h4', 'blockquote', 'code', 'pre',
    'ul', 'ol', 'li', 'a', 'hr',
]
ALLOWED_ATTRIBUTES = {
    'a': ['href', 'title', 'target', 'rel'],
}


@register.filter(name='render_md')
def render_md(value):
    if not value:
        return ''
    raw_html = md.markdown(
        str(value),
        extensions=['extra', 'nl2br', 'sane_lists'],
    )
    clean_html = bleach.clean(
        raw_html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True,
    )
    clean_html = bleach.linkify(clean_html)
    return mark_safe(clean_html)
