import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import { initFamilyShuffle } from './familyShuffle';
import { initScene3D } from './scene3d';
import { initSkillsOrbit } from './skillsOrbit';

gsap.registerPlugin(ScrollTrigger);

function getCookie(name) {
  const prefix = `${name}=`;
  const parts = document.cookie ? document.cookie.split(';') : [];
  for (let i = 0; i < parts.length; i++) {
    const cookie = parts[i].trim();
    if (cookie.startsWith(prefix)) {
      return decodeURIComponent(cookie.slice(prefix.length));
    }
  }
  return '';
}

function initScrollAndParallax() {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Smooth inertia scroll via Lenis synced into GSAP ScrollTrigger
  let lenis = null;
  if (!reducedMotion) {
    lenis = new Lenis({
      duration: 1.15,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
    });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => {
      lenis.raf(time * 1000);
    });
    gsap.ticker.lagSmoothing(0);
  }

  // Smooth anchor scrolling for both #section and /#section on homepage
  document.querySelectorAll('a[href^="#"], a[href^="/#"]').forEach((anchor) => {
    anchor.addEventListener('click', (e) => {
      const rawHref = anchor.getAttribute('href');
      if (!rawHref || rawHref === '#' || rawHref === '/#') return;
      if (rawHref.startsWith('/#') && window.location.pathname !== '/') return;
      const targetId = rawHref.startsWith('/#') ? rawHref.slice(1) : rawHref;
      const targetEl = document.querySelector(targetId);
      if (!targetEl) return;
      e.preventDefault();
      if (lenis) {
        lenis.scrollTo(targetEl, { offset: -76 });
      } else {
        targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
      // Close mobile drawer if open
      closeMobileMenu();
    });
  });

  if (reducedMotion) return;

  // Multi-layer scroll parallax
  document.querySelectorAll('[data-parallax-speed]').forEach((el) => {
    const speed = parseFloat(el.dataset.parallaxSpeed || '0.15');
    gsap.to(el, {
      yPercent: speed * -100,
      ease: 'none',
      scrollTrigger: {
        trigger: el.closest('section') || el,
        start: 'top bottom',
        end: 'bottom top',
        scrub: true,
      },
    });
  });

  // Scrubbed 3D perspective depth transforms directly tied to scroll position
  document.querySelectorAll('[data-scroll-3d]').forEach((el) => {
    gsap.fromTo(
      el,
      {
        opacity: 0.2,
        y: 52,
        rotateX: 11,
        scale: 0.95,
        transformPerspective: 1200,
      },
      {
        opacity: 1,
        y: 0,
        rotateX: 0,
        scale: 1,
        ease: 'power2.out',
        scrollTrigger: {
          trigger: el,
          start: 'top 95%',
          end: 'top 54%',
          scrub: 0.75,
        },
      }
    );
  });

  // Careers vertical spine glow progression
  const spineProgress = document.getElementById('careers-spine-progress');
  const careersSection = document.getElementById('careers');
  if (spineProgress && careersSection) {
    gsap.fromTo(
      spineProgress,
      { scaleY: 0 },
      {
        scaleY: 1,
        ease: 'none',
        transformOrigin: 'top center',
        scrollTrigger: {
          trigger: careersSection,
          start: 'top 65%',
          end: 'bottom 75%',
          scrub: true,
        },
      }
    );
  }
}

function init3DTiltAndSpotlight() {
  const isFinePointer = window.matchMedia('(pointer: fine)').matches;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!isFinePointer || reducedMotion) return;

  document.querySelectorAll('.spotlight-card').forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      const rect = card.getBoundingClientRect();
      card.style.setProperty('--mx', `${e.clientX - rect.left}px`);
      card.style.setProperty('--my', `${e.clientY - rect.top}px`);
    });
  });

  document.querySelectorAll('.tilt-3d-target').forEach((el) => {
    const maxTilt = parseFloat(el.dataset.tiltMax || '7');
    el.addEventListener('pointermove', (e) => {
      const rect = el.getBoundingClientRect();
      const nx = (e.clientX - rect.left) / rect.width - 0.5;
      const ny = (e.clientY - rect.top) / rect.height - 0.5;
      el.style.transform = `perspective(1200px) rotateX(${(-ny * maxTilt).toFixed(2)}deg) rotateY(${(nx * maxTilt).toFixed(2)}deg) translateZ(6px)`;
    });
    el.addEventListener('pointerleave', () => {
      el.style.transform = 'perspective(1200px) rotateX(0deg) rotateY(0deg) translateZ(0px)';
    });
  });
}

