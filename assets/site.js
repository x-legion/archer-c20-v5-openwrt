/* ============================================================================
   tp_recovery.bin — page behaviour
   · hero entrance (GSAP)
   · "ninety seconds" dealt moment (ScrollTrigger, scrubbed, no pinning)
   · hero drawing (three.js, ink lines on paper)
   Anything that fails to load leaves the page static and readable.
   ========================================================================== */

const root = document.documentElement;
root.classList.add('js');

/* ── language switch (guide page): works even if the motion modules fail ── */
(() => {
  const buttons = [...document.querySelectorAll('[data-set-lang]')];
  if (!buttons.length) return;
  const nodes = [...document.querySelectorAll('[data-lang]')];
  const stored = () => { try { return localStorage.getItem('c20-lang'); } catch (e) { return null; } };
  const apply = (lang, remember) => {
    root.lang = lang === 'bn' ? 'bn' : 'en';
    nodes.forEach((el) => { el.hidden = el.dataset.lang !== root.lang; });
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.setLang === root.lang)));
    if (remember) {
      try { localStorage.setItem('c20-lang', root.lang); } catch (e) { /* private mode */ }
      const u = new URL(location.href);
      u.searchParams.set('lang', root.lang);
      history.replaceState(null, '', u);
    }
  };
  const fromUrl = new URL(location.href).searchParams.get('lang');
  apply(fromUrl === 'bn' || fromUrl === 'en' ? fromUrl : (stored() || 'en'), false);
  buttons.forEach((b) => b.addEventListener('click', () => apply(b.dataset.setLang, true)));
})();

const reduceQuery = matchMedia('(prefers-reduced-motion: reduce)');
const reduced = () => reduceQuery.matches;

/* if the modules never arrive, give the page its static state back */
const safety = setTimeout(() => {
  if (root.dataset.booted !== '1') root.classList.remove('js');
}, 4000);

/* ─────────────────────────────── hero drawing ─────────────────────────────── */

