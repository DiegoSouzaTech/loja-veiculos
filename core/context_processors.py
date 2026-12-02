from django.conf import settings


def site_info(request):
    return {
        "site_name": settings.SITE_NAME,
        "site_short_name": settings.SITE_SHORT_NAME,
        "site_subtitle": settings.SITE_SUBTITLE,
        "site_logo_url": settings.SITE_LOGO_URL,
        "whatsapp_number": settings.WHATSAPP_NUMBER,
        "brand_accent": settings.BRAND_ACCENT,
        "brand_accent_hover": settings.BRAND_ACCENT_HOVER,
        "site_city": settings.SITE_CITY,
        "hours_weekdays": settings.HOURS_WEEKDAYS,
        "hours_saturday": settings.HOURS_SATURDAY,
        "developer_credit": settings.DEVELOPER_CREDIT,
    }