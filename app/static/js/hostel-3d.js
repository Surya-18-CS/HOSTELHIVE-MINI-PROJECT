/**
 * HostelHive AI — Exact Reference 3D Engine
 * -----------------------------------------------------------------------------
 * 1. Isometric Collegiate Hostel Building (Matching Reference Video Frame 00:00)
 *    - Classical-Modern Stone Facade with Quoins, Mouldings & Pediment
 *    - Mansard Slate Roof with Dormer Windows & Balconies
 *    - Arched Grand Entrance Portico & Glowing Multi-Pane Windows
 *    - Floating Stone Pedestal & Undulating Glowing Cyan Starry Particle Floor
 *    - Interactive 3D Hotspot on Room 302 with "AC not cooling" Callout
 * 2. 3D Floating AI Robot Mascot ("HiveMate") (Matching Video Frame 00:06)
 *    - Glossy White Ceramic Body, Dark Curved Visor & Glowing Happy Cyan Eyes
 *    - Headphone Ear Pods with LED Rings & Floating Gesturing Hands
 *    - Rotating Holographic Pedestal Ring & Upward Particle Energy Stream
 */

(function () {
  'use strict';

  function initWhenReady() {
    if (typeof THREE === 'undefined') {
      setTimeout(initWhenReady, 50);
      return;
    }
    initIsometricHostel();
    initHiveMateRobot();
  }

  // ===========================================================================
  // 1. ISOMETRIC COLLEGIATE HOSTEL BUILDING & STARRY PARTICLE FLOOR (BACKGROUND)
  // ===========================================================================
  function initIsometricHostel() {
    const canvas = document.getElementById('hostel3dCanvas');
    if (!canvas) return;

    const stage = canvas.parentElement;
    let width = (stage && stage.clientWidth > 0) ? stage.clientWidth : window.innerWidth;
    let height = (stage && stage.clientHeight > 0) ? stage.clientHeight : 850;

    // --- Scene & Isometric Camera Setup ---
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x070d1e, 0.015);

    const camera = new THREE.PerspectiveCamera(32, width / height, 0.1, 150);
    // Classical isometric angle: elevated 3/4 view
    const baseCamPos = new THREE.Vector3(8.8, 6.2, 10.8);
    camera.position.copy(baseCamPos);
    camera.lookAt(0.6, 0.4, 0);

    const renderer = new THREE.WebGLRenderer({
      canvas: canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.35;

    // --- Procedural Canvas Textures ---
    // A. Classical Limestone / Ashlar Masonry
    function createStoneTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 512;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#94a3b8'; // Base light ashlar stone
      ctx.fillRect(0, 0, 512, 512);

      // Fine stone block grid
      ctx.strokeStyle = '#475569';
      ctx.lineWidth = 1.5;
      const bH = 32;
      const bW = 64;
      let row = 0;
      for (let y = 0; y < 512; y += bH) {
        const offset = (row % 2 === 0) ? 0 : bW / 2;
        row++;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(512, y);
        ctx.stroke();
        for (let x = -offset; x < 512 + bW; x += bW) {
          ctx.beginPath();
          ctx.moveTo(x, y);
          ctx.lineTo(x, y + bH);
          ctx.stroke();

          // Subtle stone tone variation
          const shade = (Math.random() - 0.5) * 18;
          ctx.fillStyle = `rgba(255, 255, 255, ${0.04 + Math.random() * 0.06})`;
          ctx.fillRect(x + 1, y + 1, bW - 2, bH - 2);
        }
      }

      // Stone grain noise
      ctx.fillStyle = 'rgba(0, 0, 0, 0.05)';
      for (let i = 0; i < 4000; i++) {
        ctx.fillRect(Math.random() * 512, Math.random() * 512, 1.5, 1.5);
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(2, 2);
      return tex;
    }

    // B. Dark Slate Roof Shingles Texture
    function createRoofTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 256;
      cvs.height = 256;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#1e293b'; // Deep slate blue/grey
      ctx.fillRect(0, 0, 256, 256);

      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 1;
      for (let y = 0; y < 256; y += 16) {
        const off = (y % 32 === 0) ? 0 : 16;
        for (let x = -off; x < 256 + 32; x += 32) {
          ctx.strokeRect(x, y, 32, 16);
          ctx.fillStyle = Math.random() > 0.5 ? '#334155' : '#1e293b';
          ctx.fillRect(x + 1, y + 1, 30, 14);
        }
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(3, 3);
      return tex;
    }

    // C. Architectural Multi-Pane Window (Warm Gold / Lit)
    function createWindowTexture(isLit) {
      const cvs = document.createElement('canvas');
      cvs.width = 128;
      cvs.height = 180;
      const ctx = cvs.getContext('2d');

      // Heavy White Stone Architrave
      ctx.fillStyle = '#f8fafc';
      ctx.fillRect(0, 0, 128, 180);

      // Outer Frame
      ctx.fillStyle = '#334155';
      ctx.fillRect(8, 8, 112, 164);

      if (isLit) {
        // Warm incandescent interior light
        const grad = ctx.createLinearGradient(0, 0, 0, 180);
        grad.addColorStop(0, '#fef08a');
        grad.addColorStop(0.7, '#f59e0b');
        grad.addColorStop(1, '#b45309');
        ctx.fillStyle = grad;
        ctx.fillRect(14, 14, 100, 152);

        // Curtains
        ctx.fillStyle = 'rgba(255, 255, 255, 0.45)';
        ctx.fillRect(14, 14, 22, 152);
        ctx.fillRect(92, 14, 22, 152);
      } else {
        // Dark glass
        ctx.fillStyle = '#0f172a';
        ctx.fillRect(14, 14, 100, 152);
      }

      // Aluminum Mullions (6-Pane Window)
      ctx.fillStyle = '#e2e8f0';
      ctx.fillRect(61, 14, 6, 152); // Vertical
      ctx.fillRect(14, 62, 100, 6); // Horizontal 1
      ctx.fillRect(14, 114, 100, 6); // Horizontal 2

      return new THREE.CanvasTexture(cvs);
    }

    // --- Materials ---
    const stoneTex = createStoneTexture();
    const roofTex = createRoofTexture();

    const stoneMat = new THREE.MeshStandardMaterial({
      map: stoneTex,
      roughness: 0.72,
      metalness: 0.1,
      color: 0xe2e8f0
    });

    const trimWhiteMat = new THREE.MeshStandardMaterial({
      color: 0xf8fafc,
      roughness: 0.5,
      metalness: 0.15
    });

    const roofSlateMat = new THREE.MeshStandardMaterial({
      map: roofTex,
      roughness: 0.65,
      metalness: 0.25,
      color: 0x64748b
    });

    const darkAccentMat = new THREE.MeshStandardMaterial({
      color: 0x0f172a,
      roughness: 0.4,
      metalness: 0.7
    });

    const goldLitMat = new THREE.MeshStandardMaterial({
      map: createWindowTexture(true),
      emissive: 0xf59e0b,
      emissiveIntensity: 1.5,
      roughness: 0.2
    });

    const darkWindowMat = new THREE.MeshStandardMaterial({
      map: createWindowTexture(false),
      roughness: 0.2,
      metalness: 0.8
    });

    // Special Alert Window Material for Room 302
    const alertWindowMat = new THREE.MeshStandardMaterial({
      map: createWindowTexture(true),
      emissive: 0x06b6d4, // Cyan pulse
      emissiveIntensity: 2.2,
      roughness: 0.2
    });

    // --- Master Building Group ---
    const buildingGroup = new THREE.Group();
    scene.add(buildingGroup);

    // 1. Floating Stone Pedestal / Plinth
    const plinthGeom = new THREE.BoxGeometry(7.2, 0.4, 5.6);
    const plinthMat = new THREE.MeshStandardMaterial({
      color: 0x1e293b,
      roughness: 0.7,
      metalness: 0.2
    });
    const plinth = new THREE.Mesh(plinthGeom, plinthMat);
    plinth.position.y = 0.2;
    plinth.castShadow = true;
    plinth.receiveShadow = true;
    buildingGroup.add(plinth);

    // Beveled plinth lip
    const lipGeom = new THREE.BoxGeometry(7.5, 0.1, 5.9);
    const lip = new THREE.Mesh(lipGeom, trimWhiteMat);
    lip.position.y = 0.4;
    lip.castShadow = true;
    buildingGroup.add(lip);

    // 2. Central Classical Building Core (3 Stories + Mansard Roof)
    const centralCoreGeom = new THREE.BoxGeometry(3.6, 3.4, 4.4);
    const centralCore = new THREE.Mesh(centralCoreGeom, stoneMat);
    centralCore.position.set(0, 2.1, 0);
    centralCore.castShadow = true;
    centralCore.receiveShadow = true;
    buildingGroup.add(centralCore);

    // 3. Flanking Side Wings (East Wing & West Wing)
    function createSideWing(posX) {
      const wing = new THREE.Group();
      wing.position.set(posX, 1.8, 0);

      const wingGeom = new THREE.BoxGeometry(1.6, 2.8, 3.8);
      const wingMesh = new THREE.Mesh(wingGeom, stoneMat);
      wingMesh.castShadow = true;
      wingMesh.receiveShadow = true;
      wing.add(wingMesh);

      // Wing Roof (Hipped Mansard)
      const wRoofGeom = new THREE.CylinderGeometry(0.5, 1.35, 1.0, 4);
      const wRoof = new THREE.Mesh(wRoofGeom, roofSlateMat);
      wRoof.rotation.y = Math.PI / 4;
      wRoof.position.set(0, 1.9, 0);
      wRoof.castShadow = true;
      wing.add(wRoof);

      // Corner Quoin Stones
      [-0.8, 0.8].forEach(qx => {
        [1.9, -1.9].forEach(qz => {
          for (let q = 0; q < 8; q++) {
            const quoinW = (q % 2 === 0) ? 0.22 : 0.14;
            const quoin = new THREE.Mesh(new THREE.BoxGeometry(quoinW, 0.24, quoinW), trimWhiteMat);
            quoin.position.set(qx - (qx > 0 ? 0.08 : -0.08), -1.1 + q * 0.35, qz - (qz > 0 ? 0.08 : -0.08));
            wing.add(quoin);
          }
        });
      });

      // Horizontal Cornices
      [-0.4, 0.6, 1.4].forEach(cy => {
        const cornice = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.08, 3.9), trimWhiteMat);
        cornice.position.y = cy;
        wing.add(cornice);
      });

      // Side Windows
      for (let f = 0; f < 3; f++) {
        const win = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.64, 0.06), Math.random() > 0.3 ? goldLitMat : darkWindowMat);
        win.position.set(0, -0.8 + f * 0.95, 1.92);
        wing.add(win);
      }

      buildingGroup.add(wing);
    }
    createSideWing(-2.5); // West / Tunga Wing
    createSideWing(2.5);  // East / Krishna Wing

    // 4. Central Grand Mansard Roof
    const mainRoofGeom = new THREE.CylinderGeometry(1.2, 2.6, 1.6, 4);
    const mainRoof = new THREE.Mesh(mainRoofGeom, roofSlateMat);
    mainRoof.rotation.y = Math.PI / 4;
    mainRoof.position.set(0, 4.4, 0);
    mainRoof.castShadow = true;
    buildingGroup.add(mainRoof);

    // Triangular Pediment / Gable on Facade
    const pedimentGeom = new THREE.ConeGeometry(1.3, 0.8, 3);
    const pediment = new THREE.Mesh(pedimentGeom, trimWhiteMat);
    pediment.rotation.z = Math.PI / 2;
    pediment.rotation.y = Math.PI / 2;
    pediment.position.set(0, 4.0, 2.22);
    buildingGroup.add(pediment);

    // Decorative Clock / Medallion in Pediment
    const clockGeom = new THREE.CylinderGeometry(0.22, 0.22, 0.06, 16);
    const clock = new THREE.Mesh(clockGeom, trimWhiteMat);
    clock.rotation.x = Math.PI / 2;
    clock.position.set(0, 3.95, 2.26);
    buildingGroup.add(clock);

    // 5. Grand Arched Entrance Portico
    const porticoGeom = new THREE.BoxGeometry(1.8, 1.4, 0.8);
    const portico = new THREE.Mesh(porticoGeom, trimWhiteMat);
    portico.position.set(0, 1.1, 2.5);
    portico.castShadow = true;
    buildingGroup.add(portico);

    // Arch Opening
    const archHoleGeom = new THREE.CylinderGeometry(0.45, 0.45, 0.9, 16, 1, false, 0, Math.PI);
    const archHoleMat = new THREE.MeshBasicMaterial({ color: 0x070d1e });
    const archHole = new THREE.Mesh(archHoleGeom, archHoleMat);
    archHole.rotation.z = Math.PI / 2;
    archHole.rotation.y = Math.PI / 2;
    archHole.position.set(0, 1.25, 2.6);
    buildingGroup.add(archHole);

    // Portico Columns
    [-0.7, 0.7].forEach(cx => {
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 1.4, 12), trimWhiteMat);
      col.position.set(cx, 1.1, 2.85);
      col.castShadow = true;
      buildingGroup.add(col);
    });

    // Entrance Steps
    for (let s = 0; s < 4; s++) {
      const step = new THREE.Mesh(new THREE.BoxGeometry(2.0 + s * 0.2, 0.08, 0.25), trimWhiteMat);
      step.position.set(0, 0.44 - s * 0.08, 2.8 + s * 0.22);
      step.receiveShadow = true;
      buildingGroup.add(step);
    }

    // Warm Portico Light
    const porticoLight = new THREE.PointLight(0xf59e0b, 2.4, 6.0, 1.8);
    porticoLight.position.set(0, 1.3, 2.6);
    buildingGroup.add(porticoLight);

    // 6. Facade Windows & Balconies
    const windowMeshList = [];
    let room302Mesh = null;

    // 3 Floors of Windows on Central Core
    for (let floor = 0; floor < 3; floor++) {
      const floorY = 1.1 + floor * 1.05;

      [-1.1, 0, 1.1].forEach((wx, colIdx) => {
        // Skip center ground floor (that's the entrance!)
        if (floor === 0 && colIdx === 1) return;

        // Is this Room 302? (Floor 2, Right column: 3rd floor East wing!)
        const isRoom302 = (floor === 2 && colIdx === 2);
        const curMat = isRoom302 ? alertWindowMat : (Math.random() > 0.25 ? goldLitMat : darkWindowMat);

        const win = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.75, 0.06), curMat);
        win.position.set(wx, floorY, 2.22);
        buildingGroup.add(win);

        if (isRoom302) {
          room302Mesh = win;
        } else {
          windowMeshList.push({
            mesh: win,
            isLit: curMat === goldLitMat,
            speed: 0.8 + Math.random() * 2.0,
            offset: Math.random() * Math.PI * 2
          });
        }

        // Window Stone Sill & Pediment Head
        const sill = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.06, 0.12), trimWhiteMat);
        sill.position.set(wx, floorY - 0.4, 2.26);
        buildingGroup.add(sill);

        // Stone Balconette on 2nd and 3rd Floor
        if (floor >= 1) {
          const balFloor = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.06, 0.35), trimWhiteMat);
          balFloor.position.set(wx, floorY - 0.42, 2.38);
          buildingGroup.add(balFloor);

          const balRail = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.3, 0.04), trimWhiteMat);
          balRail.position.set(wx, floorY - 0.24, 2.54);
          buildingGroup.add(balRail);
        }
      });
    }

    // Dormer Windows on Mansard Roof
    [-0.9, 0, 0.9].forEach(dx => {
      const dormer = new THREE.Group();
      dormer.position.set(dx, 4.4, 1.4);

      const dHouse = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.55, 0.5), trimWhiteMat);
      dormer.add(dHouse);

      const dRoof = new THREE.Mesh(new THREE.ConeGeometry(0.38, 0.35, 4), roofSlateMat);
      dRoof.rotation.y = Math.PI / 4;
      dRoof.position.y = 0.4;
      dormer.add(dRoof);

      const dWin = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.38, 0.04), goldLitMat);
      dWin.position.set(0, 0, 0.26);
      dormer.add(dWin);

      buildingGroup.add(dormer);
    });

    // --- 7. Undulating Starry Glowing Particle Floor (Matching Reference Video) ---
    const particleCount = 2200;
    const particlePositions = new Float32Array(particleCount * 3);
    const particleColors = new Float32Array(particleCount * 3);
    const particleBaseY = new Float32Array(particleCount);

    const cCyan = new THREE.Color(0x38bdf8);
    const cBlue = new THREE.Color(0x2563eb);
    const cWhite = new THREE.Color(0xf8fafc);

    let idx = 0;
    const gridRadius = 26.0;

    for (let i = 0; i < particleCount; i++) {
      const r = Math.sqrt(Math.random()) * gridRadius + 2.0;
      const theta = Math.random() * Math.PI * 2;

      const px = Math.cos(theta) * r;
      const pz = Math.sin(theta) * r;
      const py = -0.25 + (Math.random() - 0.5) * 0.35;

      particlePositions[idx * 3] = px;
      particlePositions[idx * 3 + 1] = py;
      particlePositions[idx * 3 + 2] = pz;
      particleBaseY[idx] = py;

      // Color variation: electric cyan, blue, white sparkles
      const t = Math.random();
      const pColor = t > 0.55 ? cCyan : (t > 0.2 ? cBlue : cWhite);
      particleColors[idx * 3] = pColor.r;
      particleColors[idx * 3 + 1] = pColor.g;
      particleColors[idx * 3 + 2] = pColor.b;

      idx++;
    }

    const particleGeom = new THREE.BufferGeometry();
    particleGeom.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
    particleGeom.setAttribute('color', new THREE.BufferAttribute(particleColors, 3));

    // Particle Material with Soft Glow
    const particleMat = new THREE.PointsMaterial({
      size: 0.12,
      vertexColors: true,
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending
    });

    const particleSystem = new THREE.Points(particleGeom, particleMat);
    scene.add(particleSystem);

    // --- 8. Lighting Environment ---
    const hemiLight = new THREE.HemisphereLight(0x93c5fd, 0x080f1e, 1.4);
    scene.add(hemiLight);

    const sunLight = new THREE.DirectionalLight(0xfff7ed, 3.2);
    sunLight.position.set(12, 16, 14);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 2048;
    sunLight.shadow.mapSize.height = 2048;
    sunLight.shadow.camera.near = 1.0;
    sunLight.shadow.camera.far = 45;
    sunLight.shadow.camera.left = -10;
    sunLight.shadow.camera.right = 10;
    sunLight.shadow.camera.top = 10;
    sunLight.shadow.camera.bottom = -10;
    sunLight.shadow.bias = -0.0004;
    scene.add(sunLight);

    const blueRimLight = new THREE.DirectionalLight(0x38bdf8, 2.0);
    blueRimLight.position.set(-14, 8, -12);
    scene.add(blueRimLight);

    // --- 9. Mouse Orbit, Parallax & Scroll Controls ---
    let isDragging = false;
    let prevMouse = { x: 0, y: 0 };
    let targetRotY = 0.0;
    let targetRotX = 0.0;
    let currentRotY = 0.0;
    let currentRotX = 0.0;
    let targetZoom = 1.0;
    let currentZoom = 1.0;
    let mouseParallaxX = 0.0;
    let mouseParallaxY = 0.0;

    // Ambient Mouse Parallax (Tilts gently as cursor moves over the page)
    window.addEventListener('mousemove', function (e) {
      if (!isDragging) {
        const nx = (e.clientX / window.innerWidth) * 2 - 1;
        const ny = (e.clientY / window.innerHeight) * 2 - 1;
        mouseParallaxX = nx * 0.22;
        mouseParallaxY = -ny * 0.12;
      } else {
        const dx = e.clientX - prevMouse.x;
        const dy = e.clientY - prevMouse.y;
        targetRotY += dx * 0.005;
        targetRotX = Math.max(-0.25, Math.min(0.35, targetRotX + dy * 0.003));
        prevMouse = { x: e.clientX, y: e.clientY };
      }
    }, { passive: true });

    window.addEventListener('mousedown', function (e) {
      if (e.target.closest('a, button, input, textarea, select, .hh-hero-preview-frame, .hh-hero-stat-card, .hh-landing-navbar, .dropdown-menu, .hh-portal-card-liquid, .hh-hostel-house-card, .hh-ai-bento-card, .hh-3d-bg-dock')) return;
      isDragging = true;
      prevMouse = { x: e.clientX, y: e.clientY };
    });

    window.addEventListener('mouseup', function () {
      isDragging = false;
    });

    // Touch Support
    window.addEventListener('touchstart', function (e) {
      if (e.touches.length === 1 && !e.target.closest('a, button, input, textarea, .hh-hero-preview-frame, .hh-hero-stat-card, .hh-3d-bg-dock')) {
        isDragging = true;
        prevMouse = { x: e.touches[0].clientX, y: e.touches[0].clientY };
      }
    }, { passive: true });

    window.addEventListener('touchmove', function (e) {
      if (!isDragging || e.touches.length !== 1) return;
      const dx = e.touches[0].clientX - prevMouse.x;
      const dy = e.touches[0].clientY - prevMouse.y;
      targetRotY += dx * 0.006;
      targetRotX = Math.max(-0.25, Math.min(0.35, targetRotX + dy * 0.004));
      prevMouse = { x: e.touches[0].clientX, y: e.touches[0].clientY };
    }, { passive: true });

    window.addEventListener('touchend', function () {
      isDragging = false;
    });

    // Scroll Integration
    let scrollProgress = 0;
    function onScroll() {
      const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
      scrollProgress = maxScroll > 0 ? window.scrollY / maxScroll : 0;
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    // Resize Handler with Responsive Camera & Building Placement
    function onResize() {
      width = (stage && stage.clientWidth > 0) ? stage.clientWidth : window.innerWidth;
      height = (stage && stage.clientHeight > 0) ? stage.clientHeight : 850;
      camera.aspect = width / height;

      if (width < 768) {
        camera.fov = 42;
        baseCamPos.set(9.6, 7.8, 12.5);
        buildingGroup.position.set(0, -0.35, 0);
        camera.lookAt(0, 0.4, 0);
      } else if (width < 1200) {
        camera.fov = 36;
        baseCamPos.set(8.8, 6.6, 11.2);
        buildingGroup.position.set(0.4, 0.05, 0);
        camera.lookAt(0.4, 0.4, 0);
      } else {
        camera.fov = 32;
        baseCamPos.set(8.8, 6.2, 10.8);
        buildingGroup.position.set(0.75, 0.1, 0);
        camera.lookAt(0.6, 0.4, 0);
      }
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    }
    window.addEventListener('resize', onResize);
    onResize();

    // 3D Room 302 Screen Tracker for HTML Speech Bubble
    const room302Callout = document.getElementById('hhRoom302Callout');
    const tempVec = new THREE.Vector3();

    function updateRoom302Callout() {
      if (!room302Callout || !room302Mesh) return;
      room302Mesh.getWorldPosition(tempVec);
      tempVec.y += 0.25;
      tempVec.project(camera);

      // Check if visible in front of camera
      if (tempVec.z < 1) {
        const x = (tempVec.x * 0.5 + 0.5) * width;
        const y = (-(tempVec.y * 0.5) + 0.5) * height;
        room302Callout.style.transform = `translate(${x}px, ${y}px)`;
        room302Callout.style.display = 'block';
      } else {
        room302Callout.style.display = 'none';
      }
    }

    // --- 10. Render Loop ---
    let lastTime = performance.now();

    function renderLoop(now) {
      requestAnimationFrame(renderLoop);

      const timeSec = now * 0.001;
      const dt = Math.min((now - lastTime) / 1000, 0.1);
      lastTime = now;

      // Inertial rotation damping + mouse parallax
      currentRotY += (targetRotY + mouseParallaxX - currentRotY) * 0.05;
      currentRotX += (targetRotX + mouseParallaxY - currentRotX) * 0.05;
      currentZoom += (targetZoom - currentZoom) * 0.06;

      buildingGroup.rotation.y = currentRotY;
      buildingGroup.rotation.x = currentRotX;

      // Gentle floating levitation
      const baseYOffset = width < 768 ? -0.35 : (width < 1200 ? 0.05 : 0.1);
      buildingGroup.position.y = baseYOffset + Math.sin(timeSec * 1.3) * 0.05;

      // Camera transitions on scroll: In hero it stays centered, on scroll it smoothly shifts
      let camZ = baseCamPos.z * currentZoom;
      let camY = baseCamPos.y;
      let camX = baseCamPos.x;

      if (scrollProgress > 0.05 && scrollProgress < 0.45) {
        // Zoom slightly into the building during scroll
        camZ = (baseCamPos.z - 1.5) * currentZoom;
        camY = baseCamPos.y - 0.3;
      }

      camera.position.x = THREE.MathUtils.lerp(camera.position.x, camX, 0.05);
      camera.position.y = THREE.MathUtils.lerp(camera.position.y, camY, 0.05);
      camera.position.z = THREE.MathUtils.lerp(camera.position.z, camZ, 0.05);
      camera.lookAt(width < 768 ? 0 : 0.6, 0.4, 0);

      // Undulate Starry Particle Ground (Oceanic wave movement)
      const posAttr = particleGeom.attributes.position;
      const posArr = posAttr.array;
      for (let i = 0; i < particleCount; i++) {
        const px = posArr[i * 3];
        const pz = posArr[i * 3 + 2];
        const base = particleBaseY[i];
        posArr[i * 3 + 1] = base + Math.sin(px * 0.26 + timeSec * 1.4) * Math.cos(pz * 0.26 + timeSec * 1.1) * 0.26;
      }
      posAttr.needsUpdate = true;

      // Room 302 Alert Pulse Animation
      if (alertWindowMat) {
        const pulse = 1.8 + Math.sin(timeSec * 4.0) * 0.8;
        alertWindowMat.emissiveIntensity = pulse;
      }

      // Other Windows Twinkle
      for (let i = 0; i < windowMeshList.length; i++) {
        const item = windowMeshList[i];
        if (item.isLit) {
          item.mesh.material.emissiveIntensity = 1.3 + Math.sin(timeSec * item.speed + item.offset) * 0.3;
        }
      }

      // Update 2D/3D Callout tracker
      updateRoom302Callout();

      renderer.render(scene, camera);
    }

    requestAnimationFrame(renderLoop);
    stage.classList.add('is-loaded');

    // Controls bindings
    window.hhZoomIn = function () { targetZoom = Math.max(0.65, targetZoom - 0.2); };
    window.hhZoomOut = function () { targetZoom = Math.min(1.6, targetZoom + 0.2); };
    window.hhResetView = function () {
      targetRotY = 0.0;
      targetRotX = 0.0;
      targetZoom = 1.0;
    };
  }

  // ===========================================================================
  // 2. 3D FLOATING AI ROBOT MASCOT ("HIVEMATE") (Frame 00:06)
  // ===========================================================================
  function initHiveMateRobot() {
    const canvas = document.getElementById('hivemate3dCanvas');
    if (!canvas) return;

    let width = (canvas.parentElement && canvas.parentElement.clientWidth > 0) ? canvas.parentElement.clientWidth : (canvas.clientWidth > 0 ? canvas.clientWidth : 280);
    let height = (canvas.parentElement && canvas.parentElement.clientHeight > 0) ? canvas.parentElement.clientHeight : (canvas.clientHeight > 0 ? canvas.clientHeight : 120);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 50);
    camera.position.set(0, 0.4, 4.2);

    const renderer = new THREE.WebGLRenderer({
      canvas: canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    // Robot Materials
    const glossyWhiteMat = new THREE.MeshStandardMaterial({
      color: 0xf8fafc,
      roughness: 0.15,
      metalness: 0.25
    });

    const darkVisorMat = new THREE.MeshStandardMaterial({
      color: 0x090d16,
      roughness: 0.1,
      metalness: 0.95
    });

    const cyanGlowMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8
    });

    const chromeMat = new THREE.MeshStandardMaterial({
      color: 0x94a3b8,
      metalness: 0.95,
      roughness: 0.1
    });

    // Robot Master Group
    const robotGroup = new THREE.Group();
    scene.add(robotGroup);

    // 1. Robot Head (Rounded Sphere)
    const headGeom = new THREE.SphereGeometry(0.72, 32, 24);
    const head = new THREE.Mesh(headGeom, glossyWhiteMat);
    head.position.y = 0.65;
    robotGroup.add(head);

    // 2. Dark Glass Visor Screen
    const visorGeom = new THREE.SphereGeometry(0.66, 32, 16, 0, Math.PI, 0, Math.PI * 0.48);
    const visor = new THREE.Mesh(visorGeom, darkVisorMat);
    visor.rotation.x = -Math.PI / 4;
    visor.position.set(0, 0.68, 0.14);
    robotGroup.add(visor);

    // 3. Glowing Happy Cyan Eyes (^ ^)
    function createHappyEye(x) {
      const eyeGeom = new THREE.TorusGeometry(0.1, 0.024, 8, 16, Math.PI);
      const eye = new THREE.Mesh(eyeGeom, cyanGlowMat);
      eye.position.set(x, 0.68, 0.72);
      eye.rotation.z = Math.PI; // Inverted arch = smiling happy eye
      robotGroup.add(eye);
      return eye;
    }
    const leftEye = createHappyEye(-0.24);
    const rightEye = createHappyEye(0.24);

    // 4. Headphone Ear Pods with Cyan LED Rings
    [-0.72, 0.72].forEach((ex, i) => {
      const podGeom = new THREE.CylinderGeometry(0.22, 0.22, 0.14, 16);
      const pod = new THREE.Mesh(podGeom, darkVisorMat);
      pod.rotation.z = Math.PI / 2;
      pod.position.set(ex, 0.65, 0);
      robotGroup.add(pod);

      const ringGeom = new THREE.TorusGeometry(0.2, 0.02, 8, 24);
      const ring = new THREE.Mesh(ringGeom, cyanGlowMat);
      ring.rotation.y = Math.PI / 2;
      ring.position.set(ex + (i === 0 ? -0.07 : 0.07), 0.65, 0);
      robotGroup.add(ring);
    });

    // 5. Antenna on Top
    const antStem = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.22, 8), chromeMat);
    antStem.position.set(0, 1.42, 0);
    robotGroup.add(antStem);

    const antTip = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 12), cyanGlowMat);
    antTip.position.set(0, 1.55, 0);
    robotGroup.add(antTip);

    // 6. Cute Capsule Torso
    const bodyGeom = new THREE.CylinderGeometry(0.42, 0.32, 0.7, 24);
    const body = new THREE.Mesh(bodyGeom, glossyWhiteMat);
    body.position.y = -0.15;
    robotGroup.add(body);

    // Cyan Chest Emblem (HostelHive Hexagon)
    const emblemGeom = new THREE.CylinderGeometry(0.12, 0.12, 0.04, 6);
    const emblem = new THREE.Mesh(emblemGeom, cyanGlowMat);
    emblem.rotation.x = Math.PI / 2;
    emblem.position.set(0, -0.1, 0.38);
    robotGroup.add(emblem);

    // 7. Floating Gesturing Mitten Hands
    const handGeom = new THREE.SphereGeometry(0.14, 16, 16);
    const leftHand = new THREE.Mesh(handGeom, glossyWhiteMat);
    leftHand.position.set(-0.62, -0.18, 0.25);
    robotGroup.add(leftHand);

    const rightHand = new THREE.Mesh(handGeom, glossyWhiteMat);
    rightHand.position.set(0.62, -0.18, 0.25);
    robotGroup.add(rightHand);

    // 8. Holographic Glowing Ring on Ground
    const holoRingGeom = new THREE.TorusGeometry(1.1, 0.035, 12, 48);
    const holoRing = new THREE.Mesh(holoRingGeom, cyanGlowMat);
    holoRing.rotation.x = Math.PI / 2;
    holoRing.position.y = -0.75;
    scene.add(holoRing);

    // Upward Holographic Light Cylinder
    const cylGeom = new THREE.CylinderGeometry(1.05, 1.05, 0.45, 32, 1, true);
    const cylMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.18,
      side: THREE.DoubleSide
    });
    const holoCyl = new THREE.Mesh(cylGeom, cylMat);
    holoCyl.position.y = -0.52;
    scene.add(holoCyl);

    // Robot Lighting
    const rHemiLight = new THREE.HemisphereLight(0xffffff, 0x080f1e, 1.8);
    scene.add(rHemiLight);

    const rPointLight = new THREE.PointLight(0x38bdf8, 2.5, 5.0);
    rPointLight.position.set(0, -0.5, 0.5);
    scene.add(rPointLight);

    // Animation Loop
    function animateRobot(now) {
      requestAnimationFrame(animateRobot);
      const t = now * 0.001;

      // Floating bob
      robotGroup.position.y = Math.sin(t * 2.2) * 0.08;
      robotGroup.rotation.y = Math.sin(t * 1.1) * 0.18;
      robotGroup.rotation.z = Math.sin(t * 1.5) * 0.05;

      // Hands floating wave
      leftHand.position.y = -0.18 + Math.sin(t * 2.5) * 0.04;
      rightHand.position.y = -0.18 + Math.cos(t * 2.5) * 0.04;

      // Hologram ring rotation
      holoRing.rotation.z = t * 1.2;

      renderer.render(scene, camera);
    }
    requestAnimationFrame(animateRobot);

    // Resize
    window.addEventListener('resize', function () {
      if (!canvas.parentElement) return;
      width = canvas.parentElement.clientWidth || 300;
      height = canvas.parentElement.clientHeight || 260;
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initWhenReady);
  } else {
    initWhenReady();
  }
})();
