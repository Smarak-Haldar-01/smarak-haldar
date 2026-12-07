"""
Models for Smarak Haldar's Executive Portfolio (CEO & Founder, Aethereal Logic Technologies).
Covers Site Chrome, Hero Intro, LinkedIn-complete Careers, Education, Rotational Skills,
Projects, Courses, Family Shuffle Deck, and Backend-Driven Dynamic Contact Design.
"""
from datetime import date
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify

MONTH_CHOICES = [
    (1, 'Jan'),
    (2, 'Feb'),
    (3, 'Mar'),
    (4, 'Apr'),
    (5, 'May'),
    (6, 'Jun'),
    (7, 'Jul'),
    (8, 'Aug'),
    (9, 'Sep'),
    (10, 'Oct'),
    (11, 'Nov'),
    (12, 'Dec'),
]
MONTH_MAP = dict(MONTH_CHOICES)


def format_month_year(month: int | None, year: int | None) -> str:
    """Format optional month and year into LinkedIn-style short date."""
    if not year:
        return ''
    if month and month in MONTH_MAP:
        return f'{MONTH_MAP[month]} {year}'
    return str(year)


def compute_duration_label(
    start_month: int | None,
    start_year: int | None,
    end_month: int | None,
    end_year: int | None,
    is_current: bool,
) -> str:
    """Calculate LinkedIn-style inclusive duration string (e.g., '2 yrs 4 mos')."""
    if not start_year:
        return ''
    s_month = start_month or 1
    if is_current or not end_year:
        today = date.today()
        e_year, e_month = today.year, today.month
    else:
        e_year, e_month = end_year, (end_month or 12)

    total_months = (e_year - start_year) * 12 + (e_month - s_month) + 1
    if total_months <= 0:
        return ''
    years, months = divmod(total_months, 12)
    parts = []
    if years:
        parts.append(f'{years} yr' if years == 1 else f'{years} yrs')
    if months:
        parts.append(f'{months} mo' if months == 1 else f'{months} mos')
    return ' '.join(parts)


class SiteSettings(models.Model):
    """Global branding, header/footer copy, and 3D experience controls."""
    site_title = models.CharField(
        max_length=160,
        default='Smarak Haldar · CEO & Founder, Aethereal Logic Technologies',
    )
    brand_name = models.CharField(max_length=80, default='SMARAK HALDAR')
    brand_subtitle = models.CharField(max_length=120, default='Aethereal Logic Technologies')
    brand_monogram = models.CharField(max_length=6, default='SH')
    header_cta_label = models.CharField(max_length=40, default='Connect')
    header_cta_target = models.CharField(max_length=120, default='#contact')
    footer_tagline = models.TextField(
        default='Architecting resilient AI infrastructure and high-leverage software systems at Aethereal Logic Technologies.'
    )
    footer_location = models.CharField(max_length=120, default='Bengaluru, India · Global Operations')
    footer_copyright = models.CharField(
        max_length=160,
        default='© 2026 Smarak Haldar & Aethereal Logic Technologies. All rights reserved.',
    )
    meta_description = models.CharField(
        max_length=255,
        default='Executive portfolio of Smarak Haldar, CEO & Founder of Aethereal Logic Technologies — careers, projects, skills, education, courses, and family.',
    )
    enable_3d_scene = models.BooleanField(default=True)
    show_scroll_telemetry = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Settings (Header & Footer)'
        verbose_name_plural = 'Site Settings (Header & Footer)'

    def __str__(self) -> str:
        return f'{self.brand_name} — {self.brand_subtitle}'


class NavigationItem(models.Model):
    """Dynamic header and footer navigation links."""
    label = models.CharField(max_length=40)
    target_url = models.CharField(max_length=120, help_text='Anchor like #careers or full URL')
    show_in_header = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self) -> str:
        return f'{self.label} ({self.target_url})'


class SocialLink(models.Model):
    """Dynamic executive social and company links."""
    PLATFORM_CHOICES = [
        ('linkedin', 'LinkedIn'),
        ('github', 'GitHub'),
        ('x', 'X / Twitter'),
        ('website', 'Company Website'),
        ('email', 'Email'),
        ('youtube', 'YouTube'),
        ('medium', 'Medium / Substack'),
        ('custom', 'Custom Link'),
    ]
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default='linkedin')
    label = models.CharField(max_length=50)
    url = models.CharField(max_length=255)
    handle = models.CharField(max_length=80, blank=True)
    show_in_hero = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self) -> str:
        return f'{self.label} ({self.platform})'


