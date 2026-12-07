"""
Non-destructive command to add major repositories from https://github.com/Smarak-Haldar-01
into the Portfolio Project model while preserving any manually uploaded logos or copy.
"""
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db.models import Q

from portfolio.media_utils import render_studio_graphic as _render_studio_graphic
from portfolio.models import CareerExperience, Project, Skill, SocialLink


MAJOR_GITHUB_PROJECTS = [
    {
        'match_keywords': ['escapade'],
        'name': 'ESCAPADE',
        'tagline': 'Full-stack JavaScript consumer platform engineered for high-engagement experiences',
        'description': (
            'Flagship interactive JavaScript application developed under Aethereal Logic Technologies.\n'
            'Built end-to-end product architecture, modular front-end workflows, and rich media experience.\n'
            'Maintained structured documentation and scalable multi-module codebase on GitHub.'
        ),
        'start_month': 12,
        'start_year': 2025,
        'end_month': None,
        'end_year': None,
        'is_current': True,
        'source_url': 'https://github.com/Smarak-Haldar-01/ESCAPADE-WRONG',
        'project_url': '',
        'contributors': 'Smarak Haldar (Founder & Lead Architect)',
        'impact_metric': 'Full-Stack JavaScript Platform · Production Build',
        'skills': ['Executive Leadership', 'Product Strategy', 'TypeScript & 3D Web', 'System Architecture'],
        'colors': ('#ec4899', '#22d3ee', 'ESCAPADE', 'INTERACTIVE PLATFORM'),
        'featured': True,
        'order': 1,
    },
    {
        'match_keywords': ['traveltara', 'ttjx'],
        'name': 'Traveltara (TTJX)',
        'tagline': 'Curated travel, hotel booking & Razorpay payment platform',
        'description': (
            'End-to-end travel & hospitality platform featuring curated journeys, hotel discovery, and admin operations.\n'
            'Engineered PHP backend modules, Composer integrations, and secure Razorpay webhook payment verification.\n'
            'Supports dynamic media uploads, booking workflows, and administrative dashboards.'
        ),
        'start_month': 8,
        'start_year': 2026,
        'end_month': None,
        'end_year': None,
        'is_current': True,
        'source_url': 'https://github.com/Smarak-Haldar-01/TTJX',
        'project_url': '',
        'contributors': 'Smarak Haldar',
        'impact_metric': 'Integrated Hotel Engine & Razorpay Webhooks',
        'skills': ['System Architecture', 'Product Strategy', 'Zero-Trust Security', 'Distributed Databases'],
        'colors': ('#22d3ee', '#10b981', 'TTJX', 'TRAVELTARA PLATFORM'),
        'featured': True,
        'order': 2,
    },
    {
        'match_keywords': ['smarak haldar', 'smarak-haldar', 'multiverse portfolio'],
        'name': 'Smarak Haldar · 3D Multiverse Executive Portfolio',
        'tagline': 'GLSL WebGL 3D scroll flythrough, Django dynamic CMS & shielded Super Admin',
        'description': (
            'Architected a custom Three.js GLSL shader multiverse scroll experience paired with GSAP ScrollTrigger and Tailwind CSS.\n'
            'Built dynamic LinkedIn-grade Django models for Careers, Education, Orbital Skills, Projects, Courses, Family Shuffle Deck, and dynamic Contact design.\n'
            'Secured with non-guessable environment-driven Django Super Admin routing and decoy 404 protection.'
        ),
        'start_month': 12,
        'start_year': 2026,
        'end_month': None,
        'end_year': None,
        'is_current': True,
        'source_url': 'https://github.com/Smarak-Haldar-01/smarak-haldar',
        'project_url': 'https://smarak5.pythonanywhere.com/',
        'contributors': 'Smarak Haldar (CEO & Founder)',
        'impact_metric': 'GLSL WebGL 3D Scroll · 100% Backend Dynamic',
        'skills': ['Python & Django', 'TypeScript & 3D Web', 'System Architecture', 'Zero-Trust Security'],
        'colors': ('#a855f7', '#22d3ee', 'MULTIVERSE', '3D WEBGL + DJANGO'),
        'featured': True,
        'order': 3,
    },
    {
        'match_keywords': ['playwright', 'top-10-news', 'news automation'],
        'name': 'Playwright Python · Top 10 News Automation',
        'tagline': 'Automated browser intelligence pipeline extracting daily top-10 news datasets',
        'description': (
            'Built an automated headless browser extraction workflow powered by Python and Playwright.\n'
            'Scrapes, normalizes, and exports top-10 curated news headlines into structured CSV feeds for rapid intelligence briefings.\n'
            'Designed for repeatable execution via Jupyter and modular Python automation scripts.'
        ),
        'start_month': 6,
        'start_year': 2025,
        'end_month': 6,
        'end_year': 2025,
        'is_current': False,
        'source_url': 'https://github.com/Smarak-Haldar-01/Playwrights---Py---Top-10-News-Automation',
        'project_url': '',
        'contributors': 'Smarak Haldar',
        'impact_metric': 'Automated Browser Scraping -> Structured CSV',
        'skills': ['Python & Django', 'Real-Time Telemetry', 'Agentic AI & LLMs'],
        'colors': ('#f59e0b', '#22d3ee', 'NEWS-BOT', 'PLAYWRIGHT AUTOMATION'),
        'featured': False,
        'order': 4,
    },
    {
        'match_keywords': ['book store', 'book_store'],
        'name': 'Django Book Store · Full-Stack E-Commerce',
        'tagline': 'Full-stack bookstore platform with custom user accounts & catalog management',
        'description': (
            'Developed a complete Django-backed online bookstore application with JavaScript, HTML5, CSS3, and Bootstrap 5.\n'
            'Implemented user authentication flows, dynamic media uploads, book catalog views, and administrative inventory tools.'
        ),
        'start_month': 4,
        'start_year': 2024,
        'end_month': 7,
        'end_year': 2024,
        'is_current': False,
        'source_url': 'https://github.com/Smarak-Haldar-01/Django-Book_Store',
        'project_url': '',
        'contributors': 'Smarak Haldar',
        'impact_metric': 'End-to-End Django Catalog & User Auth System',
        'skills': ['Python & Django', 'Distributed Databases', 'Product Strategy'],
        'colors': ('#6366f1', '#10b981', 'BOOKSTORE', 'DJANGO E-COMMERCE'),
        'featured': False,
        'order': 5,
    },
]


