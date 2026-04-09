from django import template

register = template.Library()


@register.filter
def progress_color_class(value):
    """Progress foiziga qarab CSS rang classini qaytaradi."""
    try:
        percent = int(value)
    except (TypeError, ValueError):
        percent = 0

    if percent <= 10:
        return 'progress-red'
    if percent <= 25:
        return 'progress-orange'
    if percent <= 45:
        return 'progress-yellow'
    if percent <= 65:
        return 'progress-blue'
    if percent <= 89:
        return 'progress-purple'
    if percent <= 99:
        return 'progress-light-green'
    return 'progress-dark-green'
