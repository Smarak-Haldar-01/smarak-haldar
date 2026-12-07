/**
 * Interactive 3D Card Shuffle Deck for Smarak Haldar's Family Section.
 * Supports Next/Prev toss animation, Multi-card Fisher-Yates Riffle Shuffle,
 * Touch/Pointer Swipe gestures, Keyboard Left/Right, and Synced Member Spotlight.
 */
export function initFamilyShuffle(members = []) {
  const deckEl = document.getElementById('family-card-deck');
  const spotlightEl = document.getElementById('family-spotlight-panel');
  const prevBtn = document.getElementById('family-prev-btn');
  const nextBtn = document.getElementById('family-next-btn');
  const shuffleBtn = document.getElementById('family-shuffle-btn');
  const dotsEl = document.getElementById('family-deck-dots');
  const counterEl = document.getElementById('family-deck-counter');

  if (!deckEl || !spotlightEl || !members.length) return null;

  // Maintain ordered array representing visual stack (index 0 is front/top card)
  let order = members.map((_, i) => i);
  let isAnimating = false;

  // Create card DOM elements once and update their stack transform dynamically
  deckEl.innerHTML = '';
  const cardEls = members.map((member, memberIdx) => {
    const card = document.createElement('article');
    card.className = 'family-card glass-panel flex flex-col justify-between';
    card.setAttribute('role', 'group');
    card.setAttribute('aria-label', `${member.full_name} — ${member.relationship}`);
    card.style.borderColor = `${member.accent_color || '#22d3ee'}44`;

    // Top badge strip (above image so faces are never covered)
    const topStrip = document.createElement('div');
    topStrip.className = 'shrink-0 flex items-center justify-between gap-2 px-4 pt-3.5 pb-2 border-b border-white/10 bg-slate-950/75';
    const badge = document.createElement('span');
    badge.className =
      'inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/[0.04] px-2.5 py-0.5 text-[10px] font-mono font-semibold uppercase tracking-wider text-white';
    badge.textContent = member.milestone_badge || member.relationship;
    const hintDot = document.createElement('span');
    hintDot.className = 'h-2 w-2 rounded-full shrink-0';
    hintDot.style.backgroundColor = member.accent_color || '#22d3ee';
    topStrip.appendChild(badge);
    topStrip.appendChild(hintDot);
    card.appendChild(topStrip);

    // Media / Image Container (object-contain + blurred ambient echo so portraits & group shots fit accurately)
    const imgWrap = document.createElement('div');
    imgWrap.className = 'relative flex-1 min-h-0 w-full overflow-hidden bg-slate-950/90 flex items-center justify-center p-2.5';

    if (member.image_url) {
      const bgEcho = document.createElement('img');
      bgEcho.src = member.image_url;
      bgEcho.alt = '';
      bgEcho.setAttribute('aria-hidden', 'true');
      bgEcho.draggable = false;
      bgEcho.className = 'pointer-events-none absolute inset-0 h-full w-full scale-125 object-cover opacity-25 blur-2xl';
      imgWrap.appendChild(bgEcho);

      const img = document.createElement('img');
      img.src = member.image_url;
      img.alt = member.full_name;
      img.loading = 'lazy';
      img.draggable = false;
      img.className = 'relative z-10 max-h-full max-w-full h-auto w-auto object-contain rounded-xl transition-transform duration-700';
      imgWrap.appendChild(img);
    }

    // Bottom info inside card
    const body = document.createElement('div');
    body.className =
      'shrink-0 flex flex-col justify-between p-4 sm:p-5 border-t border-white/10 bg-gradient-to-b from-slate-950/95 to-obsidian-950';

    const titleWrap = document.createElement('div');
    const rel = document.createElement('p');
    rel.className = 'text-xs font-semibold uppercase tracking-[0.14em] mb-1';
    rel.style.color = member.accent_color || '#22d3ee';
    rel.textContent = member.relationship;

    const name = document.createElement('h3');
    name.className = 'font-display-tight text-xl font-bold text-white leading-tight';
    name.textContent = member.full_name;

    titleWrap.appendChild(rel);
    titleWrap.appendChild(name);

    const footerRow = document.createElement('div');
    footerRow.className = 'flex items-center justify-between text-xs text-slate-400';
    const roleSpan = document.createElement('span');
    roleSpan.className = 'truncate pr-2';
    roleSpan.textContent = member.role_or_profession || member.location;
    const hintSpan = document.createElement('span');
    hintSpan.className = 'font-mono text-[10px] text-slate-500 shrink-0';
    hintSpan.textContent = 'DRAG / TAP ↻';
    footerRow.appendChild(roleSpan);
    footerRow.appendChild(hintSpan);

    body.appendChild(titleWrap);
    body.appendChild(footerRow);

    card.appendChild(imgWrap);
    card.appendChild(body);
    deckEl.appendChild(card);

    // Pointer drag/swipe & tap-to-shuffle support on each card
    let startX = 0;
    let deltaX = 0;
    let dragging = false;

    card.addEventListener('pointerdown', (e) => {
      if (isAnimating || order[0] !== memberIdx) return;
      dragging = true;
      startX = e.clientX;
      deltaX = 0;
      card.classList.add('is-dragging');
      card.setPointerCapture(e.pointerId);
    });

    card.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      deltaX = e.clientX - startX;
      const rot = deltaX * 0.05;
      card.style.transform = `translate3d(${deltaX}px, ${-Math.abs(deltaX) * 0.08}px, 30px) rotateZ(${rot}deg)`;
    });

    const releaseDrag = (e) => {
      if (!dragging) return;
      dragging = false;
      card.classList.remove('is-dragging');
      if (Math.abs(deltaX) > 68) {
        cycleNext(deltaX > 0 ? 'right' : 'left');
      } else if (Math.abs(deltaX) < 6 && e.type === 'pointerup') {
        cycleNext('right');
      } else {
        layoutStack();
      }
    };

    card.addEventListener('pointerup', releaseDrag);
    card.addEventListener('pointercancel', releaseDrag);

    return card;
  });

  function renderSpotlight(member) {
    const color = member.accent_color || '#22d3ee';
    spotlightEl.innerHTML = '';

    const tag = document.createElement('div');
    tag.className =
      'inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-1 text-xs font-semibold uppercase tracking-[0.14em] mb-4';
    tag.style.color = color;
    tag.textContent = member.relationship;
    spotlightEl.appendChild(tag);

    const h3 = document.createElement('h3');
    h3.className = 'font-display-tight text-2xl sm:text-3xl font-bold text-white mb-2';
    h3.textContent = member.full_name;
    spotlightEl.appendChild(h3);

    const sub = document.createElement('div');
    sub.className = 'flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-slate-400 mb-5';
    if (member.role_or_profession) {
      const r = document.createElement('span');
      r.textContent = member.role_or_profession;
      sub.appendChild(r);
    }
    if (member.location) {
      const loc = document.createElement('span');
      loc.className = 'text-slate-500';
      loc.textContent = `· ${member.location}`;
      sub.appendChild(loc);
    }
    spotlightEl.appendChild(sub);

    const bio = document.createElement('p');
    bio.className = 'text-sm sm:text-base leading-relaxed text-slate-200 mb-5';
    bio.textContent = member.bio;
    spotlightEl.appendChild(bio);

    if (member.quote) {
      const quoteBox = document.createElement('blockquote');
      quoteBox.className =
        'rounded-2xl border border-white/10 bg-white/[0.03] p-4 mb-4 italic text-sm text-slate-200';
      quoteBox.style.borderLeftWidth = '3px';
      quoteBox.style.borderLeftColor = color;
      quoteBox.textContent = member.quote;
      spotlightEl.appendChild(quoteBox);
    }

    if (member.favorite_memory) {
      const memWrap = document.createElement('div');
      memWrap.className = 'rounded-2xl border border-white/10 bg-slate-950/60 p-4';
      const memTitle = document.createElement('div');
      memTitle.className = 'text-[11px] font-semibold uppercase tracking-[0.16em] text-slate-400 mb-1';
      memTitle.textContent = 'Cherished Memory';
      const memBody = document.createElement('p');
      memBody.className = 'text-xs sm:text-sm text-slate-300 leading-relaxed';
      memBody.textContent = member.favorite_memory;
      memWrap.appendChild(memTitle);
      memWrap.appendChild(memBody);
      spotlightEl.appendChild(memWrap);
    }
  }

  function renderDots() {
    if (!dotsEl) return;
    dotsEl.innerHTML = '';
    const activeIdx = order[0];
    members.forEach((m, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.setAttribute('aria-label', `Bring ${m.full_name} to front`);
      const isActive = idx === activeIdx;
      btn.className =
        'h-2.5 rounded-full transition-all ' +
        (isActive ? 'w-8 bg-cyan-400' : 'w-2.5 bg-white/20 hover:bg-white/40');
      btn.addEventListener('click', () => bringToFront(idx));
      dotsEl.appendChild(btn);
    });
    if (counterEl) {
      counterEl.textContent = `${String(activeIdx + 1).padStart(2, '0')} / ${String(members.length).padStart(2, '0')}`;
    }
  }

  function layoutStack() {
    const total = order.length;
    order.forEach((memberIdx, stackPos) => {
      const card = cardEls[memberIdx];
      const zIndex = total - stackPos;
      card.style.zIndex = String(zIndex);

      if (stackPos === 0) {
        card.style.transform = 'translate3d(0px, 0px, 0px) rotateZ(0deg) scale(1)';
        card.style.opacity = '1';
        card.style.filter = 'brightness(1)';
      } else {
        const clamped = Math.min(stackPos, 4);
        const offsetX = clamped * 16 * (stackPos % 2 === 0 ? -1 : 1);
        const offsetY = clamped * 10;
        const offsetZ = -clamped * 36;
        const rot = clamped * 3.2 * (stackPos % 2 === 0 ? -1 : 1);
        const scale = 1 - clamped * 0.045;
        card.style.transform = `translate3d(${offsetX}px, ${offsetY}px, ${offsetZ}px) rotateZ(${rot}deg) scale(${scale})`;
        card.style.opacity = String(Math.max(0.35, 1 - clamped * 0.18));
        card.style.filter = `brightness(${Math.max(0.55, 1 - clamped * 0.14)})`;
      }
    });

    renderSpotlight(members[order[0]]);
    renderDots();
  }

  function cycleNext(direction = 'right') {
    if (isAnimating || order.length < 2) return;
    isAnimating = true;
    const topCard = cardEls[order[0]];
    const tossClass = direction === 'left' ? 'is-tossing-left' : 'is-tossing-right';
    topCard.classList.add(tossClass);

    window.setTimeout(() => {
      const first = order.shift();
      order.push(first);
      topCard.classList.remove(tossClass);
      layoutStack();
      window.setTimeout(() => {
        isAnimating = false;
      }, 240);
    }, 280);
  }

  function cyclePrev() {
    if (isAnimating || order.length < 2) return;
    isAnimating = true;
    const last = order.pop();
    order.unshift(last);
    layoutStack();
    window.setTimeout(() => {
      isAnimating = false;
    }, 360);
  }

  function bringToFront(targetMemberIdx) {
    if (isAnimating || order[0] === targetMemberIdx) return;
    const pos = order.indexOf(targetMemberIdx);
    if (pos === -1) return;
    order = [...order.slice(pos), ...order.slice(0, pos)];
    layoutStack();
  }

  function riffleShuffle() {
    if (isAnimating || order.length < 2) return;
    isAnimating = true;
    const steps = Math.min(3, order.length);
    let step = 0;

    const runStep = () => {
      step += 1;
      const topCard = cardEls[order[0]];
      topCard.classList.add(step % 2 === 0 ? 'is-tossing-left' : 'is-tossing-right');
      window.setTimeout(() => {
        topCard.classList.remove('is-tossing-left', 'is-tossing-right');
        // Fisher-Yates randomized rotation during riffle
        if (step < steps) {
          const first = order.shift();
          order.push(first);
        } else {
          const prevFront = order[0];
          for (let i = order.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [order[i], order[j]] = [order[j], order[i]];
          }
          if (order[0] === prevFront && order.length > 1) {
            [order[0], order[1]] = [order[1], order[0]];
          }
        }
        layoutStack();
        if (step < steps) {
          window.setTimeout(runStep, 120);
        } else {
          isAnimating = false;
        }
      }, 210);
    };

    runStep();
  }

  if (nextBtn) nextBtn.addEventListener('click', () => cycleNext('right'));
  if (prevBtn) prevBtn.addEventListener('click', cyclePrev);
  if (shuffleBtn) shuffleBtn.addEventListener('click', riffleShuffle);

  deckEl.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') cycleNext('right');
    if (e.key === 'ArrowLeft') cyclePrev();
  });

  layoutStack();

  return { cycleNext, cyclePrev, riffleShuffle };
}
