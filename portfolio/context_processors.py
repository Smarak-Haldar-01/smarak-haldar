"""
Global template context processor for Header, Footer, and Site Settings.
"""
from django.db.utils import OperationalError, ProgrammingError
from .models import NavigationItem, SiteSettings, SocialLink


def site_chrome(request):
    """Provide global site settings, navigation, and social links safely."""
    try:
        site_settings = SiteSettings.objects.first()
        header_nav = list(NavigationItem.objects.filter(is_active=True, show_in_header=True))
        footer_nav = list(NavigationItem.objects.filter(is_active=True, show_in_footer=True))
        footer_socials = list(SocialLink.objects.filter(is_active=True, show_in_footer=True))
        hero_socials = list(SocialLink.objects.filter(is_active=True, show_in_hero=True))
    except (OperationalError, ProgrammingError):
        site_settings = None
        header_nav = []
        footer_nav = []
        footer_socials = []
        hero_socials = []

    return {
        'site_settings': site_settings,
        'header_nav': header_nav,
        'footer_nav': footer_nav,
        'footer_socials': footer_socials,
        'hero_socials': hero_socials,
    }
