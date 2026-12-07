"""
Django Super Admin customization for Smarak Haldar's Executive Portfolio.
"""
import json
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    CareerExperience,
    ContactFormConfig,
    ContactFormField,
    ContactSubmission,
    Course,
    Education,
    FamilyMember,
    HeroIntro,
    IntroMetric,
    NavigationItem,
    Project,
    SectionMeta,
    SiteSettings,
    Skill,
    SocialLink,
)

admin.site.site_header = 'Aethereal Logic · Portfolio Command'
admin.site.site_title = 'Smarak Haldar · Super Admin'
admin.site.index_title = 'Dynamic Sections, LinkedIn Credentials & Form Design'


def _image_preview(image_field, label='Preview', rounded=False):
    if not image_field:
        return '—'
    radius = '50%' if rounded else '8px'
    return format_html(
        '<img src="{}" alt="{}" style="width:44px;height:44px;object-fit:contain;background:#0f172a;padding:2px;border-radius:{};border:1px solid #334155;" />',
        image_field.url,
        label,
        radius,
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('brand_name', 'brand_subtitle', 'enable_3d_scene', 'show_scroll_telemetry', 'updated_at')
    fieldsets = (
        ('Header & Brand Identity', {
            'fields': ('site_title', 'brand_name', 'brand_subtitle', 'brand_monogram', 'header_cta_label', 'header_cta_target'),
        }),
        ('Footer & SEO', {
            'fields': ('footer_tagline', 'footer_location', 'footer_copyright', 'meta_description'),
        }),
        ('3D & Experience Controls', {
            'fields': ('enable_3d_scene', 'show_scroll_telemetry'),
        }),
    )


@admin.register(NavigationItem)
class NavigationItemAdmin(admin.ModelAdmin):
    list_display = ('label', 'target_url', 'show_in_header', 'show_in_footer', 'display_order', 'is_active')
    list_editable = ('show_in_header', 'show_in_footer', 'display_order', 'is_active')
    search_fields = ('label', 'target_url')


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ('label', 'platform', 'handle', 'show_in_hero', 'show_in_footer', 'display_order', 'is_active')
    list_editable = ('show_in_hero', 'show_in_footer', 'display_order', 'is_active')
    list_filter = ('platform', 'is_active')


@admin.register(SectionMeta)
class SectionMetaAdmin(admin.ModelAdmin):
    list_display = ('section_key', 'badge', 'title')
    search_fields = ('section_key', 'title', 'badge')


class IntroMetricInline(admin.TabularInline):
    model = IntroMetric
    extra = 1
    fields = ('value_text', 'label_text', 'sublabel_text', 'display_order')


@admin.register(HeroIntro)
class HeroIntroAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'eyebrow_badge', 'portrait_preview', 'is_active', 'updated_at')
    inlines = [IntroMetricInline]
    fieldsets = (
        ('Executive Identity', {
            'fields': ('full_name', 'eyebrow_badge', 'greeting_kicker', 'executive_title', 'summary_bio', 'profile_image'),
        }),
        ('Kinetic Headline', {
            'fields': ('headline_prefix', 'headline_accent', 'headline_suffix'),
        }),
        ('Organization & Status', {
            'fields': ('company_name', 'company_url', 'location_text', 'availability_badge', 'resume_file'),
        }),
        ('Calls to Action', {
            'fields': ('primary_cta_label', 'primary_cta_url', 'secondary_cta_label', 'secondary_cta_url'),
        }),
        ('3D WebGL Scene Parameters', {
            'fields': ('scene_primary_color', 'scene_secondary_color', 'scene_particle_count', 'is_active'),
        }),
    )

    @admin.display(description='Portrait')
    def portrait_preview(self, obj):
        return _image_preview(obj.profile_image, obj.full_name, rounded=True)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'short_code',
        'category',
        'proficiency_level',
        'proficiency_percent',
        'years_experience',
        'endorsements_count',
        'orbit_ring',
        'is_top_skill',
        'color_swatch',
        'display_order',
        'is_published',
    )
    list_filter = ('category', 'proficiency_level', 'orbit_ring', 'is_top_skill', 'is_skill_assessment_passed', 'is_published')
    list_editable = ('orbit_ring', 'is_top_skill', 'display_order', 'is_published')
    search_fields = ('name', 'short_code', 'description')
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description='Color')
    def color_swatch(self, obj):
        return format_html(
            '<span style="display:inline-block;width:16px;height:16px;border-radius:4px;background:{};border:1px solid #475569;"></span> <code>{}</code>',
            obj.accent_color,
            obj.accent_color,
        )