class SectionMeta(models.Model):
    """Backend-editable section badges, headings, and descriptions."""
    SECTION_CHOICES = [
        ('careers', 'Careers'),
        ('education', 'Education'),
        ('skills', 'Skills'),
        ('projects', 'Projects'),
        ('courses', 'Courses'),
        ('family', 'Family'),
    ]
    section_key = models.CharField(max_length=24, choices=SECTION_CHOICES, unique=True)
    badge = models.CharField(max_length=60)
    title = models.CharField(max_length=120)
    subtitle = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Section Header Copy'
        verbose_name_plural = 'Section Header Copy'

    def __str__(self) -> str:
        return f'{self.get_section_key_display()}: {self.title}'


class HeroIntro(models.Model):
    """Dynamic executive Intro section configurable from Django Admin."""
    eyebrow_badge = models.CharField(
        max_length=120,
        default='CEO & Founder · Aethereal Logic Technologies',
    )
    greeting_kicker = models.CharField(
        max_length=120,
        default='Architecting Autonomous Systems & Human-Centric AI',
    )
    full_name = models.CharField(max_length=100, default='Smarak Haldar')
    headline_prefix = models.CharField(max_length=80, default='Engineering')
    headline_accent = models.CharField(max_length=80, default='Aethereal Intelligence')
    headline_suffix = models.CharField(max_length=80, default='That Scales With Humanity')
    executive_title = models.CharField(
        max_length=150,
        default='Chief Executive Officer & Founder at Aethereal Logic Technologies',
    )
    summary_bio = models.TextField(
        default='Founder, systems architect, and technology executive building next-generation cognitive software, resilient cloud platforms, and high-trust engineering teams.'
    )
    profile_image = models.ImageField(upload_to='intro/', blank=True, null=True)
    company_name = models.CharField(max_length=120, default='Aethereal Logic Technologies')
    company_url = models.URLField(blank=True, default='https://aethereal-logic.com')
    location_text = models.CharField(max_length=120, default='Bengaluru, India · Global')
    availability_badge = models.CharField(
        max_length=100,
        default='Leading Product Strategy & AI R&D',
    )
    primary_cta_label = models.CharField(max_length=50, default='Explore Career Arc')
    primary_cta_url = models.CharField(max_length=120, default='#careers')
    secondary_cta_label = models.CharField(max_length=50, default='Contact Smarak')
    secondary_cta_url = models.CharField(max_length=120, default='#contact')
    resume_file = models.FileField(upload_to='intro/resumes/', blank=True, null=True)
    scene_primary_color = models.CharField(max_length=16, default='#22d3ee')
    scene_secondary_color = models.CharField(max_length=16, default='#818cf8')
    scene_particle_count = models.PositiveSmallIntegerField(
        default=900,
        validators=[MinValueValidator(200), MaxValueValidator(2500)],
    )
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Hero Intro'
        verbose_name_plural = 'Hero Intro'

    def __str__(self) -> str:
        return f'{self.full_name} — {self.eyebrow_badge}'


class IntroMetric(models.Model):
    """Dynamic KPI / Executive Highlight pills inside the Intro section."""
    intro = models.ForeignKey(HeroIntro, on_delete=models.CASCADE, related_name='metrics')
    value_text = models.CharField(max_length=40)
    label_text = models.CharField(max_length=80)
    sublabel_text = models.CharField(max_length=100, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self) -> str:
        return f'{self.value_text} {self.label_text}'


class Skill(models.Model):
    """LinkedIn-complete Skills with rotational orbit configuration and associations."""
    CATEGORY_CHOICES = [
        ('ai_ml', 'AI & Machine Learning'),
        ('systems', 'Systems & Cloud Architecture'),
        ('engineering', 'Languages & Full-Stack'),
        ('leadership', 'Executive Leadership'),
        ('product', 'Product & Strategy'),
        ('security', 'Data & Security'),
    ]
    PROFICIENCY_CHOICES = [
        ('Architect', 'Principal / Architect'),
        ('Expert', 'Expert'),
        ('Advanced', 'Advanced'),
        ('Intermediate', 'Intermediate'),
    ]

    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES, default='ai_ml')
    proficiency_level = models.CharField(max_length=24, choices=PROFICIENCY_CHOICES, default='Expert')
    proficiency_percent = models.PositiveSmallIntegerField(
        default=92,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    years_experience = models.DecimalField(max_digits=4, decimal_places=1, default=5.0)
    endorsements_count = models.PositiveIntegerField(default=25)
    is_skill_assessment_passed = models.BooleanField(
        default=False,
        verbose_name='LinkedIn Skill Assessment Verified',
    )
    is_top_skill = models.BooleanField(default=False, verbose_name='Featured Top Skill')
    orbit_ring = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        help_text='1 = Inner Ring, 2 = Middle Ring, 3 = Outer Ring',
    )
    accent_color = models.CharField(max_length=16, default='#22d3ee')
    short_code = models.CharField(max_length=6, blank=True, help_text='2-5 char badge on orbital node')
    description = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['orbit_ring', 'display_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.short_code:
            words = [w[0].upper() for w in self.name.replace('/', ' ').split() if w]
            self.short_code = (''.join(words)[:4] or self.name[:3].upper())
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.name} ({self.get_category_display()})'


