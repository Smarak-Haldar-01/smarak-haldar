import * as THREE from 'three';

function initCanvas2DFallback(canvasEl, config, reducedMotion) {
  const ctx = canvasEl.getContext('2d');
  if (!ctx) return null;

  canvasEl.setAttribute('data-engine', 'canvas2d-3d-fallback');
  const primaryHex = config.primaryColor || '#22d3ee';
  const secondaryHex = config.secondaryColor || '#818cf8';
  const starCount = window.innerWidth < 768 ? 90 : 180;
  const stars = Array.from({ length: starCount }, () => ({
    x: (Math.random() - 0.5) * 2.4,
    y: (Math.random() - 0.5) * 2.4,
    z: Math.random() * 1.8 + 0.3,
    r: Math.random() * 1.6 + 0.6,
  }));

  const phi = (1 + Math.sqrt(5)) / 2;
  const rawVerts = [
    [-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0],
    [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi],
    [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1],
  ];
  const edges = [
    [0, 11], [0, 5], [0, 1], [0, 7], [0, 10],
    [1, 5], [5, 11], [11, 10], [10, 7], [7, 1],
    [3, 9], [3, 4], [3, 2], [3, 6], [3, 8],
    [4, 9], [9, 8], [8, 6], [6, 2], [2, 4],
    [1, 9], [5, 4], [11, 2], [10, 6], [7, 8],
    [0, 1], [3, 2],
  ];

  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvasEl.width = Math.floor(window.innerWidth * dpr);
    canvasEl.height = Math.floor(window.innerHeight * dpr);
    canvasEl.style.width = `${window.innerWidth}px`;
    canvasEl.style.height = `${window.innerHeight}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  resize();
  window.addEventListener('resize', resize);

  let rafId = 0;
  let elapsed = 0;
  let last = performance.now();

  const render = (now) => {
    rafId = requestAnimationFrame(render);
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (!reducedMotion) elapsed += dt;

    const w = window.innerWidth;
    const h = window.innerHeight;
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - h);
    const progress = Math.min(1, Math.max(0, window.scrollY / maxScroll));

    ctx.clearRect(0, 0, w, h);

    // Stars
    stars.forEach((st, idx) => {
      const zShift = ((st.z - progress * 0.8 + 2) % 2) + 0.25;
      const sx = w * 0.5 + (st.x / zShift) * w * 0.42;
      const sy = h * 0.5 + ((st.y - progress * 0.45) / zShift) * h * 0.42;
      ctx.fillStyle = idx % 2 === 0 ? primaryHex : secondaryHex;
      ctx.globalAlpha = Math.max(0.15, Math.min(0.75, 0.9 - zShift * 0.3));
      ctx.beginPath();
      ctx.arc(sx, sy, st.r, 0, Math.PI * 2);
      ctx.fill();
    });

    // Projected 3D icosahedron core
    const ax = elapsed * 0.25 + progress * 2.6;
    const ay = elapsed * 0.35 + progress * 3.8;
    const cx = w < 768 ? w * 0.5 : w * 0.68;
    const cy = h * 0.45 - progress * 60;
    const scale = Math.min(w, h) * 0.14 * (1 + Math.sin(elapsed * 0.8) * 0.04);

    const projected = rawVerts.map(([vx, vy, vz]) => {
      const x1 = vx * Math.cos(ay) - vz * Math.sin(ay);
      const z1 = vx * Math.sin(ay) + vz * Math.cos(ay);
      const y2 = vy * Math.cos(ax) - z1 * Math.sin(ax);
      const z2 = vy * Math.sin(ax) + z1 * Math.cos(ax) + 4.8;
      const f = 3.2 / Math.max(1.5, z2);
      return [cx + x1 * scale * f, cy + y2 * scale * f];
    });

    ctx.strokeStyle = primaryHex;
    ctx.globalAlpha = 0.32;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    edges.forEach(([a, b]) => {
      ctx.moveTo(projected[a][0], projected[a][1]);
      ctx.lineTo(projected[b][0], projected[b][1]);
    });
    ctx.stroke();
    ctx.globalAlpha = 1;
  };

  rafId = requestAnimationFrame(render);
  return {
    destroy() {
      cancelAnimationFrame(rafId);
      window.removeEventListener('resize', resize);
    },
  };
}

/**
 * Scroll-driven Three.js WebGL 3D neural core, orbital rings, and parallax particle starfield.
 */
export function initScene3D(canvasEl, config = {}) {
  if (!canvasEl) return null;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (config.enabled === false) {
    canvasEl.style.display = 'none';
    return null;
  }

  let renderer = null;
  const attempts = [
    { canvas: canvasEl, alpha: true, antialias: true, powerPreference: 'high-performance' },
    { canvas: canvasEl, alpha: true, antialias: false },
  ];
  for (const opts of attempts) {
    try {
      renderer = new THREE.WebGLRenderer(opts);
      break;
    } catch (err) {
      renderer = null;
    }
  }
  if (!renderer) {
    return initCanvas2DFallback(canvasEl, config, reducedMotion);
  }

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(
    52,
    window.innerWidth / Math.max(1, window.innerHeight),
    0.1,
    120
  );
  camera.position.set(0, 0, 15);

  const primaryColor = new THREE.Color(config.primaryColor || '#22d3ee');
  const secondaryColor = new THREE.Color(config.secondaryColor || '#818cf8');
  const isCompact = window.innerWidth < 768;
  const rawParticles = Number(config.particleCount || 900);
  const particleCount = isCompact ? Math.min(360, rawParticles) : Math.min(1800, rawParticles);

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  // Master 3D assembly positioned slightly right on desktop, centered on mobile
  const heroCluster = new THREE.Group();
  heroCluster.position.set(isCompact ? 0 : 2.8, isCompact ? 1.2 : 0.2, 0);
  scene.add(heroCluster);

  // 1. Inner crystalline icosahedron wireframe
  const coreGeo = new THREE.IcosahedronGeometry(2.15, 1);
  const coreWireGeo = new THREE.WireframeGeometry(coreGeo);
  const coreMat = new THREE.LineBasicMaterial({
    color: primaryColor,
    transparent: true,
    opacity: 0.42,
  });
  const coreMesh = new THREE.LineSegments(coreWireGeo, coreMat);
  heroCluster.add(coreMesh);

  // 2. Sculpted outer torus-knot point-shell
  const knotGeo = new THREE.TorusKnotGeometry(1.55, 0.42, 110, 18);
  const knotMat = new THREE.PointsMaterial({
    color: secondaryColor,
    size: 0.048,
    transparent: true,
    opacity: 0.72,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const knotPoints = new THREE.Points(knotGeo, knotMat);
  heroCluster.add(knotPoints);

  // 3. Three tilted gyroscopic rings
  const ringSpecs = [
    { radius: 3.15, tube: 0.014, color: primaryColor, opacity: 0.36, rx: 1.05, ry: 0.35 },
    { radius: 3.85, tube: 0.011, color: secondaryColor, opacity: 0.28, rx: -0.75, ry: 0.9 },
    { radius: 4.55, tube: 0.009, color: 0xc084fc, opacity: 0.22, rx: 0.45, ry: -1.1 },
  ];
  const rings = ringSpecs.map((spec) => {
    const geo = new THREE.TorusGeometry(spec.radius, spec.tube, 12, 96);
    const mat = new THREE.MeshBasicMaterial({
      color: spec.color,
      transparent: true,
      opacity: spec.opacity,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.rotation.set(spec.rx, spec.ry, 0);
    heroCluster.add(mesh);
    return mesh;
  });

  // 4. Deep spatial particle field for scroll flythrough
  const starGeo = new THREE.BufferGeometry();
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);

  for (let i = 0; i < particleCount; i++) {
    const idx = i * 3;
    positions[idx] = (Math.random() - 0.5) * 42;
    positions[idx + 1] = (Math.random() - 0.5) * 46;
    positions[idx + 2] = (Math.random() - 0.5) * 34 - 4;

    const mix = Math.random();
    const c = primaryColor.clone().lerp(secondaryColor, mix);
    colors[idx] = c.r;
    colors[idx + 1] = c.g;
    colors[idx + 2] = c.b;
  }

  starGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  starGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const starMat = new THREE.PointsMaterial({
    size: isCompact ? 0.07 : 0.06,
    vertexColors: true,
    transparent: true,
    opacity: 0.72,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const starField = new THREE.Points(starGeo, starMat);
  scene.add(starField);

  // Interactive scroll & pointer state
  let scrollProgress = 0;
  let scrollVelocity = 0;
  let lastScrollY = window.scrollY;
  const pointer = { x: 0, y: 0, targetX: 0, targetY: 0 };

  const updateScroll = () => {
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const currentY = window.scrollY;
    scrollProgress = Math.min(1, Math.max(0, currentY / maxScroll));
    scrollVelocity = Math.min(2.5, Math.abs(currentY - lastScrollY) * 0.025);
    lastScrollY = currentY;
  };

  window.addEventListener('scroll', updateScroll, { passive: true });
  window.addEventListener(
    'pointermove',
    (e) => {
      if (e.pointerType !== 'mouse') return;
      pointer.targetX = (e.clientX / window.innerWidth - 0.5) * 2;
      pointer.targetY = (e.clientY / window.innerHeight - 0.5) * 2;
    },
    { passive: true }
  );

  const handleResize = () => {
    const compact = window.innerWidth < 768;
    camera.aspect = window.innerWidth / Math.max(1, window.innerHeight);
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
    heroCluster.position.x = compact ? 0 : 2.8;
  };
  window.addEventListener('resize', handleResize);

  let rafId = 0;
  let elapsed = 0;
  let lastTime = performance.now();

  const animate = (now) => {
    rafId = requestAnimationFrame(animate);
    if (document.hidden) {
      lastTime = now;
      return;
    }

    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;
    if (!reducedMotion) {
      elapsed += dt * (1 + scrollVelocity * 0.8);
    }
    scrollVelocity *= 0.92;

    pointer.x += (pointer.targetX - pointer.x) * 0.05;
    pointer.y += (pointer.targetY - pointer.y) * 0.05;

    // 3D scroll choreography across sections
    const angleScroll = scrollProgress * Math.PI * 2.2;
    const targetCamX = Math.sin(angleScroll) * 2.2 + pointer.x * 0.9;
    const targetCamY = -scrollProgress * 6.5 - pointer.y * 0.7;
    const targetCamZ = 15 - Math.sin(scrollProgress * Math.PI) * 4.4;

    camera.position.x += (targetCamX - camera.position.x) * 0.06;
    camera.position.y += (targetCamY - camera.position.y) * 0.06;
    camera.position.z += (targetCamZ - camera.position.z) * 0.06;
    camera.lookAt(pointer.x * 0.4, -scrollProgress * 5.2, 0);

    // Morph & glide the neural cluster across scroll depth
    const compact = window.innerWidth < 768;
    const baseClusterX = compact ? 0 : Math.cos(scrollProgress * Math.PI * 1.4) * 3.1;
    heroCluster.position.x += (baseClusterX - heroCluster.position.x) * 0.05;
    heroCluster.position.y = -scrollProgress * 6.2 + (compact ? 1.1 : 0.15);

    const breatheScale = 1 + Math.sin(elapsed * 0.9) * 0.045 + scrollProgress * 0.18;
    heroCluster.scale.setScalar(breatheScale);

    coreMesh.rotation.y = elapsed * 0.24 + scrollProgress * 3.2;
    coreMesh.rotation.x = elapsed * 0.16 + scrollProgress * 1.4;

    knotPoints.rotation.y = -elapsed * 0.18 + scrollProgress * 2.4;
    knotPoints.rotation.z = elapsed * 0.12;

    rings.forEach((ring, idx) => {
      const dir = idx % 2 === 0 ? 1 : -1;
      ring.rotation.z += dt * (0.14 + idx * 0.06) * dir * (reducedMotion ? 0 : 1 + scrollVelocity);
      ring.rotation.x += dt * 0.05 * dir * (reducedMotion ? 0 : 1);
    });

    starField.rotation.y = elapsed * 0.022 + pointer.x * 0.08;
    starField.rotation.x = scrollProgress * 0.4 + pointer.y * 0.05;

    renderer.render(scene, camera);
  };

  updateScroll();
  rafId = requestAnimationFrame(animate);

  const cleanup = () => {
    cancelAnimationFrame(rafId);
    window.removeEventListener('scroll', updateScroll);
    window.removeEventListener('resize', handleResize);
    window.removeEventListener('pagehide', cleanup);
    renderer.dispose();
  };
  window.addEventListener('pagehide', cleanup);

  return {
    destroy: cleanup,
  };
}