let closeMobileMenu = () => {};

function initHeaderAndNavigation() {
  const header = document.getElementById('site-header');
  const progressBar = document.getElementById('scroll-progress-bar');
  const telemetryDepth = document.getElementById('telemetry-depth-val');
  const menuBtn = document.getElementById('mobile-menu-toggle');
  const mobileDrawer = document.getElementById('mobile-nav-drawer');
  const mobileBackdrop = document.getElementById('mobile-nav-backdrop');
  const mobileCloseBtn = document.getElementById('mobile-nav-close');

  const updateScrollChrome = () => {
    const scrollY = window.scrollY;
    const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const pct = Math.min(100, Math.max(0, (scrollY / max) * 100));

    if (progressBar) {
      progressBar.style.width = `${pct.toFixed(2)}%`;
    }
    if (telemetryDepth) {
      telemetryDepth.textContent = `${Math.round(pct)}%`;
    }
    if (header) {
      header.classList.toggle('bg-obsidian-950/85', scrollY > 36);
      header.classList.toggle('border-white/10', scrollY > 36);
      header.classList.toggle('shadow-2xl', scrollY > 36);
    }
  };

  window.addEventListener('scroll', updateScrollChrome, { passive: true });
  updateScrollChrome();

  // Scroll Spy highlighting active navigation anchor & right-edge coordinate rail
  const navLinks = document.querySelectorAll('[data-nav-anchor]');
  const railLinks = document.querySelectorAll('[data-rail-anchor]');
  const sections = document.querySelectorAll('section[id]');
  if ('IntersectionObserver' in window && sections.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const id = `#${entry.target.id}`;
          navLinks.forEach((link) => {
            const href = link.getAttribute('href') || '';
            const active = href === id || href === `/${id}`;
            link.classList.toggle('text-cyan-300', active);
            link.classList.toggle('bg-white/[0.06]', active);
          });
          railLinks.forEach((rail) => {
            const active = rail.dataset.railAnchor === id;
            const dot = rail.querySelector('.rail-dot');
            rail.classList.toggle('text-cyan-300', active);
            if (dot) {
              dot.classList.toggle('bg-cyan-400', active);
              dot.classList.toggle('border-cyan-300', active);
              dot.classList.toggle('scale-150', active);
              dot.classList.toggle('shadow-[0_0_12px_#22d3ee]', active);
            }
          });
        });
      },
      { rootMargin: '-38% 0px -52% 0px' }
    );
    sections.forEach((sec) => observer.observe(sec));
  }

  closeMobileMenu = () => {
    if (!mobileDrawer || !menuBtn) return;
    mobileDrawer.classList.add('translate-x-full', 'pointer-events-none', 'opacity-0');
    if (mobileBackdrop) mobileBackdrop.classList.add('hidden');
    menuBtn.setAttribute('aria-expanded', 'false');
    document.body.style.overflow = '';
  };

  const openMobileMenu = () => {
    if (!mobileDrawer || !menuBtn) return;
    mobileDrawer.classList.remove('translate-x-full', 'pointer-events-none', 'opacity-0');
    if (mobileBackdrop) mobileBackdrop.classList.remove('hidden');
    menuBtn.setAttribute('aria-expanded', 'true');
    document.body.style.overflow = 'hidden';
  };

  if (menuBtn) {
    menuBtn.addEventListener('click', () => {
      const expanded = menuBtn.getAttribute('aria-expanded') === 'true';
      if (expanded) closeMobileMenu();
      else openMobileMenu();
    });
  }
  if (mobileCloseBtn) mobileCloseBtn.addEventListener('click', closeMobileMenu);
  if (mobileBackdrop) mobileBackdrop.addEventListener('click', closeMobileMenu);
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeMobileMenu();
  });
}