@admin.register(CareerExperience)
class CareerExperienceAdmin(admin.ModelAdmin):
    list_display = ('title', 'company_name', 'employment_type', 'location_type', 'date_range_label', 'is_current', 'logo_preview', 'display_order', 'is_published')
    list_filter = ('employment_type', 'location_type', 'is_current', 'is_published')
    list_editable = ('display_order', 'is_published')
    search_fields = ('title', 'company_name', 'description', 'headline_summary')
    filter_horizontal = ('skills',)
    fieldsets = (
        ('LinkedIn Role Details', {
            'fields': ('title', 'employment_type', 'company_name', 'company_logo', 'company_url', 'headline_summary', 'industry'),
        }),
        ('Location & Timeline', {
            'fields': ('location', 'location_type', 'start_month', 'start_year', 'end_month', 'end_year', 'is_current'),
        }),
        ('Impact, Description & Skills', {
            'fields': ('key_achievement_metric', 'description', 'skills'),
        }),
        ('Media & Visibility', {
            'fields': ('media_title', 'media_url', 'media_image', 'display_order', 'is_published'),
        }),
    )

    @admin.display(description='Logo')
    def logo_preview(self, obj):
        return _image_preview(obj.company_logo, obj.company_name)


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('school_name', 'degree', 'field_of_study', 'grade', 'date_range_label', 'logo_preview', 'display_order', 'is_published')
    list_filter = ('is_expected', 'is_published')
    list_editable = ('display_order', 'is_published')
    search_fields = ('school_name', 'degree', 'field_of_study', 'activities_and_societies')
    filter_horizontal = ('skills',)
    fieldsets = (
        ('Institution & Degree', {
            'fields': ('school_name', 'school_logo', 'school_url', 'location', 'degree', 'field_of_study'),
        }),
        ('Timeline & Grade', {
            'fields': ('start_month', 'start_year', 'end_month', 'end_year', 'is_expected', 'grade'),
        }),
        ('Activities, Description & Skills', {
            'fields': ('activities_and_societies', 'description', 'skills'),
        }),
        ('Media & Visibility', {
            'fields': ('media_title', 'media_url', 'media_image', 'display_order', 'is_published'),
        }),
    )

    @admin.display(description='Logo')
    def logo_preview(self, obj):
        return _image_preview(obj.school_logo, obj.school_name)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'date_range_label', 'is_current', 'is_featured', 'thumb_preview', 'display_order', 'is_published')
    list_filter = ('is_featured', 'is_current', 'is_published')
    list_editable = ('is_featured', 'display_order', 'is_published')
    search_fields = ('name', 'tagline', 'description', 'contributors')
    filter_horizontal = ('skills',)
    fieldsets = (
        ('Project Core', {
            'fields': ('name', 'tagline', 'description', 'impact_metric', 'thumbnail'),
        }),
        ('LinkedIn Timeline & Association', {
            'fields': ('start_month', 'start_year', 'end_month', 'end_year', 'is_current', 'associated_career', 'associated_education', 'associated_with_text'),
        }),
        ('Links, Contributors & Skills', {
            'fields': ('project_url', 'source_url', 'contributors', 'skills'),
        }),
        ('Display Controls', {
            'fields': ('is_featured', 'display_order', 'is_published'),
        }),
    )

    @admin.display(description='Media')
    def thumb_preview(self, obj):
        return _image_preview(obj.thumbnail, obj.name)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'course_number', 'provider', 'completion_year', 'credential_id', 'display_order', 'is_published')
    list_filter = ('completion_year', 'is_published')
    list_editable = ('display_order', 'is_published')
    search_fields = ('name', 'course_number', 'provider', 'credential_id')
    filter_horizontal = ('skills',)


@admin.register(FamilyMember)
class FamilyMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'relationship', 'role_or_profession', 'location', 'photo_preview', 'display_order', 'is_published')
    list_editable = ('display_order', 'is_published')
    search_fields = ('full_name', 'relationship', 'bio', 'quote')

    @admin.display(description='Photo')
    def photo_preview(self, obj):
        return _image_preview(obj.image, obj.full_name, rounded=True)


class ContactFormFieldInline(admin.TabularInline):
    model = ContactFormField
    extra = 1
    fields = ('field_key', 'label', 'field_type', 'column_span', 'placeholder', 'choices_csv', 'is_required', 'is_active', 'display_order')


@admin.register(ContactFormConfig)
class ContactFormConfigAdmin(admin.ModelAdmin):
    list_display = ('heading', 'layout_style', 'theme_preset', 'card_surface_style', 'is_active')
    inlines = [ContactFormFieldInline]
    fieldsets = (
        ('Section Copy & Availability', {
            'fields': ('section_badge', 'heading', 'subheading', 'availability_status', 'response_sla'),
        }),
        ('Direct Executive Channels', {
            'fields': ('direct_email', 'office_location', 'booking_url', 'show_direct_channels'),
        }),
        ('Dynamic Visual Design Controls', {
            'fields': ('layout_style', 'theme_preset', 'card_surface_style', 'button_label', 'success_title', 'success_message', 'is_active'),
        }),
    )


@admin.register(ContactSubmission)
class ContactSubmissionAdmin(admin.ModelAdmin):
    list_display = ('sender_name', 'sender_email', 'subject', 'status', 'submitted_at')
    list_filter = ('status', 'submitted_at')
    list_editable = ('status',)
    search_fields = ('sender_name', 'sender_email', 'subject', 'payload')
    readonly_fields = ('sender_name', 'sender_email', 'subject', 'formatted_payload', 'ip_address', 'submitted_at')
    exclude = ('payload',)
    actions = ('mark_replied', 'mark_in_review', 'mark_archived')

    @admin.display(description='Submitted Fields')
    def formatted_payload(self, obj):
        pretty = json.dumps(obj.payload, indent=2, ensure_ascii=False)
        return format_html('<pre style="white-space:pre-wrap;margin:0;">{}</pre>', pretty)

    @admin.action(description='Mark selected submissions as Replied')
    def mark_replied(self, request, queryset):
        queryset.update(status='replied')

    @admin.action(description='Mark selected submissions as In Review')
    def mark_in_review(self, request, queryset):
        queryset.update(status='in_review')

    @admin.action(description='Archive selected submissions')
    def mark_archived(self, request, queryset):
        queryset.update(status='archived')
