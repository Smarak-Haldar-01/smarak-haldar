"""
Idempotent seed command populating Smarak Haldar's executive portfolio
and generating crisp high-resolution visual assets in MEDIA_ROOT.
"""
from pathlib import Path
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from portfolio.media_utils import render_studio_graphic as _render_studio_graphic
from portfolio.management.commands.sync_github_projects import sync_github_projects_and_profile
from portfolio.models import (
    CareerExperience,
    ContactFormConfig,
    ContactFormField,
    Course,
    Education,
    FamilyMember,
    HeroIntro,
    IntroMetric,
    NavigationItem,
    SectionMeta,
    SiteSettings,
    Skill,
    SocialLink,
)


def _attach_generated_image(instance, field_name: str, filename: str, png_bytes: bytes):
    field = getattr(instance, field_name)
    if not field:
        field.save(filename, ContentFile(png_bytes), save=True)


class Command(BaseCommand):
    help = 'Seed dynamic portfolio data and generated graphics for Smarak Haldar.'

    def handle(self, *args, **options):
        Path(settings.MEDIA_ROOT).mkdir(parents=True, exist_ok=True)

        # 1. Site Settings (Header / Footer)
        SiteSettings.objects.update_or_create(
            id=1,
            defaults={
                'site_title': 'Smarak Haldar · CEO & Founder, Aethereal Logic Technologies',
                'brand_name': 'SMARAK HALDAR',
                'brand_subtitle': 'Aethereal Logic Technologies',
                'brand_monogram': 'SH',
                'header_cta_label': 'Connect',
                'header_cta_target': '#contact',
                'footer_tagline': (
                    'Building autonomous cognitive systems, precision cloud engineering, '
                    'and durable technology companies at Aethereal Logic Technologies.'
                ),
                'footer_location': 'Bengaluru, India · Global Executive Operations',
                'footer_copyright': '© 2026 Smarak Haldar · Aethereal Logic Technologies. Crafted with Precision.',
                'enable_3d_scene': True,
                'show_scroll_telemetry': True,
            },
        )

        # 2. Navigation Items
        nav_specs = [
            ('Intro', '#intro', True, True, 1),
            ('Careers', '#careers', True, True, 2),
            ('Education', '#education', True, True, 3),
            ('Skills', '#skills', True, True, 4),
            ('Projects', '#projects', True, True, 5),
            ('Courses', '#courses', True, True, 6),
            ('Family', '#family', True, True, 7),
            ('Contact', '#contact', True, True, 8),
        ]
        for label, url, h, f, order in nav_specs:
            NavigationItem.objects.update_or_create(
                target_url=url,
                defaults={
                    'label': label,
                    'show_in_header': h,
                    'show_in_footer': f,
                    'display_order': order,
                    'is_active': True,
                },
            )

        # 3. Social Links
        social_specs = [
            ('linkedin', 'LinkedIn', 'https://www.linkedin.com/', '/in/smarak-haldar', True, True, 1),
            ('website', 'Aethereal Logic', 'https://aethereal-logic.com', 'aethereal-logic.com', True, True, 2),
            ('github', 'GitHub', 'https://github.com/Smarak-Haldar-01', '@Smarak-Haldar-01', True, True, 3),
            ('x', 'X / Twitter', 'https://x.com/', '@smarakhaldar', False, True, 4),
            ('email', 'Email', 'mailto:smarak@aethereal-logic.com', 'smarak@aethereal-logic.com', True, True, 5),
        ]
        for platform, label, url, handle, hero_flag, footer_flag, order in social_specs:
            SocialLink.objects.update_or_create(
                label=label,
                defaults={
                    'platform': platform,
                    'url': url,
                    'handle': handle,
                    'show_in_hero': hero_flag,
                    'show_in_footer': footer_flag,
                    'display_order': order,
                    'is_active': True,
                },
            )

        # 4. Section Copy
        section_specs = [
            ('careers', 'Executive Trajectory', 'Careers & Leadership', 'Every role, mandate, and architectural milestone—modeled with full LinkedIn granularity.'),
            ('education', 'Academic Foundation', 'Education & Research', 'Formal computer science rigor, research leadership, and academic honors.'),
            ('skills', 'Revolutional Competency Core', 'Interactive Skills Orbit', 'Hover to steady, click any revolving node to inspect proficiency, endorsements, and real-world proof.'),
            ('projects', 'Flagship Initiatives', 'Selected Systems & Projects', 'Production AI platforms, distributed engines, and ventures shipped from concept to scale.'),
            ('courses', 'Continuous Mastery', 'Executive & Technical Courses', 'Verified specializations across machine learning, distributed systems, and strategic leadership.'),
            ('family', 'The Grounding Force', 'Family & Roots', 'Shuffle the interactive card deck to meet the people behind the builder.'),
        ]
        for key, badge, title, subtitle in section_specs:
            SectionMeta.objects.update_or_create(
                section_key=key,
                defaults={'badge': badge, 'title': title, 'subtitle': subtitle},
            )

        # 5. Hero Intro
        intro, _ = HeroIntro.objects.update_or_create(
            id=1,
            defaults={
                'eyebrow_badge': 'CEO & Founder · Aethereal Logic Technologies',
                'greeting_kicker': 'Designing High-Trust Autonomous Intelligence',
                'full_name': 'Smarak Haldar',
                'headline_prefix': 'Architecting',
                'headline_accent': 'Aethereal Logic',
                'headline_suffix': 'For Next-Gen Enterprises',
                'executive_title': 'Chief Executive Officer & Founder · Aethereal Logic Technologies',
                'summary_bio': (
                    'Technology founder, systems architect, and executive leader building resilient AI engines, '
                    'high-throughput cloud infrastructure, and human-aligned enterprise products.'
                ),
                'company_name': 'Aethereal Logic Technologies',
                'company_url': 'https://aethereal-logic.com',
                'location_text': 'Bengaluru, India · Global Delivery',
                'availability_badge': 'Leading Aethereal Logic Technologies · Open to Strategic Briefings',
                'primary_cta_label': 'Explore Career Trajectory',
                'primary_cta_url': '#careers',
                'secondary_cta_label': 'Contact Smarak',
                'secondary_cta_url': '#contact',
                'scene_primary_color': '#22d3ee',
                'scene_secondary_color': '#818cf8',
                'scene_particle_count': 950,
                'is_active': True,
            },
        )
        _attach_generated_image(
            intro,
            'profile_image',
            'smarak-haldar-crest.png',
            _render_studio_graphic(
                720,
                840,
                '#22d3ee',
                '#6366f1',
                'SH',
                'CEO & FOUNDER · AETHEREAL LOGIC',
                style='portrait',
            ),
        )

        metrics_specs = [
            ('Founder & CEO', 'Aethereal Logic', 'AI & Systems Engineering Firm', 1),
            ('99.98%', 'Platform SLA', 'Mission-Critical Deployments', 2),
            ('12+', 'Core Capabilities', 'AI, Cloud & Executive Strategy', 3),
            ('Global', 'Delivery Footprint', 'Enterprise & Product Leadership', 4),
        ]
        for val, lbl, sub, order in metrics_specs:
            IntroMetric.objects.update_or_create(
                intro=intro,
                display_order=order,
                defaults={'value_text': val, 'label_text': lbl, 'sublabel_text': sub},
            )

        # 6. Skills (with orbit rings 1..3)
        skills_specs = [
            ('Agentic AI & LLMs', 'ai_ml', 'Architect', 97, 6.0, 94, True, True, 1, '#22d3ee', 'AI', 'Multi-agent orchestration, RAG architectures, inference optimization, and enterprise guardrails.'),
            ('System Architecture', 'systems', 'Architect', 96, 8.5, 88, True, True, 1, '#818cf8', 'ARCH', 'Event-driven microservices, zero-downtime migrations, and high-availability distributed topologies.'),
            ('Executive Leadership', 'leadership', 'Architect', 95, 7.0, 112, False, True, 1, '#a855f7', 'CEO', 'Vision setting, engineering org design, enterprise GTM partnerships, and capital allocation.'),
            ('Python & Django', 'engineering', 'Expert', 96, 9.0, 105, True, True, 1, '#10b981', 'PY', 'High-scale backend APIs, async task pipelines, data engineering, and secure administrative platforms.'),
            ('Cloud & Kubernetes', 'systems', 'Expert', 92, 7.5, 76, True, False, 2, '#38bdf8', 'K8S', 'Multi-region cloud orchestration, Terraform IaC, observability stacks, and FinOps tuning.'),
            ('Product Strategy', 'product', 'Expert', 93, 7.0, 81, False, True, 2, '#f59e0b', 'PROD', '0-to-1 product discovery, enterprise roadmap governance, and pricing architecture.'),
            ('TypeScript & 3D Web', 'engineering', 'Expert', 90, 6.5, 67, True, False, 2, '#06b6d4', 'TS3D', 'WebGL / Three.js spatial interfaces, GSAP motion choreography, and Tailwind design systems.'),
            ('MLOps & Inference', 'ai_ml', 'Expert', 91, 5.5, 64, False, False, 2, '#ec4899', 'MLOP', 'Model evaluation harnesses, quantization, vector indexing, and GPU cluster scheduling.'),
            ('Distributed Databases', 'systems', 'Advanced', 89, 7.0, 58, False, False, 3, '#34d399', 'DATA', 'PostgreSQL partitioning, Redis streams, vector databases, and transactional consistency.'),
            ('Zero-Trust Security', 'security', 'Advanced', 88, 6.0, 51, True, False, 3, '#f43f5e', 'SEC', 'End-to-end encryption, RBAC, SOC2 readiness, and adversarial AI safety hardening.'),
            ('Venture & GTM', 'leadership', 'Expert', 90, 5.5, 72, False, False, 3, '#fbbf24', 'GTM', 'Enterprise solution selling, board communication, and strategic alliance building.'),
            ('Real-Time Telemetry', 'security', 'Advanced', 87, 5.5, 44, False, False, 3, '#60a5fa', 'OBS', 'OpenTelemetry tracing, anomaly alerting, and executive SLO dashboards.'),
        ]
        skill_map = {}
        for idx, (name, cat, level, pct, yrs, endors, verified, top, ring, color, code, desc) in enumerate(skills_specs, start=1):
            sk, _ = Skill.objects.update_or_create(
                name=name,
                defaults={
                    'category': cat,
                    'proficiency_level': level,
                    'proficiency_percent': pct,
                    'years_experience': yrs,
                    'endorsements_count': endors,
                    'is_skill_assessment_passed': verified,
                    'is_top_skill': top,
                    'orbit_ring': ring,
                    'accent_color': color,
                    'short_code': code,
                    'description': desc,
                    'display_order': idx,
                    'is_published': True,
                },
            )
            skill_map[name] = sk

        # 7. Careers (LinkedIn complete)
        career_specs = [
            {
                'title': 'Chief Executive Officer & Founder',
                'employment_type': 'Founder & Full-time',
                'company_name': 'Aethereal Logic Technologies',
                'company_url': 'https://aethereal-logic.com',
                'location': 'Bengaluru, Karnataka, India',
                'location_type': 'Hybrid',
                'start_month': 4,
                'start_year': 2022,
                'end_month': None,
                'end_year': None,
                'is_current': True,
                'headline_summary': 'Founder & CEO · Building Autonomous Enterprise AI & Cloud Systems at Aethereal Logic Technologies',
                'industry': 'Artificial Intelligence & Enterprise Software',
                'key_achievement_metric': 'Founded & scaled multi-disciplinary AI engineering studio across global enterprise clients',
                'description': (
                    'Founded Aethereal Logic Technologies to bridge frontier applied AI with mission-critical enterprise reliability.\n'
                    'Direct company vision, product roadmap, architectural standards, and executive partnerships across fintech, healthcare, and SaaS.\n'
                    'Architected flagship autonomous workflow and neural analytics platforms delivering sub-second enterprise insights.\n'
                    'Built and mentored high-ownership engineering, applied ML, and product design teams.'
                ),
                'media_title': 'Aethereal Logic Executive Overview',
                'media_url': 'https://aethereal-logic.com',
                'skills': ['Executive Leadership', 'Agentic AI & LLMs', 'System Architecture', 'Product Strategy', 'Venture & GTM', 'Python & Django'],
                'logo_colors': ('#22d3ee', '#6366f1', 'ALT'),
                'order': 1,
            },
            {
                'title': 'Principal Systems Architect & AI Lead',
                'employment_type': 'Full-time',
                'company_name': 'Stratos Cloud Cognitive Labs',
                'company_url': '',
                'location': 'Bengaluru, India',
                'location_type': 'Hybrid',
                'start_month': 6,
                'start_year': 2019,
                'end_month': 3,
                'end_year': 2022,
                'is_current': False,
                'headline_summary': 'Led distributed platform architecture and ML inference pipelines at scale',
                'industry': 'Cloud Infrastructure & Data Platforms',
                'key_achievement_metric': 'Reduced inference latency by 62% while cutting multi-cloud compute spend by 34%',
                'description': (
                    'Designed event-driven microservices and multi-tenant Kubernetes control planes processing tens of millions of daily events.\n'
                    'Spearheaded zero-downtime data platform modernization with strict SLO observability and automated failover.\n'
                    'Mentored 24+ engineers across backend architecture, API governance, and security hardening.'
                ),
                'media_title': 'Distributed Architecture Case Notes',
                'media_url': '',
                'skills': ['System Architecture', 'Cloud & Kubernetes', 'Python & Django', 'Distributed Databases', 'Zero-Trust Security', 'MLOps & Inference'],
                'logo_colors': ('#818cf8', '#10b981', 'SCC'),
                'order': 2,
            },
            {
                'title': 'Senior Software Engineer · Core Platform',
                'employment_type': 'Full-time',
                'company_name': 'Vanguard FinTech Systems',
                'company_url': '',
                'location': 'Hyderabad, India',
                'location_type': 'On-site',
                'start_month': 7,
                'start_year': 2017,
                'end_month': 5,
                'end_year': 2019,
                'is_current': False,
                'headline_summary': 'Engineered high-integrity financial APIs and real-time risk telemetry',
                'industry': 'Financial Technology',
                'key_achievement_metric': '99.99% transaction ledger availability across peak payment cycles',
                'description': (
                    'Engineered high-throughput reconciliation pipelines, idempotent payment APIs, and fraud-scoring microservices.\n'
                    'Built real-time operational telemetry dashboards and automated anomaly detection alerts.\n'
                    'Collaborated closely with compliance and product leadership to ship audited enterprise releases.'
                ),
                'media_title': '',
                'media_url': '',
                'skills': ['Python & Django', 'Distributed Databases', 'Real-Time Telemetry', 'Zero-Trust Security', 'TypeScript & 3D Web'],
                'logo_colors': ('#10b981', '#22d3ee', 'VFS'),
                'order': 3,
            },
        ]
        career_objs = []
        for idx, spec in enumerate(career_specs, start=1):
            c_obj, _ = CareerExperience.objects.update_or_create(
                title=spec['title'],
                company_name=spec['company_name'],
                defaults={
                    'employment_type': spec['employment_type'],
                    'company_url': spec['company_url'],
                    'location': spec['location'],
                    'location_type': spec['location_type'],
                    'start_month': spec['start_month'],
                    'start_year': spec['start_year'],
                    'end_month': spec['end_month'],
                    'end_year': spec['end_year'],
                    'is_current': spec['is_current'],
                    'headline_summary': spec['headline_summary'],
                    'industry': spec['industry'],
                    'key_achievement_metric': spec['key_achievement_metric'],
                    'description': spec['description'],
                    'media_title': spec['media_title'],
                    'media_url': spec['media_url'],
                    'display_order': spec['order'],
                    'is_published': True,
                },
            )
            c_obj.skills.set([skill_map[n] for n in spec['skills'] if n in skill_map])
            p_col, s_col, code = spec['logo_colors']
            _attach_generated_image(
                c_obj,
                'company_logo',
                f'company-{idx}-{code.lower()}.png',
                _render_studio_graphic(256, 256, p_col, s_col, code, '', style='badge'),
            )
            career_objs.append(c_obj)

        # 8. Education (LinkedIn complete)
        edu_specs = [
            {
                'school_name': 'Indian Institute of Technology (IIT) · Executive AI & Systems Program',
                'location': 'India',
                'degree': 'Executive Post-Graduate Specialization',
                'field_of_study': 'Artificial Intelligence, Machine Learning & Distributed Systems',
                'start_month': 1,
                'start_year': 2020,
                'end_month': 12,
                'end_year': 2021,
                'is_expected': False,
                'grade': 'Top 5% Cohort Distinction',
                'activities_and_societies': 'AI Systems Research Guild, Venture Architecture Forum',
                'description': 'Deep applied research in transformer architectures, probabilistic reasoning, and production ML deployment at enterprise scale.',
                'skills': ['Agentic AI & LLMs', 'MLOps & Inference', 'System Architecture'],
                'colors': ('#6366f1', '#22d3ee', 'IIT'),
                'order': 1,
            },
            {
                'school_name': 'National Institute of Engineering & Technology',
                'location': 'India',
                'degree': 'Bachelor of Technology (B.Tech)',
                'field_of_study': 'Computer Science & Engineering',
                'start_month': 8,
                'start_year': 2013,
                'end_month': 5,
                'end_year': 2017,
                'is_expected': False,
                'grade': '9.2 CGPA · First Class with Honors',
                'activities_and_societies': 'President, ACM Student Computing Chapter; Lead Organizer, Annual Systems Hackathon; Robotics & Open-Source Society',
                'description': 'Core grounding in algorithms, operating systems, compiler theory, database internals, and distributed computing.',
                'skills': ['Python & Django', 'Distributed Databases', 'System Architecture', 'TypeScript & 3D Web'],
                'colors': ('#22d3ee', '#10b981', 'CSE'),
                'order': 2,
            },
        ]
        edu_objs = []
        for idx, spec in enumerate(edu_specs, start=1):
            e_obj, _ = Education.objects.update_or_create(
                school_name=spec['school_name'],
                degree=spec['degree'],
                defaults={
                    'location': spec['location'],
                    'field_of_study': spec['field_of_study'],
                    'start_month': spec['start_month'],
                    'start_year': spec['start_year'],
                    'end_month': spec['end_month'],
                    'end_year': spec['end_year'],
                    'is_expected': spec['is_expected'],
                    'grade': spec['grade'],
                    'activities_and_societies': spec['activities_and_societies'],
                    'description': spec['description'],
                    'display_order': spec['order'],
                    'is_published': True,
                },
            )
            e_obj.skills.set([skill_map[n] for n in spec['skills'] if n in skill_map])
            p_col, s_col, code = spec['colors']
            _attach_generated_image(
                e_obj,
                'school_logo',
                f'school-{idx}-{code.lower()}.png',
                _render_studio_graphic(256, 256, p_col, s_col, code, '', style='badge'),
            )
            edu_objs.append(e_obj)

        # 9. Projects (Major GitHub repositories from https://github.com/Smarak-Haldar-01)
        sync_github_projects_and_profile(remove_sample_placeholders=True)

        # 10. Courses (LinkedIn complete)
        course_specs = [
            {
                'name': 'Generative AI & Multi-Agent Systems Specialization',
                'course_number': 'GENAI-501',
                'provider': 'DeepLearning.AI & Executive AI Consortium',
                'associated_career': career_objs[0],
                'associated_education': None,
                'completion_month': 8,
                'completion_year': 2024,
                'credential_id': 'ALT-DL-2024-8891',
                'credential_url': '',
                'description': 'Advanced transformer alignment, retrieval verification, autonomous tool-calling graphs, and inference cost governance.',
                'skills': ['Agentic AI & LLMs', 'MLOps & Inference'],
                'order': 1,
            },
            {
                'name': 'Distributed Systems Engineering & Consensus',
                'course_number': 'MIT-6.824',
                'provider': 'MIT OpenCourseWare · Systems Track',
                'associated_career': career_objs[1],
                'associated_education': edu_objs[0],
                'completion_month': 11,
                'completion_year': 2021,
                'credential_id': 'SYS-6824-MIT',
                'credential_url': '',
                'description': 'Raft consensus, fault-tolerant state machines, distributed transactions, and linearizable storage engines.',
                'skills': ['System Architecture', 'Distributed Databases', 'Cloud & Kubernetes'],
                'order': 2,
            },
            {
                'name': 'Executive Venture Strategy & Product-Led Growth',
                'course_number': 'EXEC-410',
                'provider': 'Executive Leadership Academy',
                'associated_career': career_objs[0],
                'associated_education': None,
                'completion_month': 3,
                'completion_year': 2023,
                'credential_id': 'EXEC-PLG-4109',
                'credential_url': '',
                'description': 'Enterprise pricing architecture, category creation, board governance, and sustainable founder-led growth.',
                'skills': ['Executive Leadership', 'Product Strategy', 'Venture & GTM'],
                'order': 3,
            },
            {
                'name': 'Cloud-Native Zero-Trust & Security Architecture',
                'course_number': 'SEC-340',
                'provider': 'Cloud Native Computing Foundation Track',
                'associated_career': career_objs[1],
                'associated_education': edu_objs[1],
                'completion_month': 6,
                'completion_year': 2022,
                'credential_id': 'CNCF-ZT-3402',
                'credential_url': '',
                'description': 'Service mesh mTLS, cryptographic identity attestation, container isolation, and continuous compliance telemetry.',
                'skills': ['Zero-Trust Security', 'Cloud & Kubernetes', 'Real-Time Telemetry'],
                'order': 4,
            },
        ]
        for spec in course_specs:
            co_obj, _ = Course.objects.update_or_create(
                name=spec['name'],
                defaults={
                    'course_number': spec['course_number'],
                    'provider': spec['provider'],
                    'associated_career': spec['associated_career'],
                    'associated_education': spec['associated_education'],
                    'completion_month': spec['completion_month'],
                    'completion_year': spec['completion_year'],
                    'credential_id': spec['credential_id'],
                    'credential_url': spec['credential_url'],
                    'description': spec['description'],
                    'display_order': spec['order'],
                    'is_published': True,
                },
            )
            co_obj.skills.set([skill_map[n] for n in spec['skills'] if n in skill_map])

        # 11. Family Members (for Interactive Card Shuffle Deck — editable in Django Admin!)
        family_specs = [
            {
                'full_name': 'Haldar Senior (Father)',
                'relationship': 'Father · Mentor & North Star',
                'role_or_profession': 'Principal Educator & Lifelong Scholar',
                'location': 'Kolkata, West Bengal',
                'milestone_badge': 'Foundational Pillar',
                'bio': 'Instilled intellectual curiosity, engineering discipline, and unwavering integrity from Smarak’s earliest childhood.',
                'quote': '“Build things that outlast applause—let clarity and character speak first.”',
                'favorite_memory': 'Late-evening debates over mathematics puzzles, classic literature, and how real-world machines work.',
                'accent_color': '#22d3ee',
                'colors': ('#22d3ee', '#6366f1', 'FH'),
                'order': 1,
            },
            {
                'full_name': 'Haldar Matriarch (Mother)',
                'relationship': 'Mother · Heart of Resilience',
                'role_or_profession': 'Homemaker, Poet & Community Anchor',
                'location': 'Kolkata, West Bengal',
                'milestone_badge': 'Grace & Empathy',
                'bio': 'The quiet architecture behind every leap of faith—turning ambition into grounded purpose and warmth.',
                'quote': '“Strength is quiet; kindness scales farther than speed.”',
                'favorite_memory': 'Sunday morning music, handwritten encouragement notes before major milestones, and family feasts.',
                'accent_color': '#a855f7',
                'colors': ('#a855f7', '#ec4899', 'MH'),
                'order': 2,
            },
            {
                'full_name': 'Partner in Life (Spouse)',
                'relationship': 'Life Partner · Co-Dreamer',
                'role_or_profession': 'Creative Strategist & Trusted Confidante',
                'location': 'Bengaluru, Karnataka',
                'milestone_badge': 'Co-Pilot',
                'bio': 'Steadfast partner through founder pivots, late-night product launches, and building a joyful life together.',
                'quote': '“Every bold company starts with someone who believes in the quiet hours before dawn.”',
                'favorite_memory': 'Spontaneous coastal road trips and celebrating Aethereal Logic’s first enterprise launch.',
                'accent_color': '#10b981',
                'colors': ('#10b981', '#22d3ee', 'PH'),
                'order': 3,
            },
            {
                'full_name': 'Sibling & Creative Ally',
                'relationship': 'Sibling · Lifelong Best Friend',
                'role_or_profession': 'Design Thinker & Cultural Explorer',
                'location': 'India · Global',
                'milestone_badge': 'Creative Spark',
                'bio': 'Forever first beta-tester, sharpest critic, and keeper of shared childhood stories and inside jokes.',
                'quote': '“No matter how big the title gets, you still owe me coffee.”',
                'favorite_memory': 'Building DIY gadgets at home and turning ordinary weekends into unforgettable adventures.',
                'accent_color': '#f59e0b',
                'colors': ('#f59e0b', '#f43f5e', 'SH'),
                'order': 4,
            },
        ]
        for idx, spec in enumerate(family_specs, start=1):
            fam_obj, _ = FamilyMember.objects.update_or_create(
                full_name=spec['full_name'],
                defaults={
                    'relationship': spec['relationship'],
                    'role_or_profession': spec['role_or_profession'],
                    'location': spec['location'],
                    'milestone_badge': spec['milestone_badge'],
                    'bio': spec['bio'],
                    'quote': spec['quote'],
                    'favorite_memory': spec['favorite_memory'],
                    'accent_color': spec['accent_color'],
                    'display_order': spec['order'],
                    'is_published': True,
                },
            )
            p_col, s_col, mono = spec['colors']
            _attach_generated_image(
                fam_obj,
                'image',
                f'family-{idx}-{mono.lower()}.png',
                _render_studio_graphic(
                    680,
                    820,
                    p_col,
                    s_col,
                    mono,
                    spec['relationship'].upper(),
                    style='portrait',
                ),
            )

        # 12. Dynamic Contact Form Design & Fields
        contact_cfg, _ = ContactFormConfig.objects.update_or_create(
            id=1,
            defaults={
                'section_badge': 'Direct Executive Channel',
                'heading': 'Connect With Smarak Haldar',
                'subheading': (
                    'Explore AI architecture partnerships with Aethereal Logic Technologies, '
                    'advisory mandates, keynote invitations, or direct strategic dialogue.'
                ),
                'availability_status': 'Active · Accepting Q1/Q2 Strategic Briefings',
                'response_sla': 'Executive desk responds within 24 hours',
                'direct_email': 'smarak@aethereal-logic.com',
                'office_location': 'Aethereal Logic Technologies HQ · Bengaluru, India',
                'booking_url': '',
                'show_direct_channels': True,
                'layout_style': 'split_glass',
                'theme_preset': 'aethereal_cyan',
                'card_surface_style': 'glassmorphism',
                'button_label': 'Transmit Briefing',
                'success_title': 'Briefing Logged Successfully',
                'success_message': 'Thank you for connecting. Your message has been securely delivered to Smarak Haldar’s executive inbox.',
                'is_active': True,
            },
        )

        contact_fields = [
            ('full_name', 'Your Name', 'text', 'half', 'e.g. Elena Vance', '', '', True, 1),
            ('email', 'Work Email', 'email', 'half', 'elena@enterprise.io', '', '', True, 2),
            ('organization', 'Company / Organization', 'text', 'half', 'e.g. Horizon AI Labs', '', '', False, 3),
            (
                'inquiry_type',
                'Engagement Focus',
                'select',
                'half',
                'Select focus area',
                'Strategic AI Partnership (Aethereal Logic), Enterprise Architecture Advisory, Keynote / Podcast Invitation, Venture & Board Dialogue, General Inquiry',
                'Dynamically customizable options from Django Admin',
                True,
                4,
            ),
            ('message', 'Briefing Details', 'textarea', 'full', 'Share context, objectives, and timeline...', '', '', True, 5),
            ('nda_consent', 'I acknowledge this direct inquiry will be reviewed privately by Smarak Haldar & Aethereal Logic leadership.', 'checkbox', 'full', '', '', '', True, 6),
        ]
        for key, lbl, ftype, span, ph, choices, hlp, req, order in contact_fields:
            ContactFormField.objects.update_or_create(
                config=contact_cfg,
                field_key=key,
                defaults={
                    'label': lbl,
                    'field_type': ftype,
                    'column_span': span,
                    'placeholder': ph,
                    'choices_csv': choices,
                    'help_text': hlp,
                    'is_required': req,
                    'is_active': True,
                    'display_order': order,
                },
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded Smarak Haldar portfolio & generated visual assets!'))