class CareerExperience(models.Model):
    """LinkedIn-complete Career Experience model."""
    EMPLOYMENT_TYPES = [
        ('Founder & Full-time', 'Founder & Full-time'),
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
        ('Self-employed', 'Self-employed'),
        ('Freelance', 'Freelance'),
        ('Contract', 'Contract'),
        ('Internship', 'Internship'),
        ('Advisory / Board', 'Advisory / Board'),
    ]
    LOCATION_TYPES = [
        ('On-site', 'On-site'),
        ('Hybrid', 'Hybrid'),
        ('Remote', 'Remote'),
    ]

    title = models.CharField(max_length=120)
    employment_type = models.CharField(max_length=32, choices=EMPLOYMENT_TYPES, default='Full-time')
    company_name = models.CharField(max_length=120)
    company_logo = models.ImageField(upload_to='careers/logos/', blank=True, null=True)
    company_url = models.URLField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPES, default='Hybrid')
    start_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, default=1)
    start_year = models.PositiveSmallIntegerField(default=2023)
    end_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, blank=True, null=True)
    end_year = models.PositiveSmallIntegerField(blank=True, null=True)
    is_current = models.BooleanField(default=False, verbose_name='I am currently working in this role')
    headline_summary = models.CharField(
        max_length=180,
        blank=True,
        help_text='LinkedIn Profile Headline / Executive summary line',
    )
    industry = models.CharField(max_length=80, blank=True, default='Artificial Intelligence & Software')
    key_achievement_metric = models.CharField(max_length=120, blank=True)
    description = models.TextField(help_text='Role responsibilities & impact (one bullet per line)')
    skills = models.ManyToManyField(Skill, related_name='career_experiences', blank=True)
    media_title = models.CharField(max_length=120, blank=True)
    media_url = models.URLField(blank=True)
    media_image = models.ImageField(upload_to='careers/media/', blank=True, null=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', '-is_current', '-start_year', '-start_month']
        verbose_name = 'Career Experience'
        verbose_name_plural = 'Career Experiences'

    @property
    def date_range_label(self) -> str:
        start = format_month_year(self.start_month, self.start_year)
        end = 'Present' if self.is_current else format_month_year(self.end_month, self.end_year)
        return f'{start} – {end}' if end else start

    @property
    def duration_label(self) -> str:
        return compute_duration_label(
            self.start_month, self.start_year, self.end_month, self.end_year, self.is_current
        )

    def __str__(self) -> str:
        return f'{self.title} at {self.company_name}'


class Education(models.Model):
    """LinkedIn-complete Education model."""
    school_name = models.CharField(max_length=150)
    school_logo = models.ImageField(upload_to='education/logos/', blank=True, null=True)
    school_url = models.URLField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    degree = models.CharField(max_length=120)
    field_of_study = models.CharField(max_length=150)
    start_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, blank=True, null=True)
    start_year = models.PositiveSmallIntegerField(default=2018)
    end_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, blank=True, null=True)
    end_year = models.PositiveSmallIntegerField(blank=True, null=True)
    is_expected = models.BooleanField(default=False, verbose_name='End date is expected graduation')
    grade = models.CharField(max_length=80, blank=True)
    activities_and_societies = models.TextField(blank=True)
    description = models.TextField(blank=True)
    skills = models.ManyToManyField(Skill, related_name='educations', blank=True)
    media_title = models.CharField(max_length=120, blank=True)
    media_url = models.URLField(blank=True)
    media_image = models.ImageField(upload_to='education/media/', blank=True, null=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', '-start_year']
        verbose_name_plural = 'Education'

    @property
    def date_range_label(self) -> str:
        start = format_month_year(self.start_month, self.start_year)
        end = format_month_year(self.end_month, self.end_year)
        if end and self.is_expected:
            end = f'{end} (Expected)'
        return f'{start} – {end}' if end else start

    def __str__(self) -> str:
        return f'{self.degree} in {self.field_of_study} — {self.school_name}'


class Project(models.Model):
    """LinkedIn-complete Project showcase model."""
    name = models.CharField(max_length=140)
    tagline = models.CharField(max_length=180, blank=True)
    description = models.TextField()
    start_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, default=1)
    start_year = models.PositiveSmallIntegerField(default=2024)
    end_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, blank=True, null=True)
    end_year = models.PositiveSmallIntegerField(blank=True, null=True)
    is_current = models.BooleanField(default=False, verbose_name='Currently working on this project')
    associated_career = models.ForeignKey(
        CareerExperience, on_delete=models.SET_NULL, null=True, blank=True, related_name='projects'
    )
    associated_education = models.ForeignKey(
        Education, on_delete=models.SET_NULL, null=True, blank=True, related_name='projects'
    )
    associated_with_text = models.CharField(max_length=150, blank=True)
    project_url = models.URLField(blank=True)
    source_url = models.URLField(blank=True)
    contributors = models.CharField(
        max_length=255,
        blank=True,
        help_text='Comma-separated contributors (e.g. Smarak Haldar, Aethereal Core Team)',
    )
    impact_metric = models.CharField(max_length=100, blank=True)
    thumbnail = models.ImageField(upload_to='projects/thumbnails/', blank=True, null=True)
    skills = models.ManyToManyField(Skill, related_name='projects', blank=True)
    is_featured = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', '-is_featured', '-start_year']

    @property
    def date_range_label(self) -> str:
        start = format_month_year(self.start_month, self.start_year)
        end = 'Present' if self.is_current else format_month_year(self.end_month, self.end_year)
        return f'{start} – {end}' if end else start

    @property
    def associated_display(self) -> str:
        if self.associated_career:
            return f'{self.associated_career.title} · {self.associated_career.company_name}'
        if self.associated_education:
            return self.associated_education.school_name
        return self.associated_with_text

    def __str__(self) -> str:
        return self.name


