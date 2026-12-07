# Smarak Haldar — Executive Portfolio (CEO & Founder, Aethereal Logic Technologies)

A 3D scroll-animated, multi-layer parallax portfolio built with **Django 4.2**, **Tailwind CSS**, **Three.js (WebGL)**, **GSAP + ScrollTrigger**, and **Lenis**, with every section driven dynamically from the Django database and manageable via a shielded, non-guessable Django Super Admin URL.

## Key Capabilities

- **3D Scroll Choreography & Parallax (`scene3d.js` + GSAP)**: Fixed WebGL Three.js neural icosahedron, torus-knot point shell, gyroscopic orbital rings, and volumetric particle constellation tied to scroll depth and pointer parallax.
- **Dynamic LinkedIn-Complete Sections**:
  - **Intro**: Executive headline, kinetic gradient typography, 3D tilt portrait card, live availability, social links, and dynamic KPI metrics.
  - **Careers**: Title, employment type, company logo/link, location & location type, auto-calculated duration, headline summary, executive impact callouts, skills, and media attachments.
  - **Education**: School logo, degree, field of study, expected/completed dates, grade/GPA, activities & societies, and skills.
  - **Skills (Rotational/Revolutional Orbit + Inspector)**: Multi-ring orbital visualization with counter-rotated upright labels, hover deceleration, category filters, Play/Pause, Matrix view toggle, and LinkedIn "Demonstrated In" links across Careers, Projects, Education, and Courses.
  - **Projects**: LinkedIn project metadata, contributors, associated roles/schools, impact metrics, skill chips, and interactive Case Study Inspector modal.
  - **Courses**: Course codes/numbers, providers, credential IDs, verification links, and skills.
  - **Family (Interactive 3D Card Shuffle Deck)**: Tactile stacked portrait card deck supporting drag/swipe gestures, Next/Prev card toss animations, randomized riffle shuffle, keyboard arrow navigation, and synchronized member spotlight.
  - **Contact Smarak (Backend-Driven Dynamic Design)**: Configure `layout_style`, `theme_preset`, `card_surface_style`, availability text, and add/reorder/edit custom form fields directly from Django Admin. Submissions persist in `ContactSubmission`.
- **Shielded Non-Guessable Django Admin**: Configured via `ADMIN_URL_PATH` in `.env`. Guessable paths (`/admin/`, `/superadmin/`, `/wp-admin/`, etc.) explicitly return a clean `404` page without exposing URL patterns.

## Local Quickstart (`D:\Projects\smarak-haldar-portfolio`)

```powershell
# 1. Apply migrations & seed portfolio data (if not already run)
python manage.py migrate
python manage.py seed_portfolio

# 2. Check your secret non-guessable Django Admin URL
python manage.py show_admin_url

# 3. Rebuild frontend assets after editing frontend/css or frontend/js
npm run build

# 4. Run development server
python manage.py runserver
```

## Free Cloud Hosting (PythonAnywhere)

See [deploy/PYTHONANYWHERE_HOSTING.md](deploy/PYTHONANYWHERE_HOSTING.md) for the complete free-tier deployment walkthrough, WSGI template ([deploy/pythonanywhere_wsgi.py](deploy/pythonanywhere_wsgi.py)), and pre-built upload bundle generator ([deploy/build_bundle.py](deploy/build_bundle.py)).

## Security Reminder

- Never commit `.env` (it stores `DJANGO_SECRET_KEY` and `ADMIN_URL_PATH`).
- Change the seeded superuser password immediately after first login via Django Admin.
- Rotate `ADMIN_URL_PATH` in `.env` at any time to change your private admin portal address.