function initScene(mount) {
  const canvas = mount.querySelector('[data-scene]');
  const motionBtn = mount.querySelector('[data-motion]');
  if (!canvas) return null;

  return import('three').then((THREE) => {
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    } catch (err) {
      return null; // keep the static SVG drawing
    }

    const ink = 0x1c1d1f;
    const accent = 0xb04a17;

    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 100);
    camera.position.set(2.75, 2.0, 3.7);
    camera.lookAt(0, 0.32, 0);

    const line = (points, color = ink, opacity = 1) => {
      const geo = new THREE.BufferGeometry().setFromPoints(points);
      return new THREE.Line(geo, new THREE.LineBasicMaterial({ color, transparent: true, opacity }));
    };

    const group = new THREE.Group();
    scene.add(group);

    /* body */
    const bodyGeo = new THREE.BoxGeometry(2.25, 0.3, 1.05);
    group.add(new THREE.LineSegments(
      new THREE.EdgesGeometry(bodyGeo),
      new THREE.LineBasicMaterial({ color: ink, transparent: true, opacity: 0.92 })
    ));

    /* lid seam */
    const lid = new THREE.EdgesGeometry(new THREE.BoxGeometry(2.0, 0.02, 0.86));
    const lidLines = new THREE.LineSegments(lid, new THREE.LineBasicMaterial({ color: ink, transparent: true, opacity: 0.4 }));
    lidLines.position.y = 0.152;
    group.add(lidLines);

    /* base slab */
    const slabLines = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(2.42, 0.04, 1.24)),
      new THREE.LineBasicMaterial({ color: ink, transparent: true, opacity: 0.32 })
    );
    slabLines.position.y = -0.2;
    group.add(slabLines);

    /* antennas: three uprights, slight rake */
    [-0.72, -0.14, 0.44].forEach((x, i) => {
      const h = 1.1 - i * 0.06;
      const a = line([
        new THREE.Vector3(x, 0.15, -0.26),
        new THREE.Vector3(x + 0.12, 0.15 + h, -0.34)
      ], ink, 0.9);
      group.add(a);
      const tip = line([
        new THREE.Vector3(x + 0.12, 0.15 + h, -0.34),
        new THREE.Vector3(x + 0.15, 0.15 + h + 0.1, -0.35)
      ], accent, 1);
      group.add(tip);
    });

    /* status LED */
    const led = new THREE.Mesh(
      new THREE.SphereGeometry(0.035, 12, 12),
      new THREE.MeshBasicMaterial({ color: accent })
    );
    led.position.set(0.98, 0.02, 0.34);
    group.add(led);

    /* signal rings, on the bench plane */
    const rings = [];
    for (let i = 0; i < 3; i++) {
      const pts = [];
      const radius = 1;
      for (let s = 0; s <= 96; s++) {
        const t = (s / 96) * Math.PI * 2;
        pts.push(new THREE.Vector3(Math.cos(t) * radius, 0, Math.sin(t) * radius));
      }
      const ring = line(pts, accent, 0.55);
      ring.position.y = -0.21;
      ring.userData.phase = i / 3;
      group.add(ring);
      rings.push(ring);
    }

    /* bench grid */
    const gridPts = [];
    for (let x = -3; x <= 3; x += 0.5) gridPts.push(new THREE.Vector3(x, -0.215, -1.5), new THREE.Vector3(x, -0.215, 1.5));
    for (let z = -1.5; z <= 1.5; z += 0.5) gridPts.push(new THREE.Vector3(-3, -0.215, z), new THREE.Vector3(3, -0.215, z));
    const grid = new THREE.LineSegments(
      new THREE.BufferGeometry().setFromPoints(gridPts),
      new THREE.LineBasicMaterial({ color: ink, transparent: true, opacity: 0.11 })
    );
    scene.add(grid);

    /* dust for depth */
    const dustPos = new Float32Array(150 * 3);
    for (let i = 0; i < dustPos.length; i += 3) {
      dustPos[i] = (Math.random() - 0.5) * 7;
      dustPos[i + 1] = Math.random() * 2.6 - 0.3;
      dustPos[i + 2] = (Math.random() - 0.5) * 5;
    }
    const dustGeo = new THREE.BufferGeometry();
    dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPos, 3));
    const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: ink, size: 0.022, transparent: true, opacity: 0.4 }));
    scene.add(dust);

    /* sizing */
    const resize = () => {
      const w = mount.clientWidth || 1;
      const h = mount.clientHeight || 1;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    };
    resize();
    const ro = new ResizeObserver(resize);
    ro.observe(mount);

    /* pointer parallax */
    const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
    mount.addEventListener('pointermove', (e) => {
      const r = mount.getBoundingClientRect();
      pointer.tx = ((e.clientX - r.left) / r.width - 0.5) * 0.5;
      pointer.ty = ((e.clientY - r.top) / r.height - 0.5) * 0.3;
    });
    mount.addEventListener('pointerleave', () => { pointer.tx = 0; pointer.ty = 0; });

    let running = true;
    let raf = 0;
    const clock = { t: 0, last: 0 };

    const draw = (dt) => {
      clock.t += dt;
      pointer.x += (pointer.tx - pointer.x) * 0.06;
      pointer.y += (pointer.ty - pointer.y) * 0.06;

      group.rotation.y = Math.sin(clock.t * 0.16) * 0.42 + pointer.x * 0.5;
      group.position.y = Math.sin(clock.t * 0.6) * 0.016;

      rings.forEach((ring) => {
        const p = (clock.t * 0.32 + ring.userData.phase) % 1;
        const s = 0.32 + p * 1.62;
        ring.scale.setScalar(s);
        ring.material.opacity = 0.5 * (1 - p);
      });
      led.material.opacity = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(clock.t * 2.1));

      camera.position.x = 2.75 + pointer.x * 0.34;
      camera.position.y = 2.0 - pointer.y * 0.22;
      camera.lookAt(0, 0.32, 0);

      renderer.render(scene, camera);
    };

    const loop = (now) => {
      if (!running) return;
      const dt = clock.last ? Math.min(0.05, (now - clock.last) / 1000) : 0.016;
      clock.last = now;
      draw(dt);
      raf = requestAnimationFrame(loop);
    };

    const start = () => {
      if (running && !raf) { clock.last = 0; raf = requestAnimationFrame(loop); }
    };
    const stop = () => {
      running = false;
      cancelAnimationFrame(raf);
      raf = 0;
    };
    const resume = () => {
      running = true;
      start();
    };

    /* pause control (WCAG 2.2.2): label flips, no aria-pressed */
    if (motionBtn) {
      motionBtn.hidden = false;
      motionBtn.addEventListener('click', () => {
        if (running) {
          stop();
          motionBtn.textContent = 'Play motion';
        } else {
          resume();
          motionBtn.textContent = 'Pause motion';
        }
      });
    }

    /* don't burn the battery off-screen or in a hidden tab */
    const io = new IntersectionObserver((entries) => {
      const visible = entries.some((e) => e.isIntersecting);
      if (visible && !document.hidden && motionBtn && motionBtn.textContent === 'Pause motion') resume();
      else stop();
    }, { threshold: 0.05 });
    io.observe(mount);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) stop();
      else if (motionBtn && motionBtn.textContent === 'Pause motion') resume();
    });

    draw(0.016); /* first frame, so the swap is never an empty ground */
    mount.dataset.mode = 'canvas';
    start();
    return renderer;
  }).catch(() => null);
}