class Course(models.Model):
    """LinkedIn-complete Course & Executive Credential model."""
    name = models.CharField(max_length=160)
    course_number = models.CharField(max_length=40, blank=True, help_text='LinkedIn Course Number / Code')
    provider = models.CharField(max_length=140, blank=True, default='Executive & Technical Specialization')
    associated_career = models.ForeignKey(
        CareerExperience, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses'
    )
    associated_education = models.ForeignKey(
        Education, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses'
    )
    completion_month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, blank=True, null=True)
    completion_year = models.PositiveSmallIntegerField(blank=True, null=True)
    credential_id = models.CharField(max_length=80, blank=True)
    credential_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    skills = models.ManyToManyField(Skill, related_name='courses', blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', '-completion_year', 'name']

    @property
    def associated_display(self) -> str:
        if self.associated_education:
            return self.associated_education.school_name
        if self.associated_career:
            return self.associated_career.company_name
        return self.provider

    def __str__(self) -> str:
        code = f' ({self.course_number})' if self.course_number else ''
        return f'{self.name}{code}'


class FamilyMember(models.Model):
    """Family showcase members rendered inside the interactive 3D Card Shuffle Deck."""
    full_name = models.CharField(max_length=120)
    relationship = models.CharField(max_length=60)
    role_or_profession = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=100, blank=True)
    milestone_badge = models.CharField(max_length=60, blank=True, default='Family Pillar')
    image = models.ImageField(upload_to='family/', blank=True, null=True)
    bio = models.TextField()
    quote = models.CharField(max_length=220, blank=True)
    favorite_memory = models.TextField(blank=True)
    accent_color = models.CharField(max_length=16, default='#22d3ee')
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Family Member'
        verbose_name_plural = 'Family Members'

    def __str__(self) -> str:
        return f'{self.full_name} ({self.relationship})'


