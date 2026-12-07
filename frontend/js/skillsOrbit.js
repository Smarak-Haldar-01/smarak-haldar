/**
 * UI/UX-friendly Rotational / Revolutional Skills Arena + LinkedIn Skill Inspector.
 * - Counter-rotated upright pills stay readable at every orbital angle.
 * - Hovering or focusing smoothly decelerates motion so nodes are effortless to click.
 * - Includes Category Filters, Play/Pause, Matrix Toggle, and LinkedIn "Demonstrated In" links.
 */
export function initSkillsOrbit(skills = []) {
  const root = document.getElementById('skills-interactive-root');
  if (!root || !skills.length) return null;

  const arena = document.getElementById('skills-orbit-arena');
  const nodesLayer = document.getElementById('skills-orbit-nodes');
  const mobileStrip = document.getElementById('skills-mobile-strip');
  const matrixGrid = document.getElementById('skills-matrix-grid');
  const filterBar = document.getElementById('skills-category-filters');
  const togglePlayBtn = document.getElementById('skills-toggle-play');
  const toggleViewBtn = document.getElementById('skills-toggle-view');
  const inspectorEl = document.getElementById('skills-inspector-card');
  const prevBtn = document.getElementById('skill-prev-btn');
  const nextBtn = document.getElementById('skill-next-btn');

  if (!arena || !nodesLayer || !inspectorEl) return null;

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let isPlaying = !reducedMotion;
  let viewMode = 'orbit'; // 'orbit' | 'matrix'
  let activeCategory = 'all';
  let selectedSlug = skills[0].slug;
  let isHoveringArena = false;
  let isHoveringNode = false;
  let speedFactor = isPlaying ? 1 : 0;

  const ringAngles = { 1: 0.4, 2: 2.1, 3: 4.0 };
  const ringSpeeds = { 1: 0.22, 2: -0.15, 3: 0.11 };
  const ringBuckets = { 1: [], 2: [], 3: [] };

  skills.forEach((s) => {
    const ring = ringBuckets[s.orbit_ring] ? s.orbit_ring : 2;
    ringBuckets[ring].push(s);
  });

  // Build Category Filter Chips safely
  const categories = [{ key: 'all', label: `All (${skills.length})` }];
  const seenCats = new Map();
  skills.forEach((s) => {
    if (!seenCats.has(s.category)) {
      seenCats.set(s.category, { label: s.category_label, count: 1 });
    } else {
      seenCats.get(s.category).count += 1;
    }
  });
  seenCats.forEach((val, key) => {
    categories.push({ key, label: `${val.label} (${val.count})` });
  });

  const filterButtons = [];
  if (filterBar) {
    filterBar.innerHTML = '';
    categories.forEach((cat) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = cat.label;
      btn.dataset.category = cat.key;
      btn.className =
        'rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all ' +
        (cat.key === 'all'
          ? 'border-cyan-400/60 bg-cyan-400/15 text-cyan-200 shadow-sm'
          : 'border-white/10 bg-white/[0.03] text-slate-300 hover:border-white/25 hover:text-white');
      btn.addEventListener('click', () => {
        activeCategory = cat.key;
        syncCategoryUI();
      });
      filterBar.appendChild(btn);
      filterButtons.push(btn);
    });
  }

  // Build Orbital Nodes
  const nodeEntries = [];
  nodesLayer.innerHTML = '';

  [1, 2, 3].forEach((ringNum) => {
    const bucket = ringBuckets[ringNum];
    bucket.forEach((skill, idx) => {
      const wrapper = document.createElement('div');
      wrapper.className = 'orbit-node';

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'orbit-node-btn';
      btn.style.setProperty('--node-color', skill.accent_color || '#22d3ee');
      btn.dataset.slug = skill.slug;
      btn.setAttribute('aria-label', `${skill.name} — ${skill.proficiency_level}`);

      const dot = document.createElement('span');
      dot.className = 'inline-block h-2 w-2 rounded-full shrink-0';
      dot.style.backgroundColor = skill.accent_color || '#22d3ee';
      dot.style.boxShadow = `0 0 10px ${skill.accent_color || '#22d3ee'}`;

      const codeSpan = document.createElement('span');
      codeSpan.className = 'font-mono text-[10px] font-bold tracking-wider sm:opacity-75';
      codeSpan.textContent = skill.short_code;

      const labelSpan = document.createElement('span');
      labelSpan.className = 'hidden sm:inline max-w-[106px] truncate';
      labelSpan.textContent = skill.name;

      btn.appendChild(dot);
      btn.appendChild(codeSpan);
      btn.appendChild(labelSpan);

      btn.addEventListener('pointerenter', () => {
        isHoveringNode = true;
      });
      btn.addEventListener('pointerleave', () => {
        isHoveringNode = false;
      });
      btn.addEventListener('click', () => selectSkill(skill.slug));
      btn.addEventListener('focus', () => {
        isHoveringNode = true;
        selectSkill(skill.slug);
      });
      btn.addEventListener('blur', () => {
        isHoveringNode = false;
      });

      wrapper.appendChild(btn);
      nodesLayer.appendChild(wrapper);

      nodeEntries.push({
        skill,
        ringNum,
        basePhase: (idx / Math.max(1, bucket.length)) * Math.PI * 2,
        wrapper,
        btn,
      });
    });
  });

  // Build Mobile Full-Name Quick-Select Strip (< sm)
  const mobileStripButtons = [];
  if (mobileStrip) {
    mobileStrip.innerHTML = '';
    skills.forEach((skill) => {
      const pill = document.createElement('button');
      pill.type = 'button';
      pill.dataset.slug = skill.slug;
      pill.className =
        'shrink-0 inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-xs font-medium text-slate-200 transition-colors';
      const dot = document.createElement('span');
      dot.className = 'h-1.5 w-1.5 rounded-full';
      dot.style.backgroundColor = skill.accent_color || '#22d3ee';
      const txt = document.createElement('span');
      txt.textContent = skill.name;
      pill.appendChild(dot);
      pill.appendChild(txt);
      pill.addEventListener('click', () => selectSkill(skill.slug));
      mobileStrip.appendChild(pill);
      mobileStripButtons.push({ skill, pill });
    });
  }

  // Build Structured Matrix Grid View
  const matrixButtons = [];
  if (matrixGrid) {
    matrixGrid.innerHTML = '';
    skills.forEach((skill) => {
      const card = document.createElement('button');
      card.type = 'button';
      card.dataset.slug = skill.slug;
      card.className =
        'text-left rounded-2xl border border-white/10 bg-white/[0.03] p-4 transition-all hover:border-cyan-400/40 hover:bg-white/[0.06] focus:outline-none';

      const topRow = document.createElement('div');
      topRow.className = 'flex items-center justify-between gap-2 mb-2';

      const nameEl = document.createElement('span');
      nameEl.className = 'font-semibold text-sm text-white';
      nameEl.textContent = skill.name;

      const pctEl = document.createElement('span');
      pctEl.className = 'font-mono text-xs text-cyan-300';
      pctEl.textContent = `${skill.proficiency_percent}%`;

      topRow.appendChild(nameEl);
      topRow.appendChild(pctEl);

      const metaEl = document.createElement('div');
      metaEl.className = 'flex flex-wrap items-center gap-2 text-[11px] text-slate-400 mb-2.5';
      metaEl.textContent = `${skill.proficiency_level} · ${skill.years_experience} yrs · ${skill.endorsements_count} endorsements`;

      const barTrack = document.createElement('div');
      barTrack.className = 'h-1.5 w-full rounded-full bg-slate-800 overflow-hidden';
      const barFill = document.createElement('div');
      barFill.className = 'h-full rounded-full';
      barFill.style.width = `${skill.proficiency_percent}%`;
      barFill.style.backgroundColor = skill.accent_color || '#22d3ee';
      barTrack.appendChild(barFill);

      card.appendChild(topRow);
      card.appendChild(metaEl);
      card.appendChild(barTrack);

      card.addEventListener('click', () => selectSkill(skill.slug));
      matrixGrid.appendChild(card);
      matrixButtons.push({ skill, card });
    });
  }

  function renderInspector(skill) {
    const color = skill.accent_color || '#22d3ee';
    inspectorEl.innerHTML = '';

    // Header row
    const header = document.createElement('div');
    header.className = 'flex flex-wrap items-start justify-between gap-3 mb-4';

    const titleWrap = document.createElement('div');
    const catPill = document.createElement('span');
    catPill.className =
      'inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider text-slate-300 mb-2';
    catPill.textContent = skill.category_label;

    const title = document.createElement('h3');
    title.className = 'font-display-tight text-2xl font-bold text-white';
    title.textContent = skill.name;

    titleWrap.appendChild(catPill);
    titleWrap.appendChild(title);

    const badgeCol = document.createElement('div');
    badgeCol.className =
      'flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl border border-white/15 font-mono text-xs font-bold text-white shadow-lg';
    badgeCol.style.background = `linear-gradient(135deg, ${color}33, rgba(15,23,42,0.9))`;
    badgeCol.style.borderColor = `${color}66`;
    badgeCol.textContent = skill.short_code;

    header.appendChild(titleWrap);
    header.appendChild(badgeCol);
    inspectorEl.appendChild(header);

    // LinkedIn Verification & Top Skill Badges
    if (skill.is_top_skill || skill.is_skill_assessment_passed) {
      const badges = document.createElement('div');
      badges.className = 'flex flex-wrap gap-2 mb-4';
      if (skill.is_top_skill) {
        const b = document.createElement('span');
        b.className =
          'inline-flex items-center gap-1 rounded-full border border-amber-400/30 bg-amber-400/10 px-2.5 py-1 text-[11px] font-semibold text-amber-200';
        b.textContent = '★ LinkedIn Top Skill';
        badges.appendChild(b);
      }
      if (skill.is_skill_assessment_passed) {
        const v = document.createElement('span');
        v.className =
          'inline-flex items-center gap-1 rounded-full border border-emerald-400/30 bg-emerald-400/10 px-2.5 py-1 text-[11px] font-semibold text-emerald-200';
        v.textContent = '✓ Assessment Verified';
        badges.appendChild(v);
      }
      inspectorEl.appendChild(badges);
    }

    // Description
    if (skill.description) {
      const desc = document.createElement('p');
      desc.className = 'text-sm leading-relaxed text-slate-300 mb-5';
      desc.textContent = skill.description;
      inspectorEl.appendChild(desc);
    }

    // LinkedIn Metrics Grid
    const statsGrid = document.createElement('div');
    statsGrid.className = 'grid grid-cols-3 gap-2.5 mb-5';
    const statItems = [
      { label: 'Proficiency', value: `${skill.proficiency_percent}%` },
      { label: 'Experience', value: `${skill.years_experience} yrs` },
      { label: 'Endorsements', value: `${skill.endorsements_count}+` },
    ];
    statItems.forEach((st) => {
      const box = document.createElement('div');
      box.className = 'rounded-xl border border-white/10 bg-slate-950/60 p-3';
      const val = document.createElement('div');
      val.className = 'font-display-tight text-lg font-bold text-white';
      val.textContent = st.value;
      const lbl = document.createElement('div');
      lbl.className = 'text-[11px] text-slate-400';
      lbl.textContent = st.label;
      box.appendChild(val);
      box.appendChild(lbl);
      statsGrid.appendChild(box);
    });
    inspectorEl.appendChild(statsGrid);

    // Animated Proficiency Bar
    const barHeader = document.createElement('div');
    barHeader.className = 'flex items-center justify-between text-xs text-slate-400 mb-1.5';
    const lvlSpan = document.createElement('span');
    lvlSpan.textContent = `Mastery Level: ${skill.proficiency_level}`;
    const pctSpan = document.createElement('span');
    pctSpan.className = 'font-mono text-white';
    pctSpan.textContent = `${skill.proficiency_percent}%`;
    barHeader.appendChild(lvlSpan);
    barHeader.appendChild(pctSpan);

    const barBg = document.createElement('div');
    barBg.className = 'h-2 w-full rounded-full bg-slate-800/90 overflow-hidden mb-5';
    const barFg = document.createElement('div');
    barFg.className = 'h-full rounded-full transition-all duration-500';
    barFg.style.width = `${skill.proficiency_percent}%`;
    barFg.style.background = `linear-gradient(90deg, ${color}, #818cf8)`;
    barBg.appendChild(barFg);
    inspectorEl.appendChild(barHeader);
    inspectorEl.appendChild(barBg);

    // LinkedIn "Demonstrated In" Associations
    const assocWrap = document.createElement('div');
    const assocLabel = document.createElement('div');
    assocLabel.className = 'text-[11px] font-semibold uppercase tracking-[0.16em] text-slate-400 mb-2.5';
    assocLabel.textContent = 'Where Demonstrated (LinkedIn Links)';
    assocWrap.appendChild(assocLabel);

    const assocList = document.createElement('div');
    assocList.className = 'flex flex-wrap gap-2';
    if (skill.demonstrated_in && skill.demonstrated_in.length) {
      skill.demonstrated_in.forEach((item) => {
        const link = document.createElement('a');
        link.href = item.anchor;
        link.className =
          'inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.04] px-2.5 py-1.5 text-xs text-slate-200 transition-colors hover:border-cyan-400/50 hover:bg-cyan-400/10 hover:text-white';
        const kind = document.createElement('span');
        kind.className = 'font-mono text-[10px] uppercase text-cyan-300';
        kind.textContent = item.type;
        const txt = document.createElement('span');
        txt.textContent = item.label;
        link.appendChild(kind);
        link.appendChild(txt);
        assocList.appendChild(link);
      });
    } else {
      const none = document.createElement('span');
      none.className = 'text-xs text-slate-500';
      none.textContent = 'Core Leadership & Technical Capability';
      assocList.appendChild(none);
    }
    assocWrap.appendChild(assocList);
    inspectorEl.appendChild(assocWrap);
  }

  function syncCategoryUI() {
    filterButtons.forEach((btn) => {
      const active = btn.dataset.category === activeCategory;
      btn.className =
        'rounded-full border px-3.5 py-1.5 text-xs font-semibold transition-all ' +
        (active
          ? 'border-cyan-400/60 bg-cyan-400/15 text-cyan-200 shadow-sm'
          : 'border-white/10 bg-white/[0.03] text-slate-300 hover:border-white/25 hover:text-white');
    });

    nodeEntries.forEach(({ skill, btn }) => {
      const matches = activeCategory === 'all' || skill.category === activeCategory;
      btn.classList.toggle('is-dimmed', !matches);
    });

    matrixButtons.forEach(({ skill, card }) => {
      const matches = activeCategory === 'all' || skill.category === activeCategory;
      card.classList.toggle('hidden', !matches);
    });

    mobileStripButtons.forEach(({ skill, pill }) => {
      const matches = activeCategory === 'all' || skill.category === activeCategory;
      pill.classList.toggle('hidden', !matches);
    });

    const selected = skills.find((s) => s.slug === selectedSlug);
    if (selected && activeCategory !== 'all' && selected.category !== activeCategory) {
      const firstMatch = skills.find((s) => s.category === activeCategory);
      if (firstMatch) selectSkill(firstMatch.slug);
    }
  }

  function selectSkill(slug) {
    const found = skills.find((s) => s.slug === slug);
    if (!found) return;
    selectedSlug = found.slug;

    nodeEntries.forEach(({ skill, btn }) => {
      btn.classList.toggle('is-active', skill.slug === selectedSlug);
    });

    matrixButtons.forEach(({ skill, card }) => {
      const isSelected = skill.slug === selectedSlug;
      card.classList.toggle('border-cyan-400/60', isSelected);
      card.classList.toggle('bg-cyan-400/10', isSelected);
    });

    mobileStripButtons.forEach(({ skill, pill }) => {
      const isSelected = skill.slug === selectedSlug;
      pill.classList.toggle('border-cyan-400/60', isSelected);
      pill.classList.toggle('bg-cyan-400/15', isSelected);
      pill.classList.toggle('text-white', isSelected);
    });

    const tracks = arena.querySelectorAll('.orbit-track');
    tracks.forEach((t, i) => {
      t.classList.toggle('is-highlighted', i + 1 === found.orbit_ring);
    });

    renderInspector(found);
  }

  // Hover deceleration on orbit arena
  arena.addEventListener('pointerenter', (e) => {
    if (e.pointerType === 'mouse') isHoveringArena = true;
  });
  arena.addEventListener('pointerleave', () => {
    isHoveringArena = false;
  });

  if (togglePlayBtn) {
    togglePlayBtn.addEventListener('click', () => {
      isPlaying = !isPlaying;
      togglePlayBtn.textContent = isPlaying ? 'Pause Orbit' : 'Resume Orbit';
      togglePlayBtn.setAttribute('aria-pressed', String(!isPlaying));
    });
  }

  if (toggleViewBtn) {
    toggleViewBtn.addEventListener('click', () => {
      viewMode = viewMode === 'orbit' ? 'matrix' : 'orbit';
      const isMatrix = viewMode === 'matrix';
      arena.classList.toggle('hidden', isMatrix);
      if (mobileStrip) mobileStrip.classList.toggle('hidden', isMatrix);
      if (matrixGrid) matrixGrid.classList.toggle('hidden', !isMatrix);
      if (togglePlayBtn) togglePlayBtn.classList.toggle('hidden', isMatrix);
      toggleViewBtn.textContent = isMatrix ? 'Switch to Orbit View' : 'Matrix View';
    });
  }

  const stepSkill = (delta) => {
    const pool =
      activeCategory === 'all' ? skills : skills.filter((s) => s.category === activeCategory);
    if (!pool.length) return;
    const idx = pool.findIndex((s) => s.slug === selectedSlug);
    const nextIdx = (idx + delta + pool.length) % pool.length;
    selectSkill(pool[nextIdx].slug);
  };

  if (prevBtn) prevBtn.addEventListener('click', () => stepSkill(-1));
  if (nextBtn) nextBtn.addEventListener('click', () => stepSkill(1));

  // Responsive Orbital Layout Math (guarantees 0 node edge clipping at any viewport width)
  let arenaSize = arena.clientWidth || 460;
  let activeRatios = { 1: 0.175, 2: 0.25, 3: 0.325 };
  const tiltY = 0.94;

  const computeRatios = () => {
    if (arenaSize < 440) {
      activeRatios = { 1: 0.19, 2: 0.30, 3: 0.405 };
      return;
    }
    const maxNodeWidth = nodeEntries.reduce(
      (max, entry) => Math.max(max, entry.btn.offsetWidth || 140),
      120
    );
    // Account for hover/active scale(1.12) + inner padding
    const safeOuterPx = Math.max(arenaSize * 0.28, arenaSize * 0.5 - (maxNodeWidth * 0.56) - 10);
    const r3 = Math.min(0.365, safeOuterPx / Math.max(1, arenaSize));
    const r1 = 0.18;
    const r2 = (r1 + r3) * 0.5;
    activeRatios = { 1: r1, 2: r2, 3: r3 };
  };

  const updateArenaSize = () => {
    arenaSize = arena.clientWidth || 460;
    computeRatios();
    const tracks = arena.querySelectorAll('.orbit-track');
    const diameterRatios = [activeRatios[1] * 2, activeRatios[2] * 2, activeRatios[3] * 2];
    tracks.forEach((tr, i) => {
      const px = Math.round(arenaSize * diameterRatios[i]);
      tr.style.width = `${px}px`;
      tr.style.height = `${Math.round(px * tiltY)}px`;
    });
  };
  updateArenaSize();
  if ('ResizeObserver' in window) {
    new ResizeObserver(updateArenaSize).observe(arena);
  }

  // Smooth RAF Orbit Loop
  let rafId = 0;
  let lastNow = performance.now();

  const tick = (now) => {
    rafId = requestAnimationFrame(tick);
    const dt = Math.min(0.05, (now - lastNow) / 1000);
    lastNow = now;

    if (!isPlaying || isHoveringNode) {
      speedFactor = 0;
    } else {
      const targetSpeed = isHoveringArena ? 0.14 : 1;
      speedFactor += (targetSpeed - speedFactor) * 0.1;
    }

    [1, 2, 3].forEach((r) => {
      ringAngles[r] += dt * ringSpeeds[r] * speedFactor;
    });

    nodeEntries.forEach(({ ringNum, basePhase, wrapper }) => {
      const angle = ringAngles[ringNum] + basePhase;
      const radius = arenaSize * (activeRatios[ringNum] || 0.27);
      const x = Math.cos(angle) * radius;
      const y = Math.sin(angle) * radius * tiltY;
      const depthScale = 0.92 + ((Math.sin(angle) + 1) * 0.5) * 0.14;
      wrapper.style.transform = `translate(calc(-50% + ${x.toFixed(1)}px), calc(-50% + ${y.toFixed(1)}px)) scale(${depthScale.toFixed(3)})`;
      wrapper.style.zIndex = String(Math.round(20 + Math.sin(angle) * 10));
    });
  };

  selectSkill(selectedSlug);
  syncCategoryUI();
  rafId = requestAnimationFrame(tick);

  // Expose helper so clicking skill tags elsewhere highlights this skill
  window.__selectPortfolioSkill = (slug) => {
    activeCategory = 'all';
    syncCategoryUI();
    selectSkill(slug);
    const section = document.getElementById('skills');
    if (section) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  return {
    selectSkill,
    destroy() {
      cancelAnimationFrame(rafId);
    },
  };
}
