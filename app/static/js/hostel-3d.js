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
    scene.fog = new THREE.FogExp2(0x050606, 0.012);

    const camera = new THREE.PerspectiveCamera(30, width / height, 0.1, 200);
    const baseCamPos = new THREE.Vector3(12.5, 8.2, 15.5);
    camera.position.copy(baseCamPos);
    camera.lookAt(0.6, 0.6, 0);

    const renderer = new THREE.WebGLRenderer({
      canvas: canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    renderer.setSize(width, height, false);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.35;

    // --- Procedural Architectural Textures ---
    // A. Classical Limestone / Ashlar Masonry
    function createStoneTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 512;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#cbd5e1'; // Warm ashlar limestone
      ctx.fillRect(0, 0, 512, 512);

      // Fine stone block grid
      ctx.strokeStyle = '#64748b';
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
          ctx.fillStyle = `rgba(255, 255, 255, ${0.05 + Math.random() * 0.08})`;
          ctx.fillRect(x + 1, y + 1, bW - 2, bH - 2);
        }
      }

      // Stone grain noise
      ctx.fillStyle = 'rgba(0, 0, 0, 0.04)';
      for (let i = 0; i < 4000; i++) {
        ctx.fillRect(Math.random() * 512, Math.random() * 512, 1.5, 1.5);
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(3, 3);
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
      tex.repeat.set(4, 4);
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

    // D. Main Entrance Architrave Sign ("HOSTELHIVE" with Hexagon Badge)
    function createHostelHiveSignTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 1024;
      cvs.height = 256;
      const ctx = cvs.getContext('2d');

      // Deep Midnight Black plaque background
      const grad = ctx.createLinearGradient(0, 0, 1024, 256);
      grad.addColorStop(0, '#050606');
      grad.addColorStop(0.5, '#0c0e0e');
      grad.addColorStop(1, '#050606');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 1024, 256);

      // Neon Lime Green & Frost White Framing Borders
      ctx.strokeStyle = '#c8ff00';
      ctx.lineWidth = 8;
      ctx.strokeRect(8, 8, 1008, 240);

      ctx.strokeStyle = 'rgba(245, 243, 239, 0.35)';
      ctx.lineWidth = 2;
      ctx.strokeRect(16, 16, 992, 224);

      // Hexagon Brand Icon
      ctx.save();
      ctx.translate(130, 128);
      ctx.fillStyle = '#050606';
      ctx.beginPath();
      for (let i = 0; i < 6; i++) {
        const angle = (Math.PI / 3) * i - Math.PI / 6;
        const x = Math.cos(angle) * 44;
        const y = Math.sin(angle) * 44;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#c8ff00';
      ctx.lineWidth = 4;
      ctx.stroke();

      // "H" in center of hexagon
      ctx.fillStyle = '#c8ff00';
      ctx.font = 'bold 44px "Plus Jakarta Sans", "Inter", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('H', 0, 2);
      ctx.restore();

      // Typography
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.font = '800 76px "Plus Jakarta Sans", "Inter", sans-serif';

      // "HOSTEL" in Frost White
      ctx.fillStyle = '#f5f3ef';
      ctx.fillText('HOSTEL', 210, 116);
      const hWidth = ctx.measureText('HOSTEL').width;

      // "HIVE" in Radiant Neon Lime Green with Glow
      ctx.fillStyle = '#c8ff00';
      ctx.shadowColor = '#c8ff00';
      ctx.shadowBlur = 22;
      ctx.fillText('HIVE', 210 + hWidth + 14, 116);
      ctx.shadowBlur = 0;

      // Subtitle
      ctx.font = '700 24px "Plus Jakarta Sans", "Inter", sans-serif';
      ctx.fillStyle = '#f5f3ef';
      ctx.fillText('INTELLIGENT CAMPUS LIVING', 214, 180);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    // E. Rooftop Glowing Campus Lettering Signboard
    function createRooftopMarqueeTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 1024;
      cvs.height = 160;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = 'rgba(5, 6, 6, 0.92)';
      ctx.fillRect(0, 0, 1024, 160);

      ctx.strokeStyle = '#c8ff00';
      ctx.lineWidth = 5;
      ctx.strokeRect(6, 6, 1012, 148);

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = '900 82px "Plus Jakarta Sans", "Inter", sans-serif';

      ctx.fillStyle = '#f5f3ef';
      ctx.fillText('HOSTEL', 400, 80);

      ctx.fillStyle = '#c8ff00';
      ctx.shadowColor = '#c8ff00';
      ctx.shadowBlur = 24;
      ctx.fillText('HIVE', 660, 80);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    // --- Materials ---
    const stoneTex = createStoneTexture();
    const roofTex = createRoofTexture();

    const stoneMat = new THREE.MeshStandardMaterial({
      map: stoneTex,
      roughness: 0.72,
      metalness: 0.1,
      color: 0xf1f5f9
    });

    const trimWhiteMat = new THREE.MeshStandardMaterial({
      color: 0xf8fafc,
      roughness: 0.45,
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

    const copperDomeMat = new THREE.MeshStandardMaterial({
      color: 0xc8ff00,
      roughness: 0.35,
      metalness: 0.65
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

    const alertWindowMat = new THREE.MeshStandardMaterial({
      map: createWindowTexture(true),
      emissive: 0x06b6d4, // Cyan alert pulse
      emissiveIntensity: 2.2,
      roughness: 0.2
    });

    // --- Helper 1: Procedural Airtight Hip Roof Generator ---
    function createHipRoofGeometry(w1, d1, y1, w2, d2, y2) {
      const geom = new THREE.BufferGeometry();
      const c0 = [-w1/2, y1,  d1/2];
      const c1 = [ w1/2, y1,  d1/2];
      const c2 = [ w1/2, y1, -d1/2];
      const c3 = [-w1/2, y1, -d1/2];
      const r0 = [-w2/2, y2,  d2/2];
      const r1 = [ w2/2, y2,  d2/2];
      const r2 = [ w2/2, y2, -d2/2];
      const r3 = [-w2/2, y2, -d2/2];

      const positions = [
        // Front Trapezoid
        ...c0, ...c1, ...r1,   ...c0, ...r1, ...r0,
        // Right Trapezoid
        ...c1, ...c2, ...r2,   ...c1, ...r2, ...r1,
        // Back Trapezoid
        ...c2, ...c3, ...r3,   ...c2, ...r3, ...r2,
        // Left Trapezoid
        ...c3, ...c0, ...r0,   ...c3, ...r0, ...r3,
        // Top Ridge Rectangle
        ...r0, ...r1, ...r2,   ...r0, ...r2, ...r3
      ];

      geom.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geom.computeVertexNormals();

      const uvs = [];
      for (let i = 0; i < positions.length; i += 3) {
        uvs.push((positions[i] + w1) * 0.35, (positions[i + 1] + positions[i + 2]) * 0.35);
      }
      geom.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
      return geom;
    }

    // --- Helper 2: Classical Triangular Gable Pediment Generator ---
    function createPedimentGeometry(w, h, depth) {
      const shape = new THREE.Shape();
      shape.moveTo(-w / 2, 0);
      shape.lineTo(w / 2, 0);
      shape.lineTo(0, h);
      shape.closePath();

      const extrudeSettings = {
        depth: depth,
        bevelEnabled: true,
        bevelSegments: 2,
        steps: 1,
        bevelSize: 0.05,
        bevelThickness: 0.05
      };
      return new THREE.ExtrudeGeometry(shape, extrudeSettings);
    }

    // --- Master Building Group ---
    const buildingGroup = new THREE.Group();
    scene.add(buildingGroup);

    // =========================================================================
    // 1. Foundation Plinth & Entrance Courtyard Steps
    // =========================================================================
    // Main Foundation Plinth
    const plinthGeom = new THREE.BoxGeometry(15.4, 0.45, 6.6);
    const plinthMat = new THREE.MeshStandardMaterial({
      color: 0x1e293b,
      roughness: 0.7,
      metalness: 0.2
    });
    const plinth = new THREE.Mesh(plinthGeom, plinthMat);
    plinth.position.y = 0.22;
    plinth.castShadow = true;
    plinth.receiveShadow = true;
    buildingGroup.add(plinth);

    // Molded Plinth Base Rim
    const rimGeom = new THREE.BoxGeometry(15.8, 0.12, 7.0);
    const rim = new THREE.Mesh(rimGeom, trimWhiteMat);
    rim.position.y = 0.48;
    rim.castShadow = true;
    buildingGroup.add(rim);

    // Entrance Terrace projecting forward
    const terrace = new THREE.Mesh(new THREE.BoxGeometry(5.4, 0.45, 2.2), plinthMat);
    terrace.position.set(0, 0.22, 4.4);
    terrace.receiveShadow = true;
    buildingGroup.add(terrace);

    const terraceRim = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.12, 2.4), trimWhiteMat);
    terraceRim.position.set(0, 0.48, 4.4);
    buildingGroup.add(terraceRim);

    // 5 Cascading Front Entrance Steps
    for (let s = 0; s < 5; s++) {
      const step = new THREE.Mesh(new THREE.BoxGeometry(3.6 + s * 0.25, 0.1, 0.3), trimWhiteMat);
      step.position.set(0, 0.44 - (s * 0.08), 5.4 + s * 0.26);
      step.receiveShadow = true;
      buildingGroup.add(step);
    }

    // Step Balustrades flanking the entrance steps
    [-2.1, 2.1].forEach(bx => {
      const balustrade = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.65, 1.8), trimWhiteMat);
      balustrade.position.set(bx, 0.6, 5.8);
      balustrade.castShadow = true;
      buildingGroup.add(balustrade);

      // Bronze Streetlamps with glowing warm globe
      const lampPole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.06, 1.2, 8), darkAccentMat);
      lampPole.position.set(bx, 1.5, 6.2);
      buildingGroup.add(lampPole);

      const lampGlobe = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 12), new THREE.MeshBasicMaterial({ color: 0xfef08a }));
      lampGlobe.position.set(bx, 2.15, 6.2);
      buildingGroup.add(lampGlobe);

      const lampLight = new THREE.PointLight(0xf59e0b, 1.8, 6.0);
      lampLight.position.set(bx, 2.2, 6.2);
      buildingGroup.add(lampLight);
    });

    // =========================================================================
    // 2. Central Administration Block & Grand Entrance
    // =========================================================================
    // Central Main Block Core (Width: 5.4, Height: 4.5, Depth: 4.8)
    const centralCoreGeom = new THREE.BoxGeometry(5.4, 4.5, 4.8);
    const centralCore = new THREE.Mesh(centralCoreGeom, stoneMat);
    centralCore.position.set(0, 2.7, 0);
    centralCore.castShadow = true;
    centralCore.receiveShadow = true;
    buildingGroup.add(centralCore);

    // Grand Arched Entrance Portico
    const porticoEntablature = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.35, 1.4), trimWhiteMat);
    porticoEntablature.position.set(0, 2.35, 3.1);
    porticoEntablature.castShadow = true;
    buildingGroup.add(porticoEntablature);

    // Main Entrance Frieze Signboard ("HOSTELHIVE" with Hexagon Badge)
    const signTex = createHostelHiveSignTexture();
    const signMat = new THREE.MeshStandardMaterial({
      map: signTex,
      emissive: 0xc8ff00,
      emissiveMap: signTex,
      emissiveIntensity: 0.95,
      roughness: 0.2,
      metalness: 0.4
    });
    const entranceSign = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.54, 0.08), signMat);
    entranceSign.position.set(0, 2.4, 3.82);
    entranceSign.castShadow = true;
    buildingGroup.add(entranceSign);

    // Dedicated Neon Lime Accent Spotlight for the HostelHive sign
    const signSpotlight = new THREE.PointLight(0xc8ff00, 2.8, 6.0, 1.6);
    signSpotlight.position.set(0, 2.7, 4.3);
    buildingGroup.add(signSpotlight);

    // 4 Classical Fluted Columns
    [-1.25, -0.42, 0.42, 1.25].forEach(cx => {
      // Column Base
      const colBase = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.12, 0.32), trimWhiteMat);
      colBase.position.set(cx, 0.54, 3.6);
      buildingGroup.add(colBase);

      // Fluted Shaft
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 1.7, 16), trimWhiteMat);
      col.position.set(cx, 1.45, 3.6);
      col.castShadow = true;
      buildingGroup.add(col);

      // Capital
      const colCap = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.1, 0.3), trimWhiteMat);
      colCap.position.set(cx, 2.32, 3.6);
      buildingGroup.add(colCap);
    });

    // Recessed Entrance Portal (Double Mahogany Glass Doors)
    const doorFrame = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.8, 0.1), darkAccentMat);
    doorFrame.position.set(0, 1.4, 2.45);
    buildingGroup.add(doorFrame);

    const doorGlass = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.5, 0.08), goldLitMat);
    doorGlass.position.set(0, 1.4, 2.47);
    buildingGroup.add(doorGlass);

    // Warm Interior Lobby Glow
    const lobbyLight = new THREE.PointLight(0xf59e0b, 2.6, 7.0, 1.6);
    lobbyLight.position.set(0, 1.6, 2.6);
    buildingGroup.add(lobbyLight);

    // Portico Rooftop Balustrade (2nd Floor Balcony)
    const porticoBalustrade = new THREE.Mesh(new THREE.BoxGeometry(3.1, 0.35, 0.06), trimWhiteMat);
    porticoBalustrade.position.set(0, 2.7, 3.75);
    buildingGroup.add(porticoBalustrade);

    // Floor Horizontal String Courses (Dividing Floors 1, 2, 3, 4)
    [1.6, 2.7, 3.8].forEach(fy => {
      const stringCourse = new THREE.Mesh(new THREE.BoxGeometry(5.5, 0.08, 4.9), trimWhiteMat);
      stringCourse.position.set(0, fy, 0);
      buildingGroup.add(stringCourse);
    });

    // Central Roof Eaves Molding
    const eavesOverhang = new THREE.Mesh(new THREE.BoxGeometry(5.8, 0.22, 5.2), trimWhiteMat);
    eavesOverhang.position.set(0, 4.95, 0);
    eavesOverhang.castShadow = true;
    buildingGroup.add(eavesOverhang);

    // Central Grand Hip Roof (Airtight procedural geometry)
    const centralRoofGeom = createHipRoofGeometry(5.8, 5.2, 5.06, 2.4, 0.8, 6.4);
    const centralRoof = new THREE.Mesh(centralRoofGeom, roofSlateMat);
    centralRoof.castShadow = true;
    buildingGroup.add(centralRoof);

    // Classical Triangular Pediment Gable on Front Facade
    const pedimentGeom = createPedimentGeometry(3.4, 1.15, 0.35);
    const pediment = new THREE.Mesh(pedimentGeom, trimWhiteMat);
    pediment.position.set(0, 4.95, 2.42);
    pediment.castShadow = true;
    buildingGroup.add(pediment);

    // Brass Clock Medallion in Pediment Tympanum
    const clockBezel = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.08, 24), darkAccentMat);
    clockBezel.rotation.x = Math.PI / 2;
    clockBezel.position.set(0, 5.4, 2.8);
    buildingGroup.add(clockBezel);

    const clockFace = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.1, 24), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    clockFace.rotation.x = Math.PI / 2;
    clockFace.position.set(0, 5.4, 2.82);
    buildingGroup.add(clockFace);

    // Rooftop Cupola / Bell Tower & Illuminated Beacon
    const cupolaBase = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.4, 1.2), trimWhiteMat);
    cupolaBase.position.set(0, 6.45, 0);
    buildingGroup.add(cupolaBase);

    const cupolaLantern = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.65, 0.9, 8), trimWhiteMat);
    cupolaLantern.position.set(0, 7.05, 0);
    buildingGroup.add(cupolaLantern);

    const cupolaDome = new THREE.Mesh(new THREE.SphereGeometry(0.58, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), copperDomeMat);
    cupolaDome.position.set(0, 7.5, 0);
    buildingGroup.add(cupolaDome);

    // Campus Beacon Spire & Cyan Beacon Light
    const spire = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.06, 0.7, 8), darkAccentMat);
    spire.position.set(0, 7.9, 0);
    buildingGroup.add(spire);

    const beaconGlobe = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 12), new THREE.MeshBasicMaterial({ color: 0xc8ff00 }));
    beaconGlobe.position.set(0, 8.28, 0);
    buildingGroup.add(beaconGlobe);

    const beaconLight = new THREE.PointLight(0xc8ff00, 2.2, 10.0);
    beaconLight.position.set(0, 8.3, 0);
    buildingGroup.add(beaconLight);

    // Rooftop Illuminated Campus Lettering Signboard ("HOSTELHIVE")
    const marqueeTex = createRooftopMarqueeTexture();
    const marqueeMat = new THREE.MeshStandardMaterial({
      map: marqueeTex,
      emissive: 0xc8ff00,
      emissiveMap: marqueeTex,
      emissiveIntensity: 1.05,
      roughness: 0.2,
      transparent: true,
      opacity: 0.96
    });
    const rooftopMarquee = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.65, 0.08), marqueeMat);
    rooftopMarquee.position.set(0, 6.75, 1.25);
    buildingGroup.add(rooftopMarquee);

    const marqueeBack = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.65, 0.08), marqueeMat);
    marqueeBack.rotation.y = Math.PI;
    marqueeBack.position.set(0, 6.75, 1.15);
    buildingGroup.add(marqueeBack);

    // =========================================================================
    // 3. Lateral Residence Wings (East Wing & West Wing)
    // =========================================================================
    function createResidenceWing(posX, isEastWing) {
      const wing = new THREE.Group();
      wing.position.set(posX, 2.35, 0);

      // Wing Core (Width: 4.8, Height: 3.8, Depth: 4.2)
      const wingCore = new THREE.Mesh(new THREE.BoxGeometry(4.8, 3.8, 4.2), stoneMat);
      wingCore.castShadow = true;
      wingCore.receiveShadow = true;
      wing.add(wingCore);

      // Wing String Courses
      [0.6, 1.7].forEach(wy => {
        const wBand = new THREE.Mesh(new THREE.BoxGeometry(4.9, 0.08, 4.3), trimWhiteMat);
        wBand.position.y = wy - 1.9;
        wing.add(wBand);
      });

      // Wing Roof Eaves Molding
      const wEaves = new THREE.Mesh(new THREE.BoxGeometry(5.2, 0.2, 4.5), trimWhiteMat);
      wEaves.position.y = 1.95;
      wEaves.castShadow = true;
      wing.add(wEaves);

      // Airtight Wing Hip Roof
      const wRoofGeom = createHipRoofGeometry(5.2, 4.5, 2.05, 2.2, 0.7, 3.2);
      const wRoof = new THREE.Mesh(wRoofGeom, roofSlateMat);
      wRoof.castShadow = true;
      wing.add(wRoof);

      // Corner Quoin Blocks on Exterior Corners
      const outerX = isEastWing ? 2.4 : -2.4;
      [2.1, -2.1].forEach(qz => {
        for (let q = 0; q < 11; q++) {
          const qW = (q % 2 === 0) ? 0.28 : 0.18;
          const quoin = new THREE.Mesh(new THREE.BoxGeometry(qW, 0.26, qW), trimWhiteMat);
          quoin.position.set(outerX - (isEastWing ? 0.1 : -0.1), -1.7 + q * 0.35, qz - (qz > 0 ? 0.1 : -0.1));
          wing.add(quoin);
        }
      });

      buildingGroup.add(wing);
    }

    createResidenceWing(-4.9, false); // West / Tunga & Bhadra Wing
    createResidenceWing(4.9, true);   // East / Krishna & Sharavathi Wing

    // Quoins on Central Block Outer Corners
    [-2.7, 2.7].forEach(cx => {
      [2.4, -2.4].forEach(cz => {
        for (let q = 0; q < 13; q++) {
          const qW = (q % 2 === 0) ? 0.26 : 0.16;
          const quoin = new THREE.Mesh(new THREE.BoxGeometry(qW, 0.28, qW), trimWhiteMat);
          quoin.position.set(cx - (cx > 0 ? 0.1 : -0.1), 0.7 + q * 0.35, cz - (cz > 0 ? 0.1 : -0.1));
          buildingGroup.add(quoin);
        }
      });
    });

    // =========================================================================
    // 4. Detailed Resident Windows & Student Balconies
    // =========================================================================
    const windowMeshList = [];
    let room302Mesh = null;

    // Helper: Build a realistic collegiate window with stone casing, sill & pediment
    function addArchitecturalWindow(wx, wy, wz, isRoom302) {
      const curMat = isRoom302 ? alertWindowMat : (Math.random() > 0.2 ? goldLitMat : darkWindowMat);

      // 1. White Stone Outer Architrave Frame
      const casing = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.98, 0.05), trimWhiteMat);
      casing.position.set(wx, wy, wz);
      buildingGroup.add(casing);

      // 2. Projecting Stone Sill
      const sill = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.08, 0.16), trimWhiteMat);
      sill.position.set(wx, wy - 0.48, wz + 0.05);
      sill.castShadow = true;
      buildingGroup.add(sill);

      // 3. Upper Pediment Head Molding
      const head = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.08, 0.12), trimWhiteMat);
      head.position.set(wx, wy + 0.48, wz + 0.04);
      head.castShadow = true;
      buildingGroup.add(head);

      // 4. Glass Window Pane
      const win = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.82, 0.02), curMat);
      win.position.set(wx, wy, wz + 0.03);
      buildingGroup.add(win);

      // 5. Cantilevered Student Balcony for Upper Floors
      if (wy > 2.0) {
        const balSlab = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.08, 0.45), trimWhiteMat);
        balSlab.position.set(wx, wy - 0.52, wz + 0.22);
        balSlab.castShadow = true;
        buildingGroup.add(balSlab);

        const balRailing = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.32, 0.04), trimWhiteMat);
        balRailing.position.set(wx, wy - 0.32, wz + 0.42);
        buildingGroup.add(balRailing);
      }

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
    }

    // A. Central Block Windows (Floors 2, 3, 4 flanking entrance)
    for (let f = 1; f < 4; f++) {
      const fy = 1.35 + (f - 1) * 1.15;
      [-1.8, 1.8].forEach(cx => {
        addArchitecturalWindow(cx, fy, 2.42, false);
      });
    }

    // B. West Wing Windows (3 Floors x 3 Columns = 9 Student Rooms)
    for (let f = 0; f < 3; f++) {
      const fy = 1.1 + f * 1.1;
      [-6.2, -4.9, -3.6].forEach(wx => {
        addArchitecturalWindow(wx, fy, 2.12, false);
      });
    }

    // C. East Wing Windows (3 Floors x 3 Columns = 9 Student Rooms, including Room 302!)
    for (let f = 0; f < 3; f++) {
      const fy = 1.1 + f * 1.1;
      [3.6, 4.9, 6.2].forEach((wx, colIdx) => {
        const isRoom302 = (f === 2 && colIdx === 2); // Floor 3, Outer Column = Room 302!
        addArchitecturalWindow(wx, fy, 2.12, isRoom302);
      });
    }

    // Roof Dormer Windows on Central Roof
    [-1.2, 0, 1.2].forEach(dx => {
      const dormer = new THREE.Group();
      dormer.position.set(dx, 5.35, 1.85);

      const dHouse = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.6, 0.6), trimWhiteMat);
      dormer.add(dHouse);

      const dRoofGeom = createHipRoofGeometry(0.58, 0.68, 0.3, 0.2, 0.2, 0.65);
      const dRoof = new THREE.Mesh(dRoofGeom, roofSlateMat);
      dormer.add(dRoof);

      const dWin = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.44, 0.04), goldLitMat);
      dWin.position.set(0, 0, 0.32);
      dormer.add(dWin);

      buildingGroup.add(dormer);
    });

    // =========================================================================
    // 5. Undulating Starry Glowing Particle Floor (Wide Horizon)
    // =========================================================================
    const particleCount = 2400;
    const particlePositions = new Float32Array(particleCount * 3);
    const particleColors = new Float32Array(particleCount * 3);
    const particleBaseY = new Float32Array(particleCount);

    const cLime = new THREE.Color(0xc8ff00);
    const cSoftLime = new THREE.Color(0xa3e635);
    const cFrostWhite = new THREE.Color(0xf5f3ef);

    let pIdx = 0;
    const gridRadius = 32.0;

    for (let i = 0; i < particleCount; i++) {
      const r = Math.sqrt(Math.random()) * gridRadius + 4.5;
      const theta = Math.random() * Math.PI * 2;

      const px = Math.cos(theta) * r;
      const pz = Math.sin(theta) * r;
      const py = -0.3 + (Math.random() - 0.5) * 0.35;

      particlePositions[pIdx * 3] = px;
      particlePositions[pIdx * 3 + 1] = py;
      particlePositions[pIdx * 3 + 2] = pz;
      particleBaseY[pIdx] = py;

      const t = Math.random();
      const pColor = t > 0.5 ? cLime : (t > 0.2 ? cSoftLime : cFrostWhite);
      particleColors[pIdx * 3] = pColor.r;
      particleColors[pIdx * 3 + 1] = pColor.g;
      particleColors[pIdx * 3 + 2] = pColor.b;

      pIdx++;
    }

    const particleGeom = new THREE.BufferGeometry();
    particleGeom.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
    particleGeom.setAttribute('color', new THREE.BufferAttribute(particleColors, 3));

    const particleMat = new THREE.PointsMaterial({
      size: 0.12,
      vertexColors: true,
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending
    });

    const particleSystem = new THREE.Points(particleGeom, particleMat);
    scene.add(particleSystem);

    // =========================================================================
    // 6. Balanced Lighting Environment
    // =========================================================================
    const hemiLight = new THREE.HemisphereLight(0xf5f3ef, 0x050606, 1.4);
    scene.add(hemiLight);

    const sunLight = new THREE.DirectionalLight(0xfffdf5, 3.4);
    sunLight.position.set(16, 20, 18);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 2048;
    sunLight.shadow.mapSize.height = 2048;
    sunLight.shadow.camera.near = 1.0;
    sunLight.shadow.camera.far = 60;
    sunLight.shadow.camera.left = -16;
    sunLight.shadow.camera.right = 16;
    sunLight.shadow.camera.top = 16;
    sunLight.shadow.camera.bottom = -16;
    sunLight.shadow.bias = -0.0003;
    scene.add(sunLight);

    const limeRimLight = new THREE.DirectionalLight(0xc8ff00, 2.0);
    limeRimLight.position.set(-18, 12, -14);
    scene.add(limeRimLight);

    // =========================================================================
    // 7. Mouse Orbit, Parallax & Scroll Controls
    // =========================================================================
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
        mouseParallaxX = nx * 0.18;
        mouseParallaxY = -ny * 0.10;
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

    // Resize Handler with Exact Aspect Ratio Management
    function updateDimensions(newWidth, newHeight) {
      if (newWidth <= 0 || newHeight <= 0) return;
      width = newWidth;
      height = newHeight;
      camera.aspect = width / height;

      if (width < 768) {
        camera.fov = 40;
        baseCamPos.set(14.0, 9.8, 18.0);
        buildingGroup.position.set(0, -0.3, 0);
        camera.lookAt(0, 0.6, 0);
      } else if (width < 1200) {
        camera.fov = 34;
        baseCamPos.set(13.2, 8.8, 16.5);
        buildingGroup.position.set(0.5, 0.1, 0);
        camera.lookAt(0.5, 0.6, 0);
      } else {
        camera.fov = 30;
        baseCamPos.set(12.5, 8.2, 15.5);
        buildingGroup.position.set(0.85, 0.15, 0);
        camera.lookAt(0.6, 0.6, 0);
      }
      camera.updateProjectionMatrix();
      renderer.setSize(width, height, false);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    }

    if (window.ResizeObserver && stage) {
      const ro = new ResizeObserver(entries => {
        for (const entry of entries) {
          const cr = entry.contentRect;
          if (cr.width > 0 && cr.height > 0) {
            updateDimensions(cr.width, cr.height);
          }
        }
      });
      ro.observe(stage);
    }
    window.addEventListener('resize', () => {
      if (stage && stage.clientWidth > 0 && stage.clientHeight > 0) {
        updateDimensions(stage.clientWidth, stage.clientHeight);
      } else {
        updateDimensions(window.innerWidth, 850);
      }
    });
    updateDimensions(width, height);

    // 3D Room 302 Screen Tracker for HTML Speech Bubble
    const room302Callout = document.getElementById('hhRoom302Callout');
    const tempVec = new THREE.Vector3();

    function updateRoom302Callout() {
      if (!room302Callout || !room302Mesh) return;
      room302Mesh.getWorldPosition(tempVec);
      tempVec.y += 0.35;
      tempVec.project(camera);

      if (tempVec.z < 1 && scrollProgress < 0.65) {
        const x = (tempVec.x * 0.5 + 0.5) * width;
        const y = (-(tempVec.y * 0.5) + 0.5) * height;
        room302Callout.style.transform = `translate(${x}px, ${y}px)`;
        room302Callout.style.display = 'block';
        const opacityVal = scrollProgress > 0.3 ? Math.max(0, 1 - (scrollProgress - 0.3) * 3.0) : 1;
        room302Callout.style.opacity = String(opacityVal);
      } else {
        room302Callout.style.display = 'none';
      }
    }

    // --- 8. Master Animation Loop ---
    let lastTime = performance.now();

    function renderLoop(now) {
      requestAnimationFrame(renderLoop);

      const timeSec = now * 0.001;
      const dt = Math.min((now - lastTime) / 1000, 0.1);
      lastTime = now;

      // Inertial rotation damping + ambient mouse parallax
      currentRotY += (targetRotY + mouseParallaxX - currentRotY) * 0.05;
      currentRotX += (targetRotX + mouseParallaxY - currentRotX) * 0.05;
      currentZoom += (targetZoom - currentZoom) * 0.06;

      // =======================================================================
      // Continuous Multi-Stage Scroll Choreography across all page sections
      // =======================================================================
      let targetCamX = baseCamPos.x;
      let targetCamY = baseCamPos.y;
      let targetCamZ = baseCamPos.z;
      let targetLookX = (width < 768 ? 0.0 : 0.6);
      let targetLookY = 0.6;
      let targetBuildingX = (width < 768 ? 0.0 : 0.85);
      let targetBuildingY = (width < 768 ? -0.3 : 0.15);
      let scrollRotY = 0.0;

      if (scrollProgress <= 0.22) {
        // --- Stage 1: Hero Section (0.0 to 0.22) ---
        // Balanced 3/4 view framed behind the student preview frame
        const p = scrollProgress / 0.22;
        targetCamX = THREE.MathUtils.lerp(baseCamPos.x, baseCamPos.x * 0.92, p);
        targetCamY = THREE.MathUtils.lerp(baseCamPos.y, baseCamPos.y + 0.4, p);
        targetCamZ = THREE.MathUtils.lerp(baseCamPos.z, baseCamPos.z + 0.8, p);
      } else if (scrollProgress <= 0.52) {
        // --- Stage 2: Four Independent Portals (0.22 to 0.52) ---
        // Camera broadens & centers, revealing the grand arched colonnade between the 4 portal cards
        const p = (scrollProgress - 0.22) / 0.30;
        targetCamX = THREE.MathUtils.lerp(baseCamPos.x * 0.92, 5.0, p);
        targetCamY = THREE.MathUtils.lerp(baseCamPos.y + 0.4, 9.2, p);
        targetCamZ = THREE.MathUtils.lerp(baseCamPos.z + 0.8, 17.5, p);
        targetBuildingX = THREE.MathUtils.lerp(0.85, 0.0, p);
        targetBuildingY = THREE.MathUtils.lerp(0.15, -0.2, p);
        targetLookX = THREE.MathUtils.lerp(0.6, 0.0, p);
        scrollRotY = p * 0.28;
      } else if (scrollProgress <= 0.78) {
        // --- Stage 3: The Four Hostel Houses (0.52 to 0.78) ---
        // Orbits across residential wings (Krishna, Tunga, Bhadra, Sharavathi) & balconies
        const p = (scrollProgress - 0.52) / 0.26;
        targetCamX = THREE.MathUtils.lerp(5.0, 13.5, p);
        targetCamY = THREE.MathUtils.lerp(9.2, 7.8, p);
        targetCamZ = THREE.MathUtils.lerp(17.5, 14.5, p);
        targetBuildingX = THREE.MathUtils.lerp(0.0, -0.5, p);
        targetBuildingY = THREE.MathUtils.lerp(-0.2, 0.05, p);
        targetLookX = THREE.MathUtils.lerp(0.0, -0.4, p);
        scrollRotY = 0.28 + p * 0.42;
      } else {
        // --- Stage 4: Nine Deep AI Capabilities & Footer (0.78 to 1.0) ---
        // Aerial collegiate overview looking down upon the campus quad & glowing beacon
        const p = (scrollProgress - 0.78) / 0.22;
        targetCamX = THREE.MathUtils.lerp(13.5, 4.0, p);
        targetCamY = THREE.MathUtils.lerp(7.8, 13.5, p);
        targetCamZ = THREE.MathUtils.lerp(14.5, 17.0, p);
        targetBuildingX = THREE.MathUtils.lerp(-0.5, 0.0, p);
        targetBuildingY = THREE.MathUtils.lerp(0.05, -0.4, p);
        targetLookX = THREE.MathUtils.lerp(-0.4, 0.0, p);
        targetLookY = THREE.MathUtils.lerp(0.6, 0.25, p);
        scrollRotY = 0.70 + p * 0.22;
      }

      // Smooth camera position interpolation
      const finalCamZ = targetCamZ * currentZoom;
      camera.position.x = THREE.MathUtils.lerp(camera.position.x, targetCamX, 0.05);
      camera.position.y = THREE.MathUtils.lerp(camera.position.y, targetCamY, 0.05);
      camera.position.z = THREE.MathUtils.lerp(camera.position.z, finalCamZ, 0.05);
      camera.lookAt(targetLookX, targetLookY, 0);

      // Smooth building placement & rotation
      buildingGroup.position.x = THREE.MathUtils.lerp(buildingGroup.position.x, targetBuildingX, 0.05);
      buildingGroup.position.y = THREE.MathUtils.lerp(buildingGroup.position.y, targetBuildingY + Math.sin(timeSec * 1.3) * 0.05, 0.05);

      buildingGroup.rotation.y = currentRotY + scrollRotY;
      buildingGroup.rotation.x = currentRotX;

      // Undulate Starry Particle Ground (Oceanic wave movement)
      const posAttr = particleGeom.attributes.position;
      const posArr = posAttr.array;
      // Pulse speed accelerates dynamically with AI intelligence layer
      const waveSpeed = 1.4 + scrollProgress * 0.6;
      for (let i = 0; i < particleCount; i++) {
        const px = posArr[i * 3];
        const pz = posArr[i * 3 + 2];
        const base = particleBaseY[i];
        posArr[i * 3 + 1] = base + Math.sin(px * 0.22 + timeSec * waveSpeed) * Math.cos(pz * 0.22 + timeSec * (waveSpeed * 0.8)) * 0.28;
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
      color: 0xf5f3ef,
      roughness: 0.15,
      metalness: 0.25
    });

    const darkVisorMat = new THREE.MeshStandardMaterial({
      color: 0x050606,
      roughness: 0.1,
      metalness: 0.95
    });

    const limeGlowMat = new THREE.MeshBasicMaterial({
      color: 0xc8ff00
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

    // 3. Glowing Happy Neon Lime Eyes (^ ^)
    function createHappyEye(x) {
      const eyeGeom = new THREE.TorusGeometry(0.1, 0.024, 8, 16, Math.PI);
      const eye = new THREE.Mesh(eyeGeom, limeGlowMat);
      eye.position.set(x, 0.68, 0.72);
      eye.rotation.z = Math.PI; // Inverted arch = smiling happy eye
      robotGroup.add(eye);
      return eye;
    }
    const leftEye = createHappyEye(-0.24);
    const rightEye = createHappyEye(0.24);

    // 4. Headphone Ear Pods with Neon Lime LED Rings
    [-0.72, 0.72].forEach((ex, i) => {
      const podGeom = new THREE.CylinderGeometry(0.22, 0.22, 0.14, 16);
      const pod = new THREE.Mesh(podGeom, darkVisorMat);
      pod.rotation.z = Math.PI / 2;
      pod.position.set(ex, 0.65, 0);
      robotGroup.add(pod);

      const ringGeom = new THREE.TorusGeometry(0.2, 0.02, 8, 24);
      const ring = new THREE.Mesh(ringGeom, limeGlowMat);
      ring.rotation.y = Math.PI / 2;
      ring.position.set(ex + (i === 0 ? -0.07 : 0.07), 0.65, 0);
      robotGroup.add(ring);
    });

    // 5. Antenna on Top
    const antStem = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.22, 8), chromeMat);
    antStem.position.set(0, 1.42, 0);
    robotGroup.add(antStem);

    const antTip = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 12), limeGlowMat);
    antTip.position.set(0, 1.55, 0);
    robotGroup.add(antTip);

    // 6. Cute Capsule Torso
    const bodyGeom = new THREE.CylinderGeometry(0.42, 0.32, 0.7, 24);
    const body = new THREE.Mesh(bodyGeom, glossyWhiteMat);
    body.position.y = -0.15;
    robotGroup.add(body);

    // Neon Lime Chest Emblem (HostelHive Hexagon)
    const emblemGeom = new THREE.CylinderGeometry(0.12, 0.12, 0.04, 6);
    const emblem = new THREE.Mesh(emblemGeom, limeGlowMat);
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
    const holoRing = new THREE.Mesh(holoRingGeom, limeGlowMat);
    holoRing.rotation.x = Math.PI / 2;
    holoRing.position.y = -0.75;
    scene.add(holoRing);

    // Upward Holographic Light Cylinder
    const cylGeom = new THREE.CylinderGeometry(1.05, 1.05, 0.45, 32, 1, true);
    const cylMat = new THREE.MeshBasicMaterial({
      color: 0xc8ff00,
      transparent: true,
      opacity: 0.18,
      side: THREE.DoubleSide
    });
    const holoCyl = new THREE.Mesh(cylGeom, cylMat);
    holoCyl.position.y = -0.52;
    scene.add(holoCyl);

    // Robot Lighting
    const rHemiLight = new THREE.HemisphereLight(0xf5f3ef, 0x050606, 1.8);
    scene.add(rHemiLight);

    const rPointLight = new THREE.PointLight(0xc8ff00, 2.5, 5.0);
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