class ContactFormConfig(models.Model):
    """Backend-controlled design, layout, theme, and copy for the Contact Smarak form."""
    LAYOUT_CHOICES = [
        ('split_glass', 'Split Executive Channels + Glass Form'),
        ('centered_spotlight', 'Centered Spotlight Card'),
        ('asymmetric_dock', 'Asymmetric 3D Dock'),
    ]
    THEME_PRESET_CHOICES = [
        ('aethereal_cyan', 'Aethereal Cyan & Indigo'),
        ('aurora_violet', 'Aurora Violet & Emerald'),
        ('solar_amber', 'Solar Gold & Obsidian'),
        ('platinum_slate', 'Platinum Ice Monochrome'),
    ]
    SURFACE_CHOICES = [
        ('glassmorphism', 'Frosted Glassmorphism'),
        ('obsidian_bordered', 'Deep Obsidian Precision Border'),
        ('elevated_mesh', 'Elevated Gradient Mesh'),
    ]

    section_badge = models.CharField(max_length=60, default='Direct Executive Line')
    heading = models.CharField(max_length=120, default='Initiate a Conversation With Smarak')
    subheading = models.TextField(
        default='Whether exploring enterprise AI architecture with Aethereal Logic Technologies, strategic advisory, or keynote speaking — configure your briefing below.'
    )
    availability_status = models.CharField(
        max_length=120,
        default='Open for Strategic Partnerships & Enterprise Briefings',
    )
    response_sla = models.CharField(max_length=80, default='Typically responds within 24 hours')
    direct_email = models.EmailField(default='smarak@aethereal-logic.com')
    office_location = models.CharField(max_length=120, default='Aethereal Logic HQ · Bengaluru, India')
    booking_url = models.URLField(blank=True)
    show_direct_channels = models.BooleanField(default=True)
    layout_style = models.CharField(max_length=32, choices=LAYOUT_CHOICES, default='split_glass')
    theme_preset = models.CharField(
        max_length=32, choices=THEME_PRESET_CHOICES, default='aethereal_cyan'
    )
    card_surface_style = models.CharField(
        max_length=32, choices=SURFACE_CHOICES, default='glassmorphism'
    )
    button_label = models.CharField(max_length=50, default='Transmit Message')
    success_title = models.CharField(max_length=100, default='Briefing Received')
    success_message = models.TextField(
        default='Thank you for reaching out. Your inquiry has been logged directly into Smarak Haldar’s executive queue.'
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Contact Form Design & Config'
        verbose_name_plural = 'Contact Form Design & Config'

    def __str__(self) -> str:
        return f'{self.heading} [{self.get_theme_preset_display()} / {self.get_layout_style_display()}]'


class ContactFormField(models.Model):
    """Dynamic form fields defined in Django Admin for Contact Smarak."""
    FIELD_TYPE_CHOICES = [
        ('text', 'Single-Line Text'),
        ('email', 'Email Address'),
        ('tel', 'Phone Number'),
        ('url', 'Website / LinkedIn URL'),
        ('select', 'Dropdown Select'),
        ('textarea', 'Multi-Line Message'),
        ('checkbox', 'Consent / Opt-in Checkbox'),
    ]
    SPAN_CHOICES = [
        ('half', 'Half Width (1/2 on desktop)'),
        ('full', 'Full Width (2/2)'),
    ]

    config = models.ForeignKey(
        ContactFormConfig, on_delete=models.CASCADE, related_name='fields'
    )
    field_key = models.SlugField(max_length=50)
    label = models.CharField(max_length=80)
    placeholder = models.CharField(max_length=140, blank=True)
    help_text = models.CharField(max_length=160, blank=True)
    field_type = models.CharField(max_length=20, choices=FIELD_TYPE_CHOICES, default='text')
    choices_csv = models.TextField(
        blank=True,
        help_text='For Dropdown Select: comma-separated options',
    )
    column_span = models.CharField(max_length=10, choices=SPAN_CHOICES, default='half')
    is_required = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']
        unique_together = [('config', 'field_key')]

    @property
    def choices_list(self) -> list[str]:
        return [item.strip() for item in self.choices_csv.split(',') if item.strip()]

    def __str__(self) -> str:
        return f'{self.label} ({self.field_type})'


class ContactSubmission(models.Model):
    """Persisted Contact Smarak submissions managed in Django Admin."""
    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('replied', 'Replied'),
        ('archived', 'Archived'),
    ]

    sender_name = models.CharField(max_length=120)
    sender_email = models.EmailField()
    subject = models.CharField(max_length=180, blank=True)
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    admin_notes = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Contact Submission'
        verbose_name_plural = 'Contact Submissions'

    def __str__(self) -> str:
        return f'{self.sender_name} <{self.sender_email}> ({self.get_status_display()})'
