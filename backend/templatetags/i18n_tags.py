from django import template

from backend.translations import translate_text

register = template.Library()


@register.simple_tag(takes_context=True)
def tr(context, text):
    request = context.get('request')
    language = getattr(request, 'site_language', None) if request else None
    return translate_text(text, language)


@register.filter
def trf(value):
    return translate_text(str(value))