/* ─────────────────────────────── boot ─────────────────────────────── */

(async () => {
  let gsap, ScrollTrigger;
  try {
    const g = await import('gsap');
    gsap = g.gsap || g.default;
    const st = await import('gsap/ScrollTrigger');
    ScrollTrigger = st.ScrollTrigger || st.default;
    gsap.registerPlugin(ScrollTrigger);
  } catch (err) {
    root.classList.remove('js');
    return;
  }

  /* 1 · hero entrance, once, on load */
  const heroCopy = document.querySelector('.hero-copy');
  const heroVisual = document.querySelector('[data-visual]');
  if (heroCopy) {
    const children = [...heroCopy.children];
    if (reduced()) {
      gsap.set(children, { opacity: 1, y: 0 });
      if (heroVisual) gsap.set(heroVisual, { opacity: 1, scale: 1 });
    } else {
      const tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
      tl.fromTo(children, { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.95, stagger: 0.085 })
        .fromTo(heroVisual, { opacity: 0, scale: 0.965 }, { opacity: 1, scale: 1, duration: 1.25 }, 0.15);
    }
  }

  /* 2 · the dealt moment: nine years of patience in ninety seconds */
  const moment = document.querySelector('[data-moment]');
  if (moment && !reduced()) {
    const beats = [...moment.querySelectorAll('.beat')];
    const ticks = [...moment.querySelectorAll('[data-tick]')];
    const fill = moment.querySelector('[data-bench-fill]');
    const label = moment.querySelector('[data-bench-label]');
    const counter = moment.querySelector('[data-bench-count]');
    const led = moment.querySelector('.bench-led');
    const packets = [...moment.querySelectorAll('.bench-packets circle')];

    const script = [
      'waiting for reset',
      'static address set · 192.168.0.66',
      'serving tp_recovery.bin',
      'transferring 6,029,627 bytes',
      'written · rebooting into OpenWrt'
    ];
    let stage = -1;

    const setStage = (i) => {
      if (i === stage) return;
      stage = i;
      beats.forEach((b, k) => b.classList.toggle('is-on', k === i));
      ticks.forEach((t, k) => t.classList.toggle('is-on', k <= i));
      led.classList.toggle('is-on', i >= 2);
      if (label) label.textContent = script[Math.min(script.length - 1, i + 1)];
    };
    beats[0].classList.add('is-on');
    root.classList.add('armed');

    const setProgress = (p) => {
      if (fill) gsap.set(fill, { scaleX: p });
      if (counter) counter.textContent = `${Math.round(p * 100)} %`;
      const travel = Math.max(0, Math.min(1, (p - 0.42) / 0.42));
      packets.forEach((dot, k) => {
        const local = Math.max(0, Math.min(1, travel * 1.35 - k * 0.09));
        gsap.set(dot, { x: local * 196, opacity: local > 0.02 && local < 0.995 ? 1 - Math.abs(local - 0.5) * 0.4 : 0 });
      });
      setStage(Math.min(3, Math.floor(p * 4.001)));
    };
    setProgress(0);

    ScrollTrigger.create({
      trigger: moment,
      start: 'top 74%',
      end: 'bottom 86%',
      onUpdate: (self) => setProgress(self.progress),
      onRefresh: (self) => setProgress(self.progress)
    });
  } else if (moment) {
    /* reduced motion: final state, no scroll coupling */
    moment.querySelectorAll('.beat').forEach((b) => b.classList.add('is-on'));
  }

  /* 3 · hero drawing */
  const visual = document.querySelector('[data-visual]');
  if (visual && !reduced()) {
    try { await initScene(visual); } catch (err) { /* static SVG stays */ }
  }

  root.dataset.booted = '1';
  clearTimeout(safety);
})();
