"""
Structured data builders for SSR hydration and /api/portfolio/.
"""
from .models import (
    CareerExperience,
    ContactFormConfig,
    Course,
    Education,
    FamilyMember,
    HeroIntro,
    NavigationItem,
    Project,
    SectionMeta,
    SiteSettings,
    Skill,
    SocialLink,
    format_month_year,
)


def _split_lines(text: str) -> list[str]:
    return [line.lstrip('•-* ').strip() for line in (text or '').splitlines() if line.strip()]


def build_portfolio_payload() -> dict:
    """Assemble the complete dynamic portfolio dataset from Django models."""
    site = SiteSettings.objects.first()
    intro = HeroIntro.objects.filter(is_active=True).prefetch_related('metrics').first()
    nav_items = list(NavigationItem.objects.filter(is_active=True))
    social_links = list(SocialLink.objects.filter(is_active=True))
    sections = {item.section_key: item for item in SectionMeta.objects.all()}

    skills_qs = Skill.objects.filter(is_published=True).prefetch_related(
        'career_experiences', 'educations', 'projects', 'courses'
    )
    careers_qs = CareerExperience.objects.filter(is_published=True).prefetch_related('skills')
    education_qs = Education.objects.filter(is_published=True).prefetch_related('skills')
    projects_qs = Project.objects.filter(is_published=True).select_related(
        'associated_career', 'associated_education'
    ).prefetch_related('skills')
    courses_qs = Course.objects.filter(is_published=True).select_related(
        'associated_career', 'associated_education'
    ).prefetch_related('skills')
    family_qs = FamilyMember.objects.filter(is_published=True)
    contact_config = (
        ContactFormConfig.objects.filter(is_active=True)
        .prefetch_related('fields')
        .first()
    )

    skills_data = []
    for s in skills_qs:
        demonstrated_in = (
            [{'type': 'Career', 'label': f'{c.title} · {c.company_name}', 'anchor': '#careers'} for c in s.career_experiences.filter(is_published=True)]
            + [{'type': 'Project', 'label': p.name, 'anchor': '#projects'} for p in s.projects.filter(is_published=True)]
            + [{'type': 'Education', 'label': f'{e.degree} · {e.school_name}', 'anchor': '#education'} for e in s.educations.filter(is_published=True)]
            + [{'type': 'Course', 'label': co.name, 'anchor': '#courses'} for co in s.courses.filter(is_published=True)]
        )
        skills_data.append({
            'id': s.id,
            'name': s.name,
            'slug': s.slug,
            'category': s.category,
            'category_label': s.get_category_display(),
            'proficiency_level': s.get_proficiency_level_display(),
            'proficiency_percent': s.proficiency_percent,
            'years_experience': float(s.years_experience),
            'endorsements_count': s.endorsements_count,
            'is_skill_assessment_passed': s.is_skill_assessment_passed,
            'is_top_skill': s.is_top_skill,
            'orbit_ring': s.orbit_ring,
            'accent_color': s.accent_color,
            'short_code': s.short_code,
            'description': s.description,
            'demonstrated_in': demonstrated_in,
        })

    careers_data = []
    for c in careers_qs:
        careers_data.append({
            'id': c.id,
            'title': c.title,
            'employment_type': c.employment_type,
            'company_name': c.company_name,
            'company_logo_url': c.company_logo.url if c.company_logo else '',
            'company_url': c.company_url,
            'location': c.location,
            'location_type': c.location_type,
            'date_range': c.date_range_label,
            'duration': c.duration_label,
            'is_current': c.is_current,
            'headline_summary': c.headline_summary,
            'industry': c.industry,
            'key_achievement_metric': c.key_achievement_metric,
            'bullets': _split_lines(c.description),
            'description': c.description,
            'skills': [{'name': sk.name, 'slug': sk.slug, 'color': sk.accent_color} for sk in c.skills.filter(is_published=True)],
            'media_title': c.media_title,
            'media_url': c.media_url,
            'media_image_url': c.media_image.url if c.media_image else '',
        })

    education_data = []
    for e in education_qs:
        education_data.append({
            'id': e.id,
            'school_name': e.school_name,
            'school_logo_url': e.school_logo.url if e.school_logo else '',
            'school_url': e.school_url,
            'location': e.location,
            'degree': e.degree,
            'field_of_study': e.field_of_study,
            'date_range': e.date_range_label,
            'is_expected': e.is_expected,
            'grade': e.grade,
            'activities_and_societies': e.activities_and_societies,
            'description': e.description,
            'skills': [{'name': sk.name, 'slug': sk.slug, 'color': sk.accent_color} for sk in e.skills.filter(is_published=True)],
            'media_title': e.media_title,
            'media_url': e.media_url,
            'media_image_url': e.media_image.url if e.media_image else '',
        })

    projects_data = []
    for p in projects_qs:
        projects_data.append({
            'id': p.id,
            'name': p.name,
            'tagline': p.tagline,
            'description': p.description,
            'bullets': _split_lines(p.description),
            'date_range': p.date_range_label,
            'is_current': p.is_current,
            'associated_with': p.associated_display,
            'project_url': p.project_url,
            'source_url': p.source_url,
            'contributors': [c.strip() for c in p.contributors.split(',') if c.strip()],
            'impact_metric': p.impact_metric,
            'thumbnail_url': p.thumbnail.url if p.thumbnail else '',
            'is_featured': p.is_featured,
            'skills': [{'name': sk.name, 'slug': sk.slug, 'color': sk.accent_color} for sk in p.skills.filter(is_published=True)],
        })

    courses_data = []
    for co in courses_qs:
        courses_data.append({
            'id': co.id,
            'name': co.name,
            'course_number': co.course_number,
            'provider': co.provider,
            'associated_with': co.associated_display,
            'completion_date': format_month_year(co.completion_month, co.completion_year),
            'credential_id': co.credential_id,
            'credential_url': co.credential_url,
            'description': co.description,
            'skills': [{'name': sk.name, 'slug': sk.slug, 'color': sk.accent_color} for sk in co.skills.filter(is_published=True)],
        })

    family_data = []
    for f in family_qs:
        family_data.append({
            'id': f.id,
            'full_name': f.full_name,
            'relationship': f.relationship,
            'role_or_profession': f.role_or_profession,
            'location': f.location,
            'milestone_badge': f.milestone_badge,
            'image_url': f.image.url if f.image else '',
            'bio': f.bio,
            'quote': f.quote,
            'favorite_memory': f.favorite_memory,
            'accent_color': f.accent_color,
        })

    contact_data = None
    if contact_config:
        contact_data = {
            'section_badge': contact_config.section_badge,
            'heading': contact_config.heading,
            'subheading': contact_config.subheading,
            'availability_status': contact_config.availability_status,
            'response_sla': contact_config.response_sla,
            'direct_email': contact_config.direct_email,
            'office_location': contact_config.office_location,
            'booking_url': contact_config.booking_url,
            'show_direct_channels': contact_config.show_direct_channels,
            'layout_style': contact_config.layout_style,
            'theme_preset': contact_config.theme_preset,
            'card_surface_style': contact_config.card_surface_style,
            'button_label': contact_config.button_label,
            'success_title': contact_config.success_title,
            'success_message': contact_config.success_message,
            'fields': [
                {
                    'field_key': fld.field_key,
                    'label': fld.label,
                    'placeholder': fld.placeholder,
                    'help_text': fld.help_text,
                    'field_type': fld.field_type,
                    'choices': fld.choices_list,
                    'column_span': fld.column_span,
                    'is_required': fld.is_required,
                }
                for fld in contact_config.fields.filter(is_active=True)
            ],
        }

    intro_data = None
    if intro:
        intro_data = {
            'eyebrow_badge': intro.eyebrow_badge,
            'greeting_kicker': intro.greeting_kicker,
            'full_name': intro.full_name,
            'headline_prefix': intro.headline_prefix,
            'headline_accent': intro.headline_accent,
            'headline_suffix': intro.headline_suffix,
            'executive_title': intro.executive_title,
            'summary_bio': intro.summary_bio,
            'profile_image_url': intro.profile_image.url if intro.profile_image else '',
            'company_name': intro.company_name,
            'company_url': intro.company_url,
            'location_text': intro.location_text,
            'availability_badge': intro.availability_badge,
            'primary_cta_label': intro.primary_cta_label,
            'primary_cta_url': intro.primary_cta_url,
            'secondary_cta_label': intro.secondary_cta_label,
            'secondary_cta_url': intro.secondary_cta_url,
            'resume_url': intro.resume_file.url if intro.resume_file else '',
            'scene_primary_color': intro.scene_primary_color,
            'scene_secondary_color': intro.scene_secondary_color,
            'scene_particle_count': intro.scene_particle_count,
            'metrics': [
                {
                    'value': m.value_text,
                    'label': m.label_text,
                    'sublabel': m.sublabel_text,
                }
                for m in intro.metrics.all()
            ],
        }

    return {
        'site': {
            'site_title': site.site_title if site else 'Smarak Haldar · Aethereal Logic Technologies',
            'brand_name': site.brand_name if site else 'SMARAK HALDAR',
            'brand_subtitle': site.brand_subtitle if site else 'Aethereal Logic Technologies',
            'brand_monogram': site.brand_monogram if site else 'SH',
            'enable_3d_scene': site.enable_3d_scene if site else True,
            'show_scroll_telemetry': site.show_scroll_telemetry if site else True,
        },
        'intro': intro_data,
        'sections': {
            key: {'badge': val.badge, 'title': val.title, 'subtitle': val.subtitle}
            for key, val in sections.items()
        },
        'nav_items': [
            {
                'label': n.label,
                'target_url': n.target_url,
                'show_in_header': n.show_in_header,
                'show_in_footer': n.show_in_footer,
            }
            for n in nav_items
        ],
        'social_links': [
            {
                'platform': s.platform,
                'label': s.label,
                'url': s.url,
                'handle': s.handle,
                'show_in_hero': s.show_in_hero,
                'show_in_footer': s.show_in_footer,
            }
            for s in social_links
        ],
        'careers': careers_data,
        'education': education_data,
        'skills': skills_data,
        'projects': projects_data,
        'courses': courses_data,
        'family': family_data,
        'contact': contact_data,
    }
