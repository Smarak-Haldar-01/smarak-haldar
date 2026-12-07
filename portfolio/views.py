"""
Views for Smarak Haldar's Executive Portfolio, JSON APIs, Dynamic Contact Form, and shielded 404s.
"""
import json
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from .models import ContactFormConfig, ContactSubmission
from .serializers import build_portfolio_payload


def _get_client_ip(request) -> str | None:
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


@require_GET
def portfolio_home(request):
    """Render the complete 3D parallax portfolio page hydrated from database models."""
    payload = build_portfolio_payload()
    return render(
        request,
        'portfolio/index.html',
        {
            'portfolio': payload,
            'portfolio_json': payload,
        },
    )


@require_GET
def portfolio_api(request):
    """Public JSON endpoint exposing dynamic portfolio data."""
    return JsonResponse(build_portfolio_payload(), status=200)


@require_POST
def contact_submit_api(request):
    """Validate and persist a dynamic Contact Smarak form submission."""
    try:
        body = json.loads(request.body.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        body = request.POST.dict()

    config = ContactFormConfig.objects.filter(is_active=True).prefetch_related('fields').first()
    if not config:
        return JsonResponse(
            {'ok': False, 'error': 'Contact form is temporarily unavailable.'},
            status=503,
        )

    active_fields = list(config.fields.filter(is_active=True))
    errors: dict[str, str] = {}
    cleaned_payload: dict[str, object] = {}

    for field in active_fields:
        raw_val = body.get(field.field_key)
        if field.field_type == 'checkbox':
            bool_val = bool(raw_val) and str(raw_val).lower() not in ('false', '0', 'no', '')
            if field.is_required and not bool_val:
                errors[field.field_key] = f'{field.label} is required.'
            cleaned_payload[field.field_key] = bool_val
            continue

        val = ('' if raw_val is None else str(raw_val)).strip()
        if field.is_required and not val:
            errors[field.field_key] = f'{field.label} is required.'
            continue

        if val:
            if field.field_type == 'email':
                try:
                    validate_email(val)
                except ValidationError:
                    errors[field.field_key] = 'Please enter a valid email address.'
                    continue
            elif field.field_type == 'select' and field.choices_list:
                if val not in field.choices_list:
                    errors[field.field_key] = 'Please select a valid option.'
                    continue

        cleaned_payload[field.field_key] = val

    if errors:
        return JsonResponse(
            {'ok': False, 'errors': errors, 'error': 'Please review the highlighted fields.'},
            status=400,
        )

    sender_name = (
        str(cleaned_payload.get('full_name') or cleaned_payload.get('name') or 'Executive Visitor')
    )[:120]
    sender_email = str(cleaned_payload.get('email') or '')
    if not sender_email:
        for field in active_fields:
            if field.field_type == 'email' and cleaned_payload.get(field.field_key):
                sender_email = str(cleaned_payload[field.field_key])
                break
    subject = str(
        cleaned_payload.get('inquiry_type')
        or cleaned_payload.get('subject')
        or cleaned_payload.get('organization')
        or 'Portfolio Briefing'
    )[:180]

    submission = ContactSubmission.objects.create(
        sender_name=sender_name,
        sender_email=sender_email or 'noreply@unknown.local',
        subject=subject,
        payload=cleaned_payload,
        ip_address=_get_client_ip(request),
    )

    return JsonResponse(
        {
            'ok': True,
            'submission_id': submission.id,
            'title': config.success_title,
            'message': config.success_message,
        },
        status=201,
    )


def decoy_admin_not_found(request):
    """Return a clean 404 page on guessable admin URLs so URLconf is never leaked."""
    return render(request, '404.html', status=404)