function initProjectInspectorModal(projects = []) {
  const modal = document.getElementById('project-modal');
  const modalBody = document.getElementById('project-modal-body');
  const closeBtn = document.getElementById('project-modal-close');
  if (!modal || !modalBody) return;

  const closeModal = () => {
    modal.classList.add('hidden');
    document.body.style.overflow = '';
  };

  const openProject = (projId) => {
    const project = projects.find((p) => String(p.id) === String(projId));
    if (!project) return;

    modalBody.innerHTML = '';

    const meta = document.createElement('div');
    meta.className = 'flex flex-wrap items-center gap-2 text-xs text-cyan-300 font-mono mb-2';
    meta.textContent = `${project.date_range}${project.associated_with ? ' · ' + project.associated_with : ''}`;
    modalBody.appendChild(meta);

    const h3 = document.createElement('h3');
    h3.className = 'font-display-tight text-2xl sm:text-3xl font-bold text-white mb-2';
    h3.textContent = project.name;
    modalBody.appendChild(h3);

    if (project.tagline) {
      const tag = document.createElement('p');
      tag.className = 'text-sm text-slate-300 mb-4';
      tag.textContent = project.tagline;
      modalBody.appendChild(tag);
    }

    if (project.thumbnail_url) {
      const mediaBox = document.createElement('div');
      mediaBox.className =
        'relative flex h-56 sm:h-64 w-full items-center justify-center overflow-hidden rounded-2xl border border-white/10 bg-slate-950/90 p-3 mb-5';
      const echo = document.createElement('img');
      echo.src = project.thumbnail_url;
      echo.alt = '';
      echo.setAttribute('aria-hidden', 'true');
      echo.className =
        'pointer-events-none absolute inset-0 h-full w-full scale-125 object-cover opacity-25 blur-2xl';
      const img = document.createElement('img');
      img.src = project.thumbnail_url;
      img.alt = project.name;
      img.className = 'relative z-10 max-h-full max-w-full h-auto w-auto object-contain rounded-xl';
      mediaBox.appendChild(echo);
      mediaBox.appendChild(img);
      modalBody.appendChild(mediaBox);
    }

    if (project.impact_metric) {
      const imp = document.createElement('div');
      imp.className =
        'rounded-xl border border-emerald-400/25 bg-emerald-400/10 px-4 py-2.5 text-sm font-semibold text-emerald-200 mb-5';
      imp.textContent = `Impact: ${project.impact_metric}`;
      modalBody.appendChild(imp);
    }

    const list = document.createElement('ul');
    list.className = 'space-y-2 text-sm text-slate-300 leading-relaxed mb-5';
    (project.bullets || []).forEach((b) => {
      const li = document.createElement('li');
      li.className = 'flex gap-2';
      const dot = document.createElement('span');
      dot.className = 'text-cyan-400';
      dot.textContent = '▹';
      const txt = document.createElement('span');
      txt.textContent = b;
      li.appendChild(dot);
      li.appendChild(txt);
      list.appendChild(li);
    });
    modalBody.appendChild(list);

    if (project.contributors && project.contributors.length) {
      const contrib = document.createElement('div');
      contrib.className = 'text-xs text-slate-400 mb-5';
      contrib.textContent = `Contributors: ${project.contributors.join(', ')}`;
      modalBody.appendChild(contrib);
    }

    if (project.skills && project.skills.length) {
      const skWrap = document.createElement('div');
      skWrap.className = 'flex flex-wrap gap-2 mb-6';
      project.skills.forEach((sk) => {
        const chip = document.createElement('span');
        chip.className = 'skill-pill';
        chip.textContent = sk.name;
        skWrap.appendChild(chip);
      });
      modalBody.appendChild(skWrap);
    }

    if (project.project_url || project.source_url) {
      const actions = document.createElement('div');
      actions.className = 'flex flex-wrap gap-3';
      if (project.project_url) {
        const a = document.createElement('a');
        a.href = project.project_url;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        a.className =
          'inline-flex items-center gap-2 rounded-xl bg-cyan-400 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-cyan-300 transition-colors';
        a.textContent = 'Visit Project ↗';
        actions.appendChild(a);
      }
      if (project.source_url) {
        const s = document.createElement('a');
        s.href = project.source_url;
        s.target = '_blank';
        s.rel = 'noopener noreferrer';
        s.className =
          'inline-flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-4 py-2.5 text-sm font-semibold text-white hover:bg-white/10 transition-colors';
        s.textContent = project.source_url.includes('github.com')
          ? 'GitHub Repo ↗'
          : 'View Source / Paper ↗';
        actions.appendChild(s);
      }
      modalBody.appendChild(actions);
    }

    modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  };

  document.querySelectorAll('[data-inspect-project]').forEach((btn) => {
    btn.addEventListener('click', () => openProject(btn.dataset.inspectProject));
  });

  if (closeBtn) closeBtn.addEventListener('click', closeModal);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !modal.classList.contains('hidden')) closeModal();
  });
}

