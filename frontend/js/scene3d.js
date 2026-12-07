import * as THREE from 'three';

/**
 * Multiverse 3D Scroll Engine (Three.js + Custom GLSL Shaders).
 * Features:
 * - Catmull-Rom 3D spline camera flythrough controlled directly by scroll progress
 * - Custom GLSL Fresnel + chromatic-iridescent dimensional portal rings
 * - GPU particle galaxy with live scroll-velocity "hyper-warp" streak elongation
 * - Distinct 3D reality anchors along the Z-axis (Singularity, Wormhole Rings, Tesseract, Nebula)
 */

const PORTAL_VERTEX_SHADER = /* glsl */ `
  varying vec3 vNormal;
  varying vec3 vViewPos;
  varying vec2 vUv;
  uniform float uTime;
  uniform float uWarp;

  void main() {
    vUv = uv;
    vec3 pos = position;
    float ripple = sin(pos.x * 3.0 + uTime * 1.8) * cos(pos.y * 3.0 - uTime * 1.4);
    pos += normal * ripple * (0.045 + uWarp * 0.12);
    vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
    vNormal = normalize(normalMatrix * normal);
    vViewPos = -mvPosition.xyz;
    gl_Position = projectionMatrix * mvPosition;
  }
`;

const PORTAL_FRAGMENT_SHADER = /* glsl */ `
  varying vec3 vNormal;
  varying vec3 vViewPos;
  varying vec2 vUv;
  uniform float uTime;
  uniform float uScroll;
  uniform vec3 uColorA;
  uniform vec3 uColorB;
  uniform vec3 uColorC;

  void main() {
    vec3 normal = normalize(vNormal);
    vec3 viewDir = normalize(vViewPos);
    float fresnel = pow(1.0 - abs(dot(normal, viewDir)), 2.2);

    float wave = sin(vUv.x * 12.566 + uTime * 1.5 + uScroll * 8.0) * 0.5 + 0.5;
    float shift = cos(vUv.y * 6.283 - uTime * 1.1 + uScroll * 5.0) * 0.5 + 0.5;

    vec3 col = mix(uColorA, uColorB, wave);
    col = mix(col, uColorC, shift * 0.65);

    float alpha = clamp(fresnel * 0.68 + 0.05 * wave, 0.05, 0.62);
    gl_FragColor = vec4(col * (0.52 + fresnel * 0.95), alpha);
  }
`;

const STAR_VERTEX_SHADER = /* glsl */ `
  attribute float aSize;
  attribute float aPhase;
  attribute vec3 aColor;
  varying vec3 vColor;
  varying float vAlpha;
  uniform float uTime;
  uniform float uWarp;
  uniform float uPixelRatio;

  void main() {
    vColor = aColor;
    vec3 pos = position;

    // Subtle organic multiverse drift
    pos.x += sin(uTime * 0.35 + aPhase) * 0.35;
    pos.y += cos(uTime * 0.28 + aPhase * 1.3) * 0.35;

    vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
    float dist = max(1.0, -mvPosition.z);
    vAlpha = clamp(1.15 - dist / 95.0, 0.12, 0.95);
    gl_PointSize = aSize * uPixelRatio * (140.0 / dist) * (1.0 + uWarp * 0.75);
    gl_Position = projectionMatrix * mvPosition;
  }
`;

const STAR_FRAGMENT_SHADER = /* glsl */ `
  varying vec3 vColor;
  varying float vAlpha;

  void main() {
    vec2 uv = gl_PointCoord - vec2(0.5);
    float d = length(uv);
    if (d > 0.5) discard;
    float glow = pow(1.0 - d * 2.0, 2.0);
    gl_FragColor = vec4(vColor * (1.1 + glow * 0.6), glow * vAlpha);
  }
`;

