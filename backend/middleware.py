from .translations import DEFAULT_LANGUAGE, normalize_language, set_current_language


class SessionLanguageMiddleware:
    """Sessiyadagi tilni request davomida faollashtiradi."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        language = normalize_language(request.session.get('site_language', DEFAULT_LANGUAGE))
        request.site_language = language
        set_current_language(language)
        response = self.get_response(request)
        return response