function initDynamicContactForm() {
  const form = document.getElementById('dynamic-contact-form');
  const statusBanner = document.getElementById('contact-form-status');
  const successCard = document.getElementById('contact-success-card');
  const resetBtn = document.getElementById('contact-send-another');
  if (!form) return;

  const submitBtn = form.querySelector('button[type="submit"]');
  const originalBtnText = submitBtn ? submitBtn.textContent : 'Send';

  const clearErrors = () => {
    form.querySelectorAll('[data-field-error]').forEach((el) => {
      el.textContent = '';
      el.classList.add('hidden');
    });
    if (statusBanner) {
      statusBanner.textContent = '';
      statusBanner.classList.add('hidden');
    }
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearErrors();

    const payload = {};
    const elements = Array.from(form.elements);
    elements.forEach((el) => {
      if (!el.name || el.name === 'csrfmiddlewaretoken') return;
      if (el.type === 'checkbox') {
        payload[el.name] = el.checked;
      } else {
        payload[el.name] = el.value;
      }
    });

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Transmitting...';
    }

    try {
      const csrfToken =
        form.querySelector('input[name="csrfmiddlewaretoken"]')?.value || getCookie('csrftoken');
      const res = await fetch('/api/contact/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (!res.ok || !data.ok) {
        if (data.errors) {
          Object.entries(data.errors).forEach(([key, msg]) => {
            const errEl = form.querySelector(`[data-field-error="${key}"]`);
            if (errEl) {
              errEl.textContent = msg;
              errEl.classList.remove('hidden');
            }
          });
        }
        if (statusBanner) {
          statusBanner.textContent = data.error || 'Unable to submit form. Please check your entries.';
          statusBanner.classList.remove('hidden');
        }
      } else {
        form.classList.add('hidden');
        if (successCard) {
          const titleEl = document.getElementById('contact-success-title');
          const msgEl = document.getElementById('contact-success-message');
          if (titleEl && data.title) titleEl.textContent = data.title;
          if (msgEl && data.message) msgEl.textContent = data.message;
          successCard.classList.remove('hidden');
        }
        form.reset();
      }
    } catch (err) {
      if (statusBanner) {
        statusBanner.textContent = 'Network issue occurred. Please retry in a moment.';
        statusBanner.classList.remove('hidden');
      }
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = originalBtnText;
      }
    }
  });

  if (resetBtn && successCard) {
    resetBtn.addEventListener('click', () => {
      successCard.classList.add('hidden');
      form.classList.remove('hidden');
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const dataNode = document.getElementById('portfolio-data');
  let portfolio = {};
  if (dataNode) {
    try {
      portfolio = JSON.parse(dataNode.textContent);
    } catch (e) {
      portfolio = {};
    }
  }

  const canvas = document.getElementById('bg-webgl-canvas');
  initScene3D(canvas, {
    enabled: portfolio.site?.enable_3d_scene ?? true,
    primaryColor: portfolio.intro?.scene_primary_color || '#22d3ee',
    secondaryColor: portfolio.intro?.scene_secondary_color || '#818cf8',
    particleCount: portfolio.intro?.scene_particle_count || 900,
  });

  initHeaderAndNavigation();
  initScrollAndParallax();
  init3DTiltAndSpotlight();
  initSkillsOrbit(portfolio.skills || []);
  initFamilyShuffle(portfolio.family || []);
  initProjectInspectorModal(portfolio.projects || []);
  initDynamicContactForm();

  // Wire skill-jump buttons across Careers, Education, Projects, and Courses
  document.querySelectorAll('[data-jump-skill]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (typeof window.__selectPortfolioSkill === 'function') {
        window.__selectPortfolioSkill(btn.dataset.jumpSkill);
      }
    });
  });

  // Back to top button
  const topBtn = document.getElementById('back-to-top-btn');
  if (topBtn) {
    topBtn.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
});