function initCanvas2DFallback(canvasEl, config, reducedMotion) {
  const ctx = canvasEl.getContext('2d');
  if (!ctx) return null;

  canvasEl.setAttribute('data-engine', 'canvas2d-multiverse');
  const palette = [config.primaryColor || '#22d3ee', config.secondaryColor || '#a855f7', '#f59e0b'];
  const stars = Array.from({ length: 180 }, (_, idx) => ({
    x: (Math.random() - 0.5) * 2.6,
    y: (Math.random() - 0.5) * 2.6,
    z: Math.random() * 2.0 + 0.2,
    c: palette[idx % palette.length],
  }));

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

    // Concentric wormhole rings driven by scroll
    for (let i = 0; i < 6; i++) {
      const zLoop = ((i / 6 + progress * 2.2) % 1);
      const radius = Math.max(24, zLoop * Math.max(w, h) * 0.72);
      ctx.strokeStyle = palette[i % palette.length];
      ctx.globalAlpha = (1 - zLoop) * 0.35;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(
        w * 0.5 + Math.sin(elapsed * 0.6 + i) * 28,
        h * 0.5 + Math.cos(elapsed * 0.5 + i) * 20,
        radius,
        radius * 0.85,
        elapsed * 0.2 + i,
        0,
        Math.PI * 2
      );
      ctx.stroke();
    }

    stars.forEach((st) => {
      const zShift = ((st.z - progress * 1.8 + 4) % 2.0) + 0.15;
      const sx = w * 0.5 + (st.x / zShift) * w * 0.45;
      const sy = h * 0.5 + (st.y / zShift) * h * 0.45;
      ctx.fillStyle = st.c;
      ctx.globalAlpha = Math.max(0.12, Math.min(0.85, 1.0 - zShift * 0.35));
      ctx.beginPath();
      ctx.arc(sx, sy, Math.max(0.8, 2.4 - zShift), 0, Math.PI * 2);
      ctx.fill();
    });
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

  const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(window.innerWidth, window.innerHeight);

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x03050a, 0.016);

  const camera = new THREE.PerspectiveCamera(
    58,
    window.innerWidth / Math.max(1, window.innerHeight),
    0.1,
    180
  );

  // Multiverse Palette
  const colCyan = new THREE.Color(config.primaryColor || '#22d3ee');
  const colViolet = new THREE.Color(config.secondaryColor || '#a855f7');
  const colAmber = new THREE.Color('#f59e0b');
  const colCrimson = new THREE.Color('#f43f5e');
  const colIndigo = new THREE.Color('#6366f1');

  // 1. 3D Catmull-Rom Spline Flight Path (camera journeys through 72 units of deep Z-space!)
  const flightSpline = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, 0.6, 12),     // Intro: Origin Singularity
    new THREE.Vector3(3.2, 1.4, -2),   // Careers: Wormhole Entry
    new THREE.Vector3(-3.6, -1.2, -18),// Education: Sacred Polyhedra
    new THREE.Vector3(2.4, 2.0, -34),  // Skills: Quantum Astrolabe
    new THREE.Vector3(-2.6, -1.6, -50),// Projects: Hypercube Monoliths
    new THREE.Vector3(2.8, 0.8, -66),  // Courses & Family: Nebula Veil
    new THREE.Vector3(0, 0, -82),      // Contact: Event Horizon Portal
  ]);

  // 2. Custom GLSL Shader Core Singularity (at Intro & echoed at Event Horizon)
  const portalUniforms = {
    uTime: { value: 0 },
    uScroll: { value: 0 },
    uWarp: { value: 0 },
    uColorA: { value: colCyan },
    uColorB: { value: colViolet },
    uColorC: { value: colAmber },
  };

  const singularityGroup = new THREE.Group();
  singularityGroup.position.set(window.innerWidth < 768 ? 0 : 5.2, 0.3, -1.5);
  scene.add(singularityGroup);

  const shaderMat = new THREE.ShaderMaterial({
    vertexShader: PORTAL_VERTEX_SHADER,
    fragmentShader: PORTAL_FRAGMENT_SHADER,
    uniforms: portalUniforms,
    transparent: true,
    wireframe: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });

  const innerCore = new THREE.Mesh(new THREE.TorusKnotGeometry(1.55, 0.36, 128, 24), shaderMat);
  singularityGroup.add(innerCore);

  const cageGeo = new THREE.WireframeGeometry(new THREE.IcosahedronGeometry(2.85, 1));
  const cageMesh = new THREE.LineSegments(
    cageGeo,
    new THREE.LineBasicMaterial({ color: colCyan, transparent: true, opacity: 0.45 })
  );
  singularityGroup.add(cageMesh);

  // 3. Dimensional Portal Gates scattered along the flight spline (Wormhole Effect!)
  const portalGates = [];
  const gateCount = 16;
  const gateColors = [colCyan, colIndigo, colViolet, colAmber, colCrimson];

  for (let i = 1; i <= gateCount; i++) {
    const t = i / (gateCount + 1);
    const point = flightSpline.getPointAt(t);
    const tangent = flightSpline.getTangentAt(t);

    const gateGroup = new THREE.Group();
    gateGroup.position.copy(point);
    gateGroup.lookAt(point.clone().add(tangent));

    // Alternating portal geometry: polygonal rifts + shader torus halos
    const sides = i % 3 === 0 ? 6 : i % 2 === 0 ? 8 : 64;
    const radius = 5.4 + (i % 4) * 1.1;
    const ringGeo = new THREE.TorusGeometry(radius, 0.045, 8, sides);
    const ringMat = new THREE.MeshBasicMaterial({
      color: gateColors[i % gateColors.length],
      transparent: true,
      opacity: 0.42,
      blending: THREE.AdditiveBlending,
    });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    gateGroup.add(ringMesh);

    // Outer subtle wireframe shard
    const shardGeo = new THREE.TorusGeometry(radius + 1.35, 0.018, 6, i % 2 === 0 ? 4 : 6);
    const shardMat = new THREE.MeshBasicMaterial({
      color: gateColors[(i + 2) % gateColors.length],
      transparent: true,
      opacity: 0.25,
      blending: THREE.AdditiveBlending,
    });
    const shardMesh = new THREE.Mesh(shardGeo, shardMat);
    shardMesh.rotation.z = i * 0.4;
    gateGroup.add(shardMesh);

    scene.add(gateGroup);
    portalGates.push({ group: gateGroup, ring: ringMesh, shard: shardMesh, idx: i });
  }

  // 4. Floating Multiverse Tesseract Monoliths along middle & late chapters
  const tesseracts = [];
  for (let k = 0; k < 8; k++) {
    const t = 0.22 + k * 0.1;
    const basePos = flightSpline.getPointAt(Math.min(0.95, t));
    const side = k % 2 === 0 ? 1 : -1;
    const monoGroup = new THREE.Group();
    monoGroup.position.set(
      basePos.x + side * (5.2 + (k % 3)),
      basePos.y + ((k % 3) - 1) * 2.4,
      basePos.z - 2
    );

    const outer = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.OctahedronGeometry(1.45, 0)),
      new THREE.LineBasicMaterial({
        color: gateColors[k % gateColors.length],
        transparent: true,
        opacity: 0.55,
      })
    );
    const inner = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(1.05, 1.05, 1.05)),
      new THREE.LineBasicMaterial({
        color: gateColors[(k + 1) % gateColors.length],
        transparent: true,
        opacity: 0.5,
      })
    );
    monoGroup.add(outer);
    monoGroup.add(inner);
    scene.add(monoGroup);
    tesseracts.push({ group: monoGroup, outer, inner, speed: 0.35 + k * 0.05 });
  }

  // 5. Event Horizon Beacon at the end of the journey (Contact Section)
  const beaconGroup = new THREE.Group();
  beaconGroup.position.set(0, 0, -90);
  const beaconCore = new THREE.Mesh(new THREE.TorusGeometry(4.2, 0.55, 32, 96), shaderMat);
  beaconGroup.add(beaconCore);
  scene.add(beaconGroup);

  // 6. GPU Shader Particle Galaxy along the entire 110-unit tunnel
  const isCompact = window.innerWidth < 768;
  const baseCount = Number(config.particleCount || 1400);
  const particleCount = isCompact ? Math.min(750, baseCount) : Math.min(2600, Math.max(1400, baseCount));

  const starGeo = new THREE.BufferGeometry();
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);
  const sizes = new Float32Array(particleCount);
  const phases = new Float32Array(particleCount);

  for (let i = 0; i < particleCount; i++) {
    const t = Math.random();
    const splinePt = flightSpline.getPointAt(t);
    const angle = Math.random() * Math.PI * 2;
    const radius = 2.6 + Math.pow(Math.random(), 0.7) * 20;

    positions[i * 3] = splinePt.x + Math.cos(angle) * radius;
    positions[i * 3 + 1] = splinePt.y + Math.sin(angle) * radius;
    positions[i * 3 + 2] = splinePt.z + (Math.random() - 0.5) * 18;

    const c = gateColors[i % gateColors.length].clone().lerp(colCyan, Math.random() * 0.35);
    colors[i * 3] = c.r;
    colors[i * 3 + 1] = c.g;
    colors[i * 3 + 2] = c.b;

    sizes[i] = Math.random() * 2.2 + 0.65;
    phases[i] = Math.random() * Math.PI * 2;
  }

  starGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  starGeo.setAttribute('aColor', new THREE.BufferAttribute(colors, 3));
  starGeo.setAttribute('aSize', new THREE.BufferAttribute(sizes, 1));
  starGeo.setAttribute('aPhase', new THREE.BufferAttribute(phases, 1));

  const starUniforms = {
    uTime: { value: 0 },
    uWarp: { value: 0 },
    uPixelRatio: { value: pixelRatio },
  };

  const starMat = new THREE.ShaderMaterial({
    vertexShader: STAR_VERTEX_SHADER,
    fragmentShader: STAR_FRAGMENT_SHADER,
    uniforms: starUniforms,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const starPoints = new THREE.Points(starGeo, starMat);
  scene.add(starPoints);

  // Scroll & Pointer State
  let targetScroll = 0;
  let currentScroll = 0;
  let warpEnergy = 0;
  let lastScrollY = window.scrollY;
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };

  const onScroll = () => {
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const y = window.scrollY;
    targetScroll = Math.min(1, Math.max(0, y / maxScroll));
    const delta = Math.abs(y - lastScrollY);
    warpEnergy = Math.min(1.8, warpEnergy + delta * 0.008);
    lastScrollY = y;
  };

  const onPointerMove = (e) => {
    if (e.pointerType !== 'mouse') return;
    pointer.tx = (e.clientX / window.innerWidth - 0.5) * 2;
    pointer.ty = (e.clientY / window.innerHeight - 0.5) * 2;
  };

  const onResize = () => {
    const compact = window.innerWidth < 768;
    const pr = Math.min(window.devicePixelRatio || 1, 2);
    renderer.setPixelRatio(pr);
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / Math.max(1, window.innerHeight);
    camera.updateProjectionMatrix();
    starUniforms.uPixelRatio.value = pr;
    singularityGroup.position.x = compact ? 0 : 5.2;
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('pointermove', onPointerMove, { passive: true });
  window.addEventListener('resize', onResize);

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
      elapsed += dt * (1 + warpEnergy * 1.4);
    }
    warpEnergy *= 0.91;

    currentScroll += (targetScroll - currentScroll) * 0.075;
    pointer.x += (pointer.tx - pointer.x) * 0.05;
    pointer.y += (pointer.ty - pointer.y) * 0.05;

    // Update GLSL Uniforms
    portalUniforms.uTime.value = elapsed;
    portalUniforms.uScroll.value = currentScroll;
    portalUniforms.uWarp.value = warpEnergy;
    starUniforms.uTime.value = elapsed;
    starUniforms.uWarp.value = warpEnergy;

    // Dynamic FOV stretch during fast scroll ("hyper-warp" effect!)
    const targetFov = 58 + warpEnergy * 11;
    if (Math.abs(camera.fov - targetFov) > 0.05) {
      camera.fov += (targetFov - camera.fov) * 0.12;
      camera.updateProjectionMatrix();
    }

    // Spline Camera Position & LookAt + Parallax Pointer Tilt
    const safeT = Math.min(0.995, Math.max(0.001, currentScroll * 0.96));
    const lookT = Math.min(0.999, safeT + 0.035);
    const camPos = flightSpline.getPointAt(safeT);
    const lookPos = flightSpline.getPointAt(lookT);

    camera.position.set(
      camPos.x + pointer.x * 1.35,
      camPos.y - pointer.y * 0.95,
      camPos.z
    );
    camera.lookAt(
      lookPos.x + pointer.x * 0.65,
      lookPos.y - pointer.y * 0.45,
      lookPos.z
    );
    camera.rotation.z += Math.sin(currentScroll * Math.PI * 2) * 0.08 + pointer.x * 0.04;

    // Animate Singularity Core
    innerCore.rotation.x = elapsed * 0.3 + currentScroll * 4.0;
    innerCore.rotation.y = elapsed * 0.42 + currentScroll * 6.0;
    cageMesh.rotation.y = -elapsed * 0.22;
    cageMesh.rotation.z = elapsed * 0.16;

    // Animate Wormhole Gates
    portalGates.forEach((g) => {
      const dir = g.idx % 2 === 0 ? 1 : -1;
      g.ring.rotation.z = elapsed * 0.25 * dir + currentScroll * 4.5 * dir;
      g.shard.rotation.z = -elapsed * 0.18 * dir;
      const dist = Math.abs(camera.position.z - g.group.position.z);
      const prox = Math.max(0.18, 1 - dist / 46);
      g.ring.material.opacity = prox * (0.55 + warpEnergy * 0.28);
      g.ring.scale.setScalar(1 + warpEnergy * 0.06);
    });

    // Animate Tesseract Monoliths
    tesseracts.forEach((m) => {
      m.outer.rotation.x = elapsed * m.speed;
      m.outer.rotation.y = elapsed * m.speed * 1.2 + currentScroll * 3.0;
      m.inner.rotation.y = -elapsed * m.speed * 1.5;
      m.inner.rotation.z = elapsed * m.speed * 0.8;
    });

    // Animate Event Horizon Beacon
    beaconGroup.rotation.z = elapsed * 0.35;
    beaconGroup.rotation.x = Math.sin(elapsed * 0.4) * 0.35;

    renderer.render(scene, camera);
  };

  onScroll();
  rafId = requestAnimationFrame(animate);

  const cleanup = () => {
    cancelAnimationFrame(rafId);
    window.removeEventListener('scroll', onScroll);
    window.removeEventListener('pointermove', onPointerMove);
    window.removeEventListener('resize', onResize);
    window.removeEventListener('pagehide', cleanup);
    renderer.dispose();
  };
  window.addEventListener('pagehide', cleanup);

  return { destroy: cleanup };
}