def sync_github_projects_and_profile(remove_sample_placeholders: bool = False) -> tuple[int, int]:
    """Upsert major GitHub projects cleanly without clobbering user-uploaded images."""
    SocialLink.objects.filter(platform='github').update(
        url='https://github.com/Smarak-Haldar-01',
        handle='@Smarak-Haldar-01',
    )

    if remove_sample_placeholders:
        Project.objects.filter(
            name__in=[
                'Aethereal Cortex · Multi-Agent Enterprise Engine',
                'Chronos Pulse · Real-Time Cloud Telemetry Mesh',
                'Hyperion Spatial Studio · 3D Knowledge Twin',
            ]
        ).delete()

    primary_career = CareerExperience.objects.filter(is_published=True).first()
    skill_map = {s.name: s for s in Skill.objects.all()}
    created_count = 0
    updated_count = 0

    for spec in MAJOR_GITHUB_PROJECTS:
        q = Q(source_url=spec['source_url'])
        for kw in spec['match_keywords']:
            q |= Q(name__icontains=kw)
        existing = Project.objects.filter(q).first()

        if existing:
            changed = False
            if not existing.source_url:
                existing.source_url = spec['source_url']
                changed = True
            if spec['project_url'] and not existing.project_url:
                existing.project_url = spec['project_url']
                changed = True
            if changed:
                existing.save()
                updated_count += 1
            if existing.skills.count() == 0:
                existing.skills.set([skill_map[n] for n in spec['skills'] if n in skill_map])
            if not existing.thumbnail:
                p_col, s_col, mono, sub = spec['colors']
                png = _render_studio_graphic(960, 600, p_col, s_col, mono, sub, style='project')
                existing.thumbnail.save(f'project-gh-{existing.id}.png', ContentFile(png), save=True)
        else:
            proj = Project.objects.create(
                name=spec['name'],
                tagline=spec['tagline'],
                description=spec['description'],
                start_month=spec['start_month'],
                start_year=spec['start_year'],
                end_month=spec['end_month'],
                end_year=spec['end_year'],
                is_current=spec['is_current'],
                associated_career=primary_career,
                project_url=spec['project_url'],
                source_url=spec['source_url'],
                contributors=spec['contributors'],
                impact_metric=spec['impact_metric'],
                is_featured=spec['featured'],
                display_order=spec['order'],
                is_published=True,
            )
            proj.skills.set([skill_map[n] for n in spec['skills'] if n in skill_map])
            p_col, s_col, mono, sub = spec['colors']
            png = _render_studio_graphic(960, 600, p_col, s_col, mono, sub, style='project')
            proj.thumbnail.save(f'project-gh-{proj.id}.png', ContentFile(png), save=True)
            created_count += 1

    return created_count, updated_count


class Command(BaseCommand):
    help = 'Sync major projects from https://github.com/Smarak-Haldar-01 without overwriting custom uploads.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--prune-sample',
            action='store_true',
            help='Remove initial placeholder sample projects if still present.',
        )

    def handle(self, *args, **options):
        created, updated = sync_github_projects_and_profile(
            remove_sample_placeholders=options['prune_sample']
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'GitHub projects synced: {created} created, {updated} updated with GitHub links.'
            )
        )
