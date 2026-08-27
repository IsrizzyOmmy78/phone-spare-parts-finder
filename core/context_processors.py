from django.conf import settings


def global_context(request):
    return {
        'STATIC_URL': settings.STATIC_URL,
    }
