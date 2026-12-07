import json
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from portfolio.models import ContactSubmission


class PortfolioSuiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_portfolio')
        User = get_user_model()
        cls.superuser = User.objects.create_superuser(
            username='test_admin',
            email='admin@aethereal-logic.com',
            password='StrongTestPassword!99',
        )

    def test_homepage_renders_all_dynamic_sections(self):
        client = Client()
        res = client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        for marker in (
            'Smarak Haldar',
            'Aethereal Logic Technologies',
            'id="intro"',
            'id="careers"',
            'id="education"',
            'id="skills"',
            'id="projects"',
            'id="courses"',
            'id="family"',
            'id="contact"',
            'id="portfolio-data"',
        ):
            self.assertIn(marker, html)

    def test_portfolio_api_returns_linkedin_details_and_design_config(self):
        client = Client()
        res = client.get('/api/portfolio/')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['intro']['full_name'], 'Smarak Haldar')
        self.assertGreaterEqual(len(data['careers']), 3)
        self.assertGreaterEqual(len(data['education']), 2)
        self.assertGreaterEqual(len(data['skills']), 10)
        self.assertGreaterEqual(len(data['projects']), 3)
        self.assertGreaterEqual(len(data['courses']), 4)
        self.assertGreaterEqual(len(data['family']), 4)
        self.assertIn('layout_style', data['contact'])
        self.assertIn('theme_preset', data['contact'])
        # Ensure LinkedIn "Demonstrated In" links populate on top skills
        top_skill = next(s for s in data['skills'] if s['name'] == 'Agentic AI & LLMs')
        self.assertGreater(len(top_skill['demonstrated_in']), 0)

    def test_dynamic_contact_submission_validation_and_persistence(self):
        client = Client()
        bad_res = client.post(
            '/api/contact/',
            data=json.dumps({'full_name': 'Jane', 'email': 'not-an-email'}),
            content_type='application/json',
        )
        self.assertEqual(bad_res.status_code, 400)
        self.assertFalse(bad_res.json()['ok'])

        good_res = client.post(
            '/api/contact/',
            data=json.dumps({
                'full_name': 'Arjun Mehta',
                'email': 'arjun@enterprise.ai',
                'organization': 'Nexus Cloud',
                'inquiry_type': 'Strategic AI Partnership (Aethereal Logic)',
                'message': 'Interested in deploying Aethereal Cortex for our engineering ops.',
                'nda_consent': True,
            }),
            content_type='application/json',
        )
        self.assertEqual(good_res.status_code, 201)
        self.assertTrue(good_res.json()['ok'])
        self.assertEqual(ContactSubmission.objects.filter(sender_email='arjun@enterprise.ai').count(), 1)

    def test_guessable_admin_urls_blocked_and_secret_admin_accessible(self):
        client = Client()
        secret_slug = settings.ADMIN_URL_PATH.strip('/')
        for decoy in ('/admin/', '/admin/login/', '/superadmin/', '/wp-admin/', '/django-admin/'):
            res = client.get(decoy)
            self.assertEqual(res.status_code, 404, f'Expected 404 for {decoy}')
            self.assertNotIn(secret_slug, res.content.decode('utf-8'))

        # Secret URL should redirect unauthenticated user to its own login page
        secret_res = client.get(f'/{settings.ADMIN_URL_PATH}')
        self.assertEqual(secret_res.status_code, 302)
        self.assertIn(secret_slug, secret_res['Location'])

        # Authenticated superuser should reach admin dashboard
        client.force_login(self.superuser)
        authed_res = client.get(f'/{settings.ADMIN_URL_PATH}')
        self.assertEqual(authed_res.status_code, 200)
        self.assertIn('Aethereal Logic', authed_res.content.decode('utf-8'))

    def test_pythonanywhere_proxy_and_csrf_settings_configured(self):
        self.assertEqual(settings.SECURE_PROXY_SSL_HEADER, ('HTTP_X_FORWARDED_PROTO', 'https'))
        self.assertTrue(len(settings.CSRF_TRUSTED_ORIGINS) >= 2)

    def test_major_github_projects_seeded_with_links_and_non_destructive_sync(self):
        res = Client().get('/api/portfolio/')
        projects = res.json()['projects']
        self.assertEqual(len(projects), 5)
        for p in projects:
            self.assertIn('github.com/Smarak-Haldar-01/', p['source_url'])
        # Preserves custom project names when re-syncing
        from portfolio.models import Project
        escapade = Project.objects.filter(name__icontains='escapade').first()
        escapade.tagline = 'Custom Executive Tagline'
        escapade.save()
        call_command('sync_github_projects')
        escapade.refresh_from_db()
        self.assertEqual(escapade.tagline, 'Custom Executive Tagline')
