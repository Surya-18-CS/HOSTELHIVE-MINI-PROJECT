/**
 * HostelHive AI — Exact Reference 3D Engine
 * -----------------------------------------------------------------------------
 * 1. Isometric Collegiate Hostel Building (Matching Reference Video Frame 00:00)
 *    - Classical-Modern Stone Facade with Quoins, Mouldings & Pediment
 *    - Mansard Slate Roof with Dormer Windows & Balconies
 *    - Arched Grand Entrance Portico & Clean Multi-Pane Architectural Windows
 *    - Matte Charcoal Courtyard Plinth & Subtle Perimeter Ring
 * 2. 3D Floating AI Robot Mascot ("HiveMate")
 *    - Glossy Frost White Body, Dark Visor & Neon Lime Eyes
 *    - Headphone Ear Pods with Lime Rings & Floating Gesturing Hands
 *    - Rotating Matte Pedestal Ring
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
    scene.fog = new THREE.FogExp2(0x050606, 0.014);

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
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, window.innerWidth <= 767 ? 1.15 : 1.5));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;

    // --- Procedural Architectural Textures ---
    // A. Warm Architectural Limestone / Travertine Ashlar Masonry
    function createStoneTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 512;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#cfc7b9'; // Classic warm architectural limestone
      ctx.fillRect(0, 0, 512, 512);

      // Fine stone block mortar grid
      ctx.strokeStyle = '#8b8378';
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

          // Subtle natural travertine block variation
          ctx.fillStyle = `rgba(255, 250, 240, ${0.04 + Math.random() * 0.08})`;
          ctx.fillRect(x + 1, y + 1, bW - 2, bH - 2);
        }
      }

      // Subtle stone grain
      ctx.fillStyle = 'rgba(20, 18, 15, 0.045)';
      for (let i = 0; i < 4000; i++) {
        ctx.fillRect(Math.random() * 512, Math.random() * 512, 1.5, 1.5);
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(3, 3);
      return tex;
    }

    // B. Deep Charcoal Architectural Slate Roof Shingles Texture
    function createRoofTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 256;
      cvs.height = 256;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#1b1e23'; // Architectural anthracite slate
      ctx.fillRect(0, 0, 256, 256);

      ctx.strokeStyle = '#0e1013';
      ctx.lineWidth = 1;
      for (let y = 0; y < 256; y += 16) {
        const off = (y % 32 === 0) ? 0 : 16;
        for (let x = -off; x < 256 + 32; x += 32) {
          ctx.strokeRect(x, y, 32, 16);
          ctx.fillStyle = Math.random() > 0.5 ? '#252930' : '#1b1e23';
          ctx.fillRect(x + 1, y + 1, 30, 14);
        }
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(4, 4);
      return tex;
    }

    // C. Architectural Multi-Pane Window (Cozy Warm Tungsten Glow / Dark Glass)
    function createWindowTexture(isLit) {
      const cvs = document.createElement('canvas');
      cvs.width = 128;
      cvs.height = 180;
      const ctx = cvs.getContext('2d');

      // Crisp Frost White Stone Architrave
      ctx.fillStyle = '#f5f3ef';
      ctx.fillRect(0, 0, 128, 180);

      // Outer Dark Bronze Frame
      ctx.fillStyle = '#2c2925';
      ctx.fillRect(8, 8, 112, 164);

      if (isLit) {
        // Warm inviting interior room lighting
        const grad = ctx.createLinearGradient(0, 0, 0, 180);
        grad.addColorStop(0, '#fff2cc');
        grad.addColorStop(0.6, '#f0c475');
        grad.addColorStop(1, '#b8833e');
        ctx.fillStyle = grad;
        ctx.fillRect(14, 14, 100, 152);

        // Soft interior curtains
        ctx.fillStyle = 'rgba(245, 243, 239, 0.35)';
        ctx.fillRect(14, 14, 20, 152);
        ctx.fillRect(94, 14, 20, 152);
      } else {
        // Dark reflective glass
        ctx.fillStyle = '#121518';
        ctx.fillRect(14, 14, 100, 152);
      }

      // Crisp Mullions (6-Pane Window)
      ctx.fillStyle = '#e5e0d5';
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

      // "HIVE" in Crisp Matte Neon Lime
      ctx.fillStyle = '#c8ff00';
      ctx.fillText('HIVE', 210 + hWidth + 14, 116);

      // Subtitle
      ctx.font = '700 24px "Plus Jakarta Sans", "Inter", sans-serif';
      ctx.fillStyle = '#f5f3ef';
      ctx.fillText('INTELLIGENT CAMPUS LIVING', 214, 180);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    // E. Rooftop Clean Architectural Campus Lettering Plaque ("HOSTELHIVE")
    function createRooftopMarqueeTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 1024;
      cvs.height = 160;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#0e1012';
      ctx.fillRect(0, 0, 1024, 160);

      ctx.strokeStyle = 'rgba(245, 243, 239, 0.35)';
      ctx.lineWidth = 4;
      ctx.strokeRect(6, 6, 1012, 148);

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = '900 82px "Plus Jakarta Sans", "Inter", sans-serif';

      ctx.fillStyle = '#f5f3ef';
      ctx.fillText('HOSTEL', 400, 80);

      ctx.fillStyle = '#c8ff00';
      ctx.fillText('HIVE', 660, 80);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    // F. Under-Roof Architectural Frieze Plaque ("MANSION HOSTEL")
    function createMansionHostelFriezeTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 1024;
      cvs.height = 144;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#0e1012';
      ctx.fillRect(0, 0, 1024, 144);

      ctx.strokeStyle = 'rgba(245, 243, 239, 0.4)';
      ctx.lineWidth = 4;
      ctx.strokeRect(6, 6, 1012, 132);

      ctx.strokeStyle = 'rgba(200, 255, 0, 0.65)';
      ctx.lineWidth = 2;
      ctx.strokeRect(14, 14, 996, 116);

      const label = 'M A N S I O N   H O S T E L';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = '800 54px "Plus Jakarta Sans", "Inter", sans-serif';
      ctx.fillStyle = '#f5f3ef';
      ctx.fillText(label, 512, 74, 950);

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
      metalness: 0.08,
      color: 0xe2dbd0
    });

    const trimWhiteMat = new THREE.MeshStandardMaterial({
      color: 0xf5f3ef,
      roughness: 0.48,
      metalness: 0.1
    });

    const roofSlateMat = new THREE.MeshStandardMaterial({
      map: roofTex,
      roughness: 0.65,
      metalness: 0.25,
      color: 0x525860
    });

    const darkAccentMat = new THREE.MeshStandardMaterial({
      color: 0x1e1d1b,
      roughness: 0.4,
      metalness: 0.7
    });

    const copperDomeMat = new THREE.MeshStandardMaterial({
      color: 0xb09668,
      roughness: 0.34,
      metalness: 0.72
    });

    const goldLitMat = new THREE.MeshStandardMaterial({
      map: createWindowTexture(true),
      roughness: 0.25,
      metalness: 0.15
    });

    const darkWindowMat = new THREE.MeshStandardMaterial({
      map: createWindowTexture(false),
      roughness: 0.2,
      metalness: 0.65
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
      color: 0x22252a,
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

      // Simple Architectural Bronze Streetlamp Post
      const lampPole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.06, 1.2, 8), darkAccentMat);
      lampPole.position.set(bx, 1.5, 6.2);
      buildingGroup.add(lampPole);

      const lampGlobe = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 12), trimWhiteMat);
      lampGlobe.position.set(bx, 2.15, 6.2);
      buildingGroup.add(lampGlobe);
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

    // Main Entrance Frieze Signboard ("HOSTELHIVE" with Hexagon Badge — Matte, No Glow)
    const signTex = createHostelHiveSignTexture();
    const signMat = new THREE.MeshStandardMaterial({
      map: signTex,
      roughness: 0.45,
      metalness: 0.15
    });
    const entranceSign = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.54, 0.08), signMat);
    entranceSign.position.set(0, 2.4, 3.82);
    entranceSign.castShadow = true;
    buildingGroup.add(entranceSign);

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

    const doorGlass = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.5, 0.08), darkWindowMat);
    doorGlass.position.set(0, 1.4, 2.47);
    buildingGroup.add(doorGlass);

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

    // Under-Roof Architectural Frieze Plaque ("MANSION HOSTEL" — Down the Roof Eaves)
    const mansionTex = createMansionHostelFriezeTexture();
    const mansionMat = new THREE.MeshStandardMaterial({
      map: mansionTex,
      roughness: 0.48,
      metalness: 0.12
    });
    const mansionSign = new THREE.Mesh(new THREE.BoxGeometry(3.8, 0.48, 0.14), mansionMat);
    mansionSign.position.set(0, 4.55, 2.47);
    mansionSign.castShadow = true;
    buildingGroup.add(mansionSign);

    // College Emblem Medallion Below "MANSION HOSTEL" (/static/img/jnnce_logo.png)
    function createCollegeLogoTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 512;
      const ctx = cvs.getContext('2d');
      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;

      function drawCrest(loadedImg) {
        ctx.clearRect(0, 0, 512, 512);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(256, 256, 246, 0, Math.PI * 2);
        ctx.fill();

        if (loadedImg) {
          ctx.save();
          ctx.beginPath();
          ctx.arc(256, 256, 238, 0, Math.PI * 2);
          ctx.clip();
          ctx.drawImage(loadedImg, 18, 18, 476, 476);
          ctx.restore();
        }

        ctx.strokeStyle = '#0e1012';
        ctx.lineWidth = 10;
        ctx.beginPath();
        ctx.arc(256, 256, 246, 0, Math.PI * 2);
        ctx.stroke();
        tex.needsUpdate = true;
      }

      drawCrest(null);
      const img = new Image();
      img.onload = function () { drawCrest(img); };
      img.src = '/static/img/jnnce_logo.png';
      return tex;
    }

    const logoFrame = new THREE.Mesh(new THREE.CylinderGeometry(0.49, 0.51, 0.08, 32), darkAccentMat);
    logoFrame.rotation.x = Math.PI / 2;
    logoFrame.position.set(0, 3.32, 2.45);
    logoFrame.castShadow = true;
    buildingGroup.add(logoFrame);

    const logoTrim = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.09, 32), trimWhiteMat);
    logoTrim.rotation.x = Math.PI / 2;
    logoTrim.position.set(0, 3.32, 2.46);
    buildingGroup.add(logoTrim);

    const logoFaceMat = new THREE.MeshStandardMaterial({
      map: createCollegeLogoTexture(),
      roughness: 0.42,
      metalness: 0.08
    });
    const logoFace = new THREE.Mesh(new THREE.CircleGeometry(0.44, 32), logoFaceMat);
    logoFace.position.set(0, 3.32, 2.51);
    buildingGroup.add(logoFace);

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

    const wavingFlags = [];

    // Campus Summit Mast & Waving HOSTELHIVE Flag at Full Top of Building
    function createHostelHiveFlagTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 640;
      cvs.height = 340;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#080a0b';
      ctx.fillRect(0, 0, 640, 340);

      // Neon Lime & Frost White Framing Stripes
      ctx.fillStyle = '#c8ff00';
      ctx.fillRect(0, 0, 640, 14);
      ctx.fillRect(0, 326, 640, 14);

      ctx.strokeStyle = 'rgba(245, 243, 239, 0.55)';
      ctx.lineWidth = 4;
      ctx.strokeRect(12, 22, 616, 296);

      // Hexagon Emblem on Hoist Left
      ctx.save();
      ctx.translate(115, 170);
      ctx.fillStyle = '#0c0e10';
      ctx.beginPath();
      for (let i = 0; i < 6; i++) {
        const ang = (Math.PI / 3) * i - Math.PI / 6;
        const x = Math.cos(ang) * 56;
        const y = Math.sin(ang) * 56;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#c8ff00';
      ctx.lineWidth = 6;
      ctx.stroke();

      ctx.fillStyle = '#c8ff00';
      ctx.font = '900 54px "Plus Jakarta Sans", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('H', 0, 2);
      ctx.restore();

      // HOSTELHIVE Wordmark
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.font = '900 66px "Plus Jakarta Sans", sans-serif';
      ctx.fillStyle = '#f5f3ef';
      ctx.fillText('HOSTEL', 202, 145);

      ctx.fillStyle = '#c8ff00';
      ctx.fillText('HIVE', 202, 222);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    const summitBaseRing = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.18, 0.14, 12), darkAccentMat);
    summitBaseRing.position.set(0, 8.05, 0);
    buildingGroup.add(summitBaseRing);

    const summitPoleMat = new THREE.MeshStandardMaterial({
      color: 0xeef3f8,
      roughness: 0.12,
      metalness: 0.92
    });
    const spire = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.056, 1.95, 10), summitPoleMat);
    spire.position.set(0, 9.0, 0);
    spire.castShadow = true;
    buildingGroup.add(spire);

    const beaconGlobe = new THREE.Mesh(new THREE.SphereGeometry(0.10, 12, 12), copperDomeMat);
    beaconGlobe.position.set(0, 10.02, 0);
    buildingGroup.add(beaconGlobe);

    const topFlagW = 1.92;
    const topFlagH = 1.02;
    const topFlagGeom = new THREE.PlaneGeometry(topFlagW, topFlagH, 14, 6);
    topFlagGeom.translate(topFlagW / 2, 0, 0);
    const topFlagMat = new THREE.MeshStandardMaterial({
      map: createHostelHiveFlagTexture(),
      roughness: 0.68,
      metalness: 0.08,
      side: THREE.DoubleSide
    });
    const topFlagMesh = new THREE.Mesh(topFlagGeom, topFlagMat);
    topFlagMesh.position.set(0.03, 9.38, 0);
    topFlagMesh.rotation.y = -0.15;
    topFlagMesh.castShadow = true;
    buildingGroup.add(topFlagMesh);

    wavingFlags.push({ geom: topFlagGeom, width: topFlagW, phase: 0.7 });

    // Rooftop Clean Campus Lettering Plaque ("HOSTELHIVE" — Matte, No Glow)
    const marqueeTex = createRooftopMarqueeTexture();
    const marqueeMat = new THREE.MeshStandardMaterial({
      map: marqueeTex,
      roughness: 0.45,
      metalness: 0.15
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
    // 3B. Architectural Street-Art Graffiti Murals (Side & Back Walls)
    // =========================================================================
    function createGraffitiMuralTexture(variant) {
      const cvs = document.createElement('canvas');
      cvs.width = 1024;
      cvs.height = 768;
      const ctx = cvs.getContext('2d');

      // Base painted limestone/charcoal wall tone
      ctx.fillStyle = '#181a1c';
      ctx.fillRect(0, 0, 1024, 768);

      // Subtle brick/masonry undertone
      ctx.strokeStyle = 'rgba(245, 243, 239, 0.05)';
      ctx.lineWidth = 2;
      for (let y = 0; y < 768; y += 48) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(1024, y);
        ctx.stroke();
      }

      function sprayBlob(cx, cy, r, color) {
        const g = ctx.createRadialGradient(cx, cy, r * 0.05, cx, cy, r);
        g.addColorStop(0, color);
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.fill();
      }

      function paintDrips(xStart, xEnd, yBase, count, color) {
        ctx.fillStyle = color;
        for (let i = 0; i < count; i++) {
          const dx = xStart + ((i * 73) % (xEnd - xStart));
          const len = 28 + ((i * 47) % 115);
          const w = 4 + (i % 5);
          ctx.fillRect(dx, yBase, w, len);
          ctx.beginPath();
          ctx.arc(dx + w / 2, yBase + len, w * 0.75, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      function drawGraffitiWord(text, x, y, fontSpec, mainColor, outlineColor, shadowColor, skewDeg) {
        ctx.save();
        ctx.translate(x, y);
        ctx.transform(1, skewDeg, -0.14, 1, 0, 0);
        ctx.font = fontSpec;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        // 3D Extruded Drop Shadow
        ctx.fillStyle = shadowColor;
        for (let s = 14; s >= 2; s -= 2) {
          ctx.fillText(text, s, s * 0.9);
        }

        // Heavy Black Outer Street Outline
        ctx.lineJoin = 'round';
        ctx.lineWidth = 18;
        ctx.strokeStyle = '#050606';
        ctx.strokeText(text, 0, 0);

        // Bright Highlight Outline
        ctx.lineWidth = 7;
        ctx.strokeStyle = outlineColor;
        ctx.strokeText(text, 0, 0);

        // Main Fill
        ctx.fillStyle = mainColor;
        ctx.fillText(text, 0, 0);
        ctx.restore();
      }

      // Dynamic Spray Paint Backdrop Clouds
      if (variant === 'back-center') {
        sprayBlob(260, 260, 290, 'rgba(200, 255, 0, 0.42)');
        sprayBlob(740, 480, 310, 'rgba(225, 29, 72, 0.44)');
        sprayBlob(520, 360, 260, 'rgba(56, 189, 248, 0.34)');
        sprayBlob(830, 190, 210, 'rgba(245, 158, 11, 0.35)');
      } else if (variant === 'side-west') {
        sprayBlob(300, 420, 300, 'rgba(56, 189, 248, 0.45)');
        sprayBlob(720, 280, 290, 'rgba(200, 255, 0, 0.42)');
        sprayBlob(500, 560, 230, 'rgba(225, 29, 72, 0.36)');
      } else if (variant === 'side-east') {
        sprayBlob(320, 270, 290, 'rgba(225, 29, 72, 0.46)');
        sprayBlob(710, 460, 300, 'rgba(245, 158, 11, 0.42)');
        sprayBlob(520, 360, 250, 'rgba(200, 255, 0, 0.35)');
      } else {
        sprayBlob(360, 340, 280, 'rgba(200, 255, 0, 0.38)');
        sprayBlob(690, 430, 270, 'rgba(56, 189, 248, 0.38)');
      }

      // Sweeping Diagonal Street-Art Ribbons
      ctx.save();
      ctx.lineCap = 'round';
      const ribbons = [
        { x1: 60, y1: 650, x2: 960, y2: 140, w: 34, c: 'rgba(200, 255, 0, 0.72)' },
        { x1: 80, y1: 180, x2: 920, y2: 610, w: 22, c: 'rgba(225, 29, 72, 0.75)' },
        { x1: 140, y1: 520, x2: 880, y2: 260, w: 14, c: 'rgba(56, 189, 248, 0.80)' }
      ];
      ribbons.forEach(rb => {
        ctx.strokeStyle = rb.c;
        ctx.lineWidth = rb.w;
        ctx.beginPath();
        ctx.moveTo(rb.x1, rb.y1);
        ctx.bezierCurveTo(360, rb.y1 - 140, 680, rb.y2 + 140, rb.x2, rb.y2);
        ctx.stroke();
      });
      ctx.restore();

      // Spray Paint Dots / Halftone Stars / Arrows
      const splatColors = ['#c8ff00', '#f5f3ef', '#38bdf8', '#e11d48', '#f59e0b'];
      for (let i = 0; i < 65; i++) {
        const sx = 50 + ((i * 157) % 924);
        const sy = 50 + ((i * 113) % 668);
        const sr = 3 + (i % 10);
        ctx.fillStyle = splatColors[i % splatColors.length];
        ctx.globalAlpha = 0.75;
        ctx.beginPath();
        ctx.arc(sx, sy, sr, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1.0;

      // Variant Artwork & Bold Wildstyle Tags
      if (variant === 'back-center') {
        // Crown Icon Above Main Piece
        ctx.save();
        ctx.translate(512, 168);
        ctx.fillStyle = '#f59e0b';
        ctx.strokeStyle = '#050606';
        ctx.lineWidth = 10;
        ctx.beginPath();
        ctx.moveTo(-110, 48);
        ctx.lineTo(-135, -45);
        ctx.lineTo(-45, 5);
        ctx.lineTo(0, -65);
        ctx.lineTo(45, 5);
        ctx.lineTo(135, -45);
        ctx.lineTo(110, 48);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.restore();

        drawGraffitiWord('MANSION', 512, 330, '900 148px "Plus Jakarta Sans", Impact, sans-serif', '#c8ff00', '#f5f3ef', '#e11d48', -0.06);
        drawGraffitiWord('HOSTELHIVE', 512, 515, '900 108px "Plus Jakarta Sans", Impact, sans-serif', '#f5f3ef', '#38bdf8', '#0e1012', 0.04);
        paintDrips(140, 880, 565, 16, '#c8ff00');
        paintDrips(200, 820, 385, 12, '#e11d48');
      } else if (variant === 'side-west') {
        drawGraffitiWord('HIVE', 512, 265, '900 170px "Plus Jakarta Sans", Impact, sans-serif', '#38bdf8', '#f5f3ef', '#050606', -0.08);
        drawGraffitiWord('LIFE', 512, 465, '900 155px "Plus Jakarta Sans", Impact, sans-serif', '#c8ff00', '#050606', '#e11d48', 0.05);
        drawGraffitiWord('EST. 2026 • SHIMOGA', 512, 625, '800 44px "Plus Jakarta Sans", sans-serif', '#f5f3ef', '#050606', '#050606', 0);
        paintDrips(180, 840, 520, 14, '#c8ff00');
      } else if (variant === 'side-east') {
        drawGraffitiWord('JNNCE', 512, 255, '900 165px "Plus Jakarta Sans", Impact, sans-serif', '#e11d48', '#f5f3ef', '#050606', -0.05);
        drawGraffitiWord('CAMPUS', 512, 455, '900 132px "Plus Jakarta Sans", Impact, sans-serif', '#f59e0b', '#050606', '#c8ff00', 0.06);
        drawGraffitiWord('MANSION CREW', 512, 615, '800 48px "Plus Jakarta Sans", sans-serif', '#c8ff00', '#050606', '#050606', 0);
        paintDrips(180, 840, 510, 14, '#e11d48');
      } else if (variant === 'back-west') {
        drawGraffitiWord('TUNGA', 512, 275, '900 140px "Plus Jakarta Sans", Impact, sans-serif', '#c8ff00', '#050606', '#38bdf8', -0.06);
        drawGraffitiWord('BHADRA', 512, 470, '900 124px "Plus Jakarta Sans", Impact, sans-serif', '#f5f3ef', '#e11d48', '#050606', 0.04);
        paintDrips(200, 820, 525, 12, '#38bdf8');
      } else {
        drawGraffitiWord('KRISHNA', 512, 275, '900 128px "Plus Jakarta Sans", Impact, sans-serif', '#f59e0b', '#050606', '#e11d48', -0.05);
        drawGraffitiWord('SHARAVATHI', 512, 470, '900 100px "Plus Jakarta Sans", Impact, sans-serif', '#38bdf8', '#f5f3ef', '#050606', 0.05);
        paintDrips(200, 820, 525, 12, '#f59e0b');
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    function addGraffitiWallPanel(w, h, x, y, z, rotY, variant) {
      const mat = new THREE.MeshStandardMaterial({
        map: createGraffitiMuralTexture(variant),
        roughness: 0.72,
        metalness: 0.06
      });
      const panel = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
      panel.position.set(x, y, z);
      panel.rotation.y = rotY;
      panel.receiveShadow = true;
      buildingGroup.add(panel);
    }

    // Side Walls (West & East Outer Elevations)
    addGraffitiWallPanel(3.4, 3.25, -7.37, 2.38, 0, -Math.PI / 2, 'side-west');
    addGraffitiWallPanel(3.4, 3.25, 7.37, 2.38, 0, Math.PI / 2, 'side-east');

    // Back Walls (Central Block & Both Rear Wing Elevations)
    addGraffitiWallPanel(4.5, 3.85, 0, 2.70, -2.47, Math.PI, 'back-center');
    addGraffitiWallPanel(3.7, 3.25, -5.0, 2.38, -2.17, Math.PI, 'back-west');
    addGraffitiWallPanel(3.7, 3.25, 5.0, 2.38, -2.17, Math.PI, 'back-east');

    // =========================================================================
    // 4. Detailed Resident Windows & Student Balconies
    // =========================================================================
    // Helper: Build a realistic collegiate window with stone casing, sill & pediment
    function addArchitecturalWindow(wx, wy, wz) {
      const curMat = Math.random() > 0.25 ? goldLitMat : darkWindowMat;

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
    }

    // A. Central Block Windows (Floors 2, 3, 4 flanking entrance)
    for (let f = 1; f < 4; f++) {
      const fy = 1.35 + (f - 1) * 1.15;
      [-1.8, 1.8].forEach(cx => {
        addArchitecturalWindow(cx, fy, 2.42);
      });
    }

    // B. West Wing Windows (3 Floors x 3 Columns = 9 Student Rooms)
    for (let f = 0; f < 3; f++) {
      const fy = 1.1 + f * 1.1;
      [-6.2, -4.9, -3.6].forEach(wx => {
        addArchitecturalWindow(wx, fy, 2.12);
      });
    }

    // C. East Wing Windows (3 Floors x 3 Columns = 9 Student Rooms)
    for (let f = 0; f < 3; f++) {
      const fy = 1.1 + f * 1.1;
      [3.6, 4.9, 6.2].forEach(wx => {
        addArchitecturalWindow(wx, fy, 2.12);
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

    // D. Stylized Hostel Resident Figures on Selected Balconies
    function createBalconyResident(shirtHex, pantsHex, skinHex, hairHex, poseWave) {
      const person = new THREE.Group();

      const shirtMat = new THREE.MeshStandardMaterial({ color: shirtHex, roughness: 0.65, metalness: 0.05 });
      const pantsMat = new THREE.MeshStandardMaterial({ color: pantsHex, roughness: 0.75, metalness: 0.05 });
      const skinMat = new THREE.MeshStandardMaterial({ color: skinHex, roughness: 0.6, metalness: 0.02 });
      const hairMat = new THREE.MeshStandardMaterial({ color: hairHex, roughness: 0.8, metalness: 0.05 });

      // Legs
      [-0.042, 0.042].forEach(lx => {
        const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.026, 0.27, 8), pantsMat);
        leg.position.set(lx, 0.135, 0);
        leg.castShadow = true;
        person.add(leg);
      });

      // Torso (Hoodie / Shirt)
      const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.078, 0.068, 0.23, 10), shirtMat);
      torso.position.set(0, 0.375, 0);
      torso.castShadow = true;
      person.add(torso);

      // Left & Right Arms
      const leftArm = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.02, 0.20, 8), shirtMat);
      leftArm.position.set(-0.095, 0.37, 0.02);
      leftArm.rotation.z = 0.18;
      leftArm.rotation.x = -0.22;
      person.add(leftArm);

      const rightArm = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.02, 0.20, 8), shirtMat);
      if (poseWave) {
        rightArm.position.set(0.11, 0.47, 0.04);
        rightArm.rotation.z = -0.85;
        rightArm.rotation.x = -0.35;
      } else {
        rightArm.position.set(0.095, 0.37, 0.02);
        rightArm.rotation.z = -0.18;
        rightArm.rotation.x = -0.22;
      }
      person.add(rightArm);

      // Head & Hair
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.062, 12, 10), skinMat);
      head.position.set(0, 0.555, 0);
      head.castShadow = true;
      person.add(head);

      const hair = new THREE.Mesh(
        new THREE.SphereGeometry(0.065, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.58),
        hairMat
      );
      hair.position.set(0, 0.565, -0.006);
      person.add(hair);

      return person;
    }

    // Balcony 1: Central Portico 2nd-Floor Balcony (2 friends chatting/waving)
    const porticoPerson1 = createBalconyResident(0x2563eb, 0x1e293b, 0xd99b72, 0x1a1817, false);
    porticoPerson1.position.set(-0.46, 2.525, 3.38);
    porticoPerson1.rotation.y = 0.28;
    buildingGroup.add(porticoPerson1);

    const porticoPerson2 = createBalconyResident(0xc8ff00, 0x18181b, 0xc6865c, 0x141210, true);
    porticoPerson2.position.set(0.42, 2.525, 3.42);
    porticoPerson2.rotation.y = -0.32;
    buildingGroup.add(porticoPerson2);

    // Balcony 2: East Wing Top-Floor Middle Balcony (looking toward Classic 350 bay)
    const eastBalconyPerson = createBalconyResident(0xf5f3ef, 0x1e293b, 0xd4966e, 0x241c18, false);
    eastBalconyPerson.position.set(4.9, 2.82, 2.34);
    eastBalconyPerson.rotation.y = -0.15;
    buildingGroup.add(eastBalconyPerson);

    // Balcony 3: West Wing 2nd-Floor Middle Balcony (looking toward Swift Dzire bay)
    const westBalconyPerson = createBalconyResident(0xc9121e, 0x111827, 0xbe7e56, 0x121010, true);
    westBalconyPerson.position.set(-4.9, 1.72, 2.34);
    westBalconyPerson.rotation.y = 0.18;
    buildingGroup.add(westBalconyPerson);

    // =========================================================================
    // 5. Clean Matte Architectural Courtyard Ground (No Glowing Particles)
    // =========================================================================
    const courtyardBase = new THREE.Mesh(
      new THREE.CylinderGeometry(10.5, 10.8, 0.14, 64),
      new THREE.MeshStandardMaterial({
        color: 0x0d0f11,
        roughness: 0.9,
        metalness: 0.08
      })
    );
    courtyardBase.position.y = -0.07;
    courtyardBase.receiveShadow = true;
    buildingGroup.add(courtyardBase);

    const courtyardBorder = new THREE.Mesh(
      new THREE.RingGeometry(10.45, 10.55, 64),
      new THREE.MeshBasicMaterial({
        color: 0x2c3034,
        side: THREE.DoubleSide
      })
    );
    courtyardBorder.rotation.x = -Math.PI / 2;
    courtyardBorder.position.y = 0.01;
    buildingGroup.add(courtyardBorder);

    // =========================================================================
    // 5B. Front Courtyard Parking Bays: Classic 350 (Chrome Red) & Swift Dzire
    // =========================================================================
    const asphaltMat = new THREE.MeshStandardMaterial({
      color: 0x171a1f,
      roughness: 0.88,
      metalness: 0.08
    });
    const bayLineMat = new THREE.MeshBasicMaterial({ color: 0xf5f3ef });
    const bayAccentMat = new THREE.MeshBasicMaterial({ color: 0xc8ff00 });
    const chromeMat = new THREE.MeshStandardMaterial({
      color: 0xeef3f8,
      roughness: 0.1,
      metalness: 0.94
    });
    const chromeRedMat = new THREE.MeshStandardMaterial({
      color: 0xc9121e,
      roughness: 0.16,
      metalness: 0.58,
      side: THREE.DoubleSide
    });
    const chromeFenderMat = new THREE.MeshStandardMaterial({
      color: 0xeef3f8,
      roughness: 0.1,
      metalness: 0.94,
      side: THREE.DoubleSide
    });
    const rubberMat = new THREE.MeshStandardMaterial({
      color: 0x141618,
      roughness: 0.86,
      metalness: 0.06
    });
    const saddleMat = new THREE.MeshStandardMaterial({
      color: 0x5c3118,
      roughness: 0.65,
      metalness: 0.05
    });
    const swiftWhiteMat = new THREE.MeshStandardMaterial({
      color: 0xf5f3ef,
      roughness: 0.2,
      metalness: 0.32
    });
    const carGlassMat = new THREE.MeshStandardMaterial({
      color: 0x0b1017,
      roughness: 0.08,
      metalness: 0.78
    });
    const headLampMat = new THREE.MeshStandardMaterial({
      color: 0xfff7dc,
      roughness: 0.12,
      metalness: 0.2
    });
    const tailLampMat = new THREE.MeshStandardMaterial({
      color: 0xc91c24,
      roughness: 0.2,
      metalness: 0.25
    });

    function createParkingSignTexture(subLabel) {
      const cvs = document.createElement('canvas');
      cvs.width = 128;
      cvs.height = 160;
      const ctx = cvs.getContext('2d');
      ctx.fillStyle = '#0e1114';
      ctx.fillRect(0, 0, 128, 160);
      ctx.strokeStyle = '#c8ff00';
      ctx.lineWidth = 6;
      ctx.strokeRect(5, 5, 118, 150);
      ctx.fillStyle = '#f5f3ef';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = '900 72px "Plus Jakarta Sans", sans-serif';
      ctx.fillText('P', 64, 68);
      ctx.fillStyle = '#c8ff00';
      ctx.font = '700 20px "Plus Jakarta Sans", sans-serif';
      ctx.fillText(subLabel, 64, 128);
      return new THREE.CanvasTexture(cvs);
    }

    function createParkingBay(cx, cz, width, depth, signSubLabel, signSide) {
      const bay = new THREE.Group();
      bay.position.set(cx, 0.01, cz);

      const pad = new THREE.Mesh(new THREE.BoxGeometry(width, 0.02, depth), asphaltMat);
      pad.receiveShadow = true;
      bay.add(pad);

      const lineThick = 0.06;
      const sideLineGeom = new THREE.BoxGeometry(lineThick, 0.024, depth);
      const leftLine = new THREE.Mesh(sideLineGeom, bayLineMat);
      leftLine.position.set(-width / 2 + lineThick / 2, 0.005, 0);
      bay.add(leftLine);

      const rightLine = new THREE.Mesh(sideLineGeom, bayLineMat);
      rightLine.position.set(width / 2 - lineThick / 2, 0.005, 0);
      bay.add(rightLine);

      const edgeLineGeom = new THREE.BoxGeometry(width, 0.024, lineThick);
      const backLine = new THREE.Mesh(edgeLineGeom, bayLineMat);
      backLine.position.set(0, 0.005, -depth / 2 + lineThick / 2);
      bay.add(backLine);

      const frontLine = new THREE.Mesh(edgeLineGeom, bayLineMat);
      frontLine.position.set(0, 0.005, depth / 2 - lineThick / 2);
      bay.add(frontLine);

      const curb = new THREE.Mesh(new THREE.BoxGeometry(width * 0.65, 0.07, 0.14), bayAccentMat);
      curb.position.set(0, 0.04, -depth / 2 + 0.34);
      curb.castShadow = true;
      bay.add(curb);

      const poleX = signSide * (width / 2 + 0.16);
      const poleZ = -depth / 2 + 0.2;
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.032, 1.05, 8), darkAccentMat);
      pole.position.set(poleX, 0.52, poleZ);
      pole.castShadow = true;
      bay.add(pole);

      const boardMat = new THREE.MeshStandardMaterial({
        map: createParkingSignTexture(signSubLabel),
        roughness: 0.4,
        metalness: 0.2
      });
      const signBoard = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.4, 0.04), boardMat);
      signBoard.position.set(poleX, 1.08, poleZ);
      signBoard.castShadow = true;
      bay.add(signBoard);

      buildingGroup.add(bay);
    }

    // 1. Right Side of Stairs: Bike Parking + Royal Enfield Classic 350 (Chrome Red)
    createParkingBay(4.35, 5.75, 2.0, 2.7, '2-WHL', 1);

    function createClassic350Bike() {
      const bike = new THREE.Group();

      function buildSpokedWheel(wx, wy, wz) {
        const wg = new THREE.Group();
        wg.position.set(wx, wy, wz);

        const tire = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.055, 10, 24), rubberMat);
        tire.rotation.y = Math.PI / 2;
        tire.castShadow = true;
        wg.add(tire);

        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.185, 0.018, 8, 24), chromeMat);
        rim.rotation.y = Math.PI / 2;
        wg.add(rim);

        const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.08, 12), chromeMat);
        hub.rotation.z = Math.PI / 2;
        wg.add(hub);

        for (let i = 0; i < 6; i++) {
          const spoke = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.36, 4), chromeMat);
          spoke.rotation.x = (Math.PI / 6) * i;
          wg.add(spoke);
        }
        return wg;
      }

      // Rear & Front Spoked Wheels (aligned along Z axis)
      bike.add(buildSpokedWheel(0, 0.295, -0.52));
      bike.add(buildSpokedWheel(0, 0.295, 0.56));

      // Rear Swingarm & Fender (Chrome Red Open Mudguard)
      const rearFender = new THREE.Mesh(
        new THREE.CylinderGeometry(0.30, 0.30, 0.14, 16, 1, true, Math.PI * 0.22, Math.PI * 0.68),
        chromeRedMat
      );
      rearFender.rotation.z = Math.PI / 2;
      rearFender.position.set(0, 0.30, -0.52);
      rearFender.castShadow = true;
      bike.add(rearFender);

      // Single-Cylinder Finned Engine Block & Chrome Crankcase
      const engineBlock = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.28, 0.28), darkAccentMat);
      engineBlock.position.set(0, 0.36, 0.02);
      engineBlock.castShadow = true;
      bike.add(engineBlock);

      const crankcaseL = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.10, 0.05, 14), chromeMat);
      crankcaseL.rotation.z = Math.PI / 2;
      crankcaseL.position.set(-0.13, 0.32, 0.02);
      bike.add(crankcaseL);

      const crankcaseR = crankcaseL.clone();
      crankcaseR.position.x = 0.13;
      bike.add(crankcaseR);

      // Iconic Peashooter Chrome Exhaust Muffler (Right Side)
      const exhaustPipe = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.44, 8), chromeMat);
      exhaustPipe.rotation.x = Math.PI / 2.6;
      exhaustPipe.position.set(0.14, 0.27, 0.16);
      bike.add(exhaustPipe);

      const muffler = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.032, 0.56, 12), chromeMat);
      muffler.rotation.x = Math.PI / 2;
      muffler.position.set(0.15, 0.20, -0.34);
      muffler.castShadow = true;
      bike.add(muffler);

      // Chrome-Red Teardrop Fuel Tank + Mirror Chrome Knee Panels
      const tankCore = new THREE.Mesh(new THREE.SphereGeometry(0.19, 16, 12), chromeRedMat);
      tankCore.scale.set(0.88, 0.72, 1.48);
      tankCore.position.set(0, 0.64, 0.18);
      tankCore.castShadow = true;
      bike.add(tankCore);

      const tankChromeL = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 10), chromeMat);
      tankChromeL.scale.set(0.28, 0.56, 1.2);
      tankChromeL.position.set(-0.145, 0.62, 0.17);
      bike.add(tankChromeL);

      const tankChromeR = tankChromeL.clone();
      tankChromeR.position.x = 0.145;
      bike.add(tankChromeR);

      // Chrome-Red Side Toolbox Covers
      const sidePanel = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.16, 0.22), chromeRedMat);
      sidePanel.position.set(0, 0.49, -0.14);
      bike.add(sidePanel);

      // Classic Sprung Leather Saddle + Pillion Seat
      const riderSeat = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.07, 0.30), saddleMat);
      riderSeat.position.set(0, 0.59, -0.14);
      riderSeat.castShadow = true;
      bike.add(riderSeat);

      const pillionSeat = new THREE.Mesh(new THREE.BoxGeometry(0.20, 0.065, 0.24), saddleMat);
      pillionSeat.position.set(0, 0.61, -0.44);
      pillionSeat.castShadow = true;
      bike.add(pillionSeat);

      // Twin Front Telescopic Forks & Chrome Fender
      [-0.085, 0.085].forEach(fx => {
        const fork = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.024, 0.62, 8), chromeMat);
        fork.rotation.x = -0.34;
        fork.position.set(fx, 0.56, 0.45);
        fork.castShadow = true;
        bike.add(fork);
      });

      const frontFender = new THREE.Mesh(
        new THREE.CylinderGeometry(0.295, 0.295, 0.13, 16, 1, true, Math.PI * 0.12, Math.PI * 0.62),
        chromeFenderMat
      );
      frontFender.rotation.z = Math.PI / 2;
      frontFender.position.set(0, 0.30, 0.56);
      bike.add(frontFender);

      // Wide Chrome Handlebars & Twin Mirrors
      const handleBar = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.58, 8), chromeMat);
      handleBar.rotation.z = Math.PI / 2;
      handleBar.position.set(0, 0.84, 0.36);
      bike.add(handleBar);

      [-0.26, 0.26].forEach(mx => {
        const stalk = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.12, 6), chromeMat);
        stalk.position.set(mx, 0.90, 0.37);
        bike.add(stalk);
        const mirror = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.042, 0.018, 12), chromeMat);
        mirror.rotation.x = Math.PI / 2;
        mirror.position.set(mx, 0.96, 0.37);
        bike.add(mirror);
      });

      // Signature Round Chrome Headlamp Casquette
      const headHousing = new THREE.Mesh(new THREE.SphereGeometry(0.095, 14, 12), chromeMat);
      headHousing.scale.set(1, 1, 1.15);
      headHousing.position.set(0, 0.72, 0.47);
      bike.add(headHousing);

      const headLens = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.02, 14), headLampMat);
      headLens.rotation.x = Math.PI / 2;
      headLens.position.set(0, 0.72, 0.56);
      bike.add(headLens);

      // Tail Lamp
      const tailLamp = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.055, 0.04), tailLampMat);
      tailLamp.position.set(0, 0.54, -0.76);
      bike.add(tailLamp);

      // Kickstand + Slight Classic Lean
      const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.28, 6), darkAccentMat);
      stand.rotation.z = 0.45;
      stand.position.set(-0.14, 0.13, -0.05);
      bike.add(stand);

      bike.rotation.z = 0.07;
      return bike;
    }

    const classic350 = createClassic350Bike();
    classic350.position.set(4.35, 0.01, 5.82);
    classic350.rotation.y = -0.25;
    buildingGroup.add(classic350);

    // 2. Opposite Side of Stairs: Car Parking + Maruti Suzuki Swift Dzire Sedan
    createParkingBay(-4.75, 5.95, 2.5, 3.55, 'CAR', -1);

    function createSwiftDzireCar() {
      const car = new THREE.Group();

      // Underbody Shadow & Chassis Platform
      const chassis = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.14, 2.58), darkAccentMat);
      chassis.position.set(0, 0.22, 0);
      chassis.castShadow = true;
      car.add(chassis);

      // Lower Main Body Shell (Sculpted Compact Sedan)
      const lowerBody = new THREE.Mesh(new THREE.BoxGeometry(1.24, 0.40, 2.66), swiftWhiteMat);
      lowerBody.position.set(0, 0.43, 0);
      lowerBody.castShadow = true;
      lowerBody.receiveShadow = true;
      car.add(lowerBody);

      // Sloped Front Hood
      const hood = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.10, 0.72), swiftWhiteMat);
      hood.rotation.x = 0.11;
      hood.position.set(0, 0.62, 0.94);
      hood.castShadow = true;
      car.add(hood);

      // Distinct Dzire Rear Sedan Boot / Trunk Deck
      const bootDeck = new THREE.Mesh(new THREE.BoxGeometry(1.20, 0.18, 0.56), swiftWhiteMat);
      bootDeck.position.set(0, 0.66, -1.04);
      bootDeck.castShadow = true;
      car.add(bootDeck);

      // Cabin Greenhouse (Raked Windshield + Roofline + Rear Glass)
      const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.06, 0.36, 1.24), carGlassMat);
      cabin.position.set(0, 0.78, -0.10);
      cabin.castShadow = true;
      car.add(cabin);

      const roofCap = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.06, 1.02), swiftWhiteMat);
      roofCap.position.set(0, 0.97, -0.12);
      roofCap.castShadow = true;
      car.add(roofCap);

      // Swept Front Windshield Pillar Bridge & Rear C-Pillar Slope
      const frontWindshield = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.05, 0.44), carGlassMat);
      frontWindshield.rotation.x = -0.68;
      frontWindshield.position.set(0, 0.79, 0.56);
      car.add(frontWindshield);

      const rearGlass = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.05, 0.42), carGlassMat);
      rearGlass.rotation.x = 0.58;
      rearGlass.position.set(0, 0.80, -0.76);
      car.add(rearGlass);

      // Dzire Chrome Front Grille & Emblem Bar
      const grille = new THREE.Mesh(new THREE.BoxGeometry(0.64, 0.18, 0.05), darkAccentMat);
      grille.position.set(0, 0.39, 1.33);
      car.add(grille);

      const grilleChrome = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.04, 0.06), chromeMat);
      grilleChrome.position.set(0, 0.46, 1.335);
      car.add(grilleChrome);

      const frontPlate = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.07, 0.02), bayLineMat);
      frontPlate.position.set(0, 0.28, 1.34);
      car.add(frontPlate);

      // Swept Front Headlamps & Rear Wraparound Taillamps
      [-0.45, 0.45].forEach(lx => {
        const hl = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.11, 0.08), headLampMat);
        hl.position.set(lx, 0.49, 1.30);
        car.add(hl);

        const tl = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.12, 0.07), tailLampMat);
        tl.position.set(lx, 0.56, -1.32);
        car.add(tl);
      });

      // Body-Colored Side Mirrors (ORVMs)
      [-0.66, 0.66].forEach(mx => {
        const orvm = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.07, 0.09), swiftWhiteMat);
        orvm.position.set(mx, 0.68, 0.34);
        car.add(orvm);
      });

      // 4 Alloy Wheels with Rubber Tires
      [
        [-0.59, 0.22, 0.82],
        [0.59, 0.22, 0.82],
        [-0.59, 0.22, -0.82],
        [0.59, 0.22, -0.82]
      ].forEach(([wx, wy, wz]) => {
        const wheelGroup = new THREE.Group();
        wheelGroup.position.set(wx, wy, wz);

        const tire = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.15, 20), rubberMat);
        tire.rotation.z = Math.PI / 2;
        tire.castShadow = true;
        wheelGroup.add(tire);

        const alloy = new THREE.Mesh(new THREE.CylinderGeometry(0.145, 0.145, 0.16, 14), chromeMat);
        alloy.rotation.z = Math.PI / 2;
        wheelGroup.add(alloy);

        car.add(wheelGroup);
      });

      return car;
    }

    const swiftDzire = createSwiftDzireCar();
    swiftDzire.position.set(-4.75, 0.01, 5.98);
    swiftDzire.rotation.y = 0.14;
    buildingGroup.add(swiftDzire);

    // =========================================================================
    // 5C. Ceremonial Flagpoles Outside Hostel: Indian Flag & Karnataka Flag
    // =========================================================================
    function createIndianFlagTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 342;
      const ctx = cvs.getContext('2d');

      const bandH = cvs.height / 3;
      ctx.fillStyle = '#FF9933'; // India Saffron
      ctx.fillRect(0, 0, cvs.width, bandH);

      ctx.fillStyle = '#FFFFFF'; // White
      ctx.fillRect(0, bandH, cvs.width, bandH);

      ctx.fillStyle = '#138808'; // India Green
      ctx.fillRect(0, bandH * 2, cvs.width, bandH + 2);

      // Navy Blue 24-Spoke Ashoka Chakra
      const cx = cvs.width / 2;
      const cy = cvs.height / 2;
      const outerR = bandH * 0.41;
      const innerHubR = outerR * 0.18;

      ctx.strokeStyle = '#000080';
      ctx.fillStyle = '#000080';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(cx, cy, outerR, 0, Math.PI * 2);
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(cx, cy, innerHubR, 0, Math.PI * 2);
      ctx.fill();

      ctx.lineWidth = 2;
      for (let i = 0; i < 24; i++) {
        const ang = (Math.PI * 2 * i) / 24;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(ang) * outerR, cy + Math.sin(ang) * outerR);
        ctx.stroke();
      }

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    function createKarnatakaFlagTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 342;
      const ctx = cvs.getContext('2d');

      // Top Half: Yellow, Bottom Half: Vermilion Red
      ctx.fillStyle = '#FFD100';
      ctx.fillRect(0, 0, cvs.width, cvs.height / 2);

      ctx.fillStyle = '#D61A1F';
      ctx.fillRect(0, cvs.height / 2, cvs.width, cvs.height / 2 + 2);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    function createFlagpole(fx, fz, flagTex, phaseOffset) {
      const fg = new THREE.Group();
      fg.position.set(fx, 0, fz);

      // Tiered Stone Pedestal
      const baseTier1 = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.48, 0.16, 12), trimWhiteMat);
      baseTier1.position.y = 0.08;
      baseTier1.castShadow = true;
      baseTier1.receiveShadow = true;
      fg.add(baseTier1);

      const baseTier2 = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.34, 0.16, 12), trimWhiteMat);
      baseTier2.position.y = 0.24;
      baseTier2.castShadow = true;
      fg.add(baseTier2);

      // Tall Brushed Chrome Mast
      const poleHeight = 4.2;
      const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.044, poleHeight, 12), chromeMat);
      mast.position.y = 0.32 + poleHeight / 2;
      mast.castShadow = true;
      fg.add(mast);

      // Champagne Bronze Finial Ball at Top
      const finial = new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 12), copperDomeMat);
      finial.position.y = 0.32 + poleHeight + 0.05;
      fg.add(finial);

      // Waving Cloth Mesh (anchored along x = 0 at mast)
      const flagW = 1.48;
      const flagH = 0.98;
      const flagGeom = new THREE.PlaneGeometry(flagW, flagH, 12, 6);
      flagGeom.translate(flagW / 2, 0, 0);

      const flagMat = new THREE.MeshStandardMaterial({
        map: flagTex,
        roughness: 0.72,
        metalness: 0.04,
        side: THREE.DoubleSide
      });
      const flagMesh = new THREE.Mesh(flagGeom, flagMat);
      flagMesh.position.set(0.03, 0.32 + poleHeight - flagH / 2 - 0.08, 0);
      flagMesh.rotation.y = -0.18;
      flagMesh.castShadow = true;
      fg.add(flagMesh);

      wavingFlags.push({ geom: flagGeom, width: flagW, phase: phaseOffset });
      buildingGroup.add(fg);
    }

    // Left Side Outside Hostel: Indian National Flag | Right Side: Karnataka State Flag
    createFlagpole(-7.35, 4.55, createIndianFlagTexture(), 0.0);
    createFlagpole(7.35, 4.55, createKarnatakaFlagTexture(), 1.4);

    // =========================================================================
    // 5D. Chhatrapati Shivaji Maharaj Equestrian Statue (Front Courtyard Plaza)
    // =========================================================================
    function createShivajiPlaqueTexture() {
      const cvs = document.createElement('canvas');
      cvs.width = 512;
      cvs.height = 160;
      const ctx = cvs.getContext('2d');

      ctx.fillStyle = '#141210';
      ctx.fillRect(0, 0, 512, 160);

      ctx.strokeStyle = '#d4a34c';
      ctx.lineWidth = 6;
      ctx.strokeRect(8, 8, 496, 144);

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#f5d27a';
      ctx.font = '800 34px "Plus Jakarta Sans", "Inter", sans-serif';
      ctx.fillText('CHHATRAPATI', 256, 54);
      ctx.font = '800 38px "Plus Jakarta Sans", "Inter", sans-serif';
      ctx.fillText('SHIVAJI MAHARAJ', 256, 106);

      const tex = new THREE.CanvasTexture(cvs);
      tex.anisotropy = 8;
      return tex;
    }

    function createShivajiMaharajStatue() {
      const sg = new THREE.Group();

      const bronzeMat = new THREE.MeshStandardMaterial({
        color: 0xb9853b,
        roughness: 0.28,
        metalness: 0.84
      });
      const darkBronzeMat = new THREE.MeshStandardMaterial({
        color: 0x6e4f23,
        roughness: 0.4,
        metalness: 0.72
      });
      const bladeBronzeMat = new THREE.MeshStandardMaterial({
        color: 0xe6c373,
        roughness: 0.16,
        metalness: 0.92
      });
      const graniteMat = new THREE.MeshStandardMaterial({
        color: 0x1b1e23,
        roughness: 0.75,
        metalness: 0.15
      });

      // Ceremonial Plaza Curb Ring
      const curbRing = new THREE.Mesh(new THREE.CylinderGeometry(1.18, 1.24, 0.08, 32), trimWhiteMat);
      curbRing.position.y = 0.04;
      curbRing.receiveShadow = true;
      sg.add(curbRing);

      // Stepped Architectural Pedestal
      const step1 = new THREE.Mesh(new THREE.BoxGeometry(1.66, 0.16, 1.76), graniteMat);
      step1.position.y = 0.12;
      step1.castShadow = true;
      step1.receiveShadow = true;
      sg.add(step1);

      const step2 = new THREE.Mesh(new THREE.BoxGeometry(1.30, 0.18, 1.40), trimWhiteMat);
      step2.position.y = 0.29;
      step2.castShadow = true;
      sg.add(step2);

      const plinthShaft = new THREE.Mesh(new THREE.BoxGeometry(0.98, 0.70, 1.18), graniteMat);
      plinthShaft.position.y = 0.73;
      plinthShaft.castShadow = true;
      plinthShaft.receiveShadow = true;
      sg.add(plinthShaft);

      const topCornice = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.10, 1.32), trimWhiteMat);
      topCornice.position.y = 1.13;
      topCornice.castShadow = true;
      sg.add(topCornice);

      // Front Engraved Bronze Plaque
      const plaqueMat = new THREE.MeshStandardMaterial({
        map: createShivajiPlaqueTexture(),
        roughness: 0.35,
        metalness: 0.35
      });
      const plaque = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.26, 0.04), plaqueMat);
      plaque.position.set(0, 0.74, 0.60);
      sg.add(plaque);

      // Bronze Sculpture Base Plate
      const bronzeBase = new THREE.Mesh(new THREE.BoxGeometry(0.74, 0.04, 1.04), darkBronzeMat);
      bronzeBase.position.y = 1.20;
      sg.add(bronzeBase);

      // --- Equestrian Warhorse in Antique Bronze ---
      const horseBarrel = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), bronzeMat);
      horseBarrel.scale.set(0.85, 0.88, 1.92);
      horseBarrel.position.set(0, 1.79, 0.0);
      horseBarrel.castShadow = true;
      sg.add(horseBarrel);

      const horseChest = new THREE.Mesh(new THREE.SphereGeometry(0.20, 14, 12), bronzeMat);
      horseChest.position.set(0, 1.82, 0.31);
      horseChest.castShadow = true;
      sg.add(horseChest);

      const horseCroup = new THREE.Mesh(new THREE.SphereGeometry(0.19, 14, 12), bronzeMat);
      horseCroup.position.set(0, 1.80, -0.30);
      horseCroup.castShadow = true;
      sg.add(horseCroup);

      // Planted Legs (Hind Left, Hind Right, Front Right)
      [
        [-0.11, -0.32],
        [0.11, -0.32],
        [0.11, 0.31]
      ].forEach(([lx, lz]) => {
        const legUpper = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.042, 0.34, 8), bronzeMat);
        legUpper.position.set(lx, 1.58, lz);
        legUpper.castShadow = true;
        sg.add(legUpper);

        const legLower = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.032, 0.26, 8), bronzeMat);
        legLower.position.set(lx, 1.33, lz);
        legLower.castShadow = true;
        sg.add(legLower);

        const hoof = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.046, 0.05, 8), darkBronzeMat);
        hoof.position.set(lx, 1.23, lz);
        sg.add(hoof);
      });

      // Raised Heroic Left Foreleg
      const raisedUpper = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.04, 0.28, 8), bronzeMat);
      raisedUpper.rotation.x = -0.95;
      raisedUpper.position.set(-0.11, 1.72, 0.44);
      raisedUpper.castShadow = true;
      sg.add(raisedUpper);

      const raisedLower = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.03, 0.24, 8), bronzeMat);
      raisedLower.rotation.x = 0.55;
      raisedLower.position.set(-0.11, 1.61, 0.52);
      raisedLower.castShadow = true;
      sg.add(raisedLower);

      // Arched Neck, Sculpted Head, Ears, Mane & Flowing Tail
      const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.16, 0.46, 12), bronzeMat);
      neck.rotation.x = 0.50;
      neck.position.set(0, 2.04, 0.41);
      neck.castShadow = true;
      sg.add(neck);

      const mane = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.38, 0.09), darkBronzeMat);
      mane.rotation.x = 0.50;
      mane.position.set(0, 2.09, 0.33);
      sg.add(mane);

      const horseHead = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.105, 0.34, 10), bronzeMat);
      horseHead.rotation.x = 1.95;
      horseHead.position.set(0, 2.20, 0.59);
      horseHead.castShadow = true;
      sg.add(horseHead);

      [-0.045, 0.045].forEach(ex => {
        const ear = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.08, 6), bronzeMat);
        ear.position.set(ex, 2.31, 0.49);
        sg.add(ear);
      });

      const tail = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.065, 0.48, 8), darkBronzeMat);
      tail.rotation.x = -0.62;
      tail.position.set(0, 1.66, -0.52);
      tail.castShadow = true;
      sg.add(tail);

      // Royal Saddle & Caparison Cloth
      const saddleCloth = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.18, 0.36), darkBronzeMat);
      saddleCloth.position.set(0, 1.93, 0.01);
      sg.add(saddleCloth);

      // --- Chhatrapati Shivaji Maharaj Figure ---
      // Mounted Legs & Stirrups
      [-0.17, 0.17].forEach(rx => {
        const riderLeg = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.036, 0.34, 8), bronzeMat);
        riderLeg.rotation.z = rx > 0 ? 0.25 : -0.25;
        riderLeg.rotation.x = 0.18;
        riderLeg.position.set(rx, 1.85, 0.07);
        riderLeg.castShadow = true;
        sg.add(riderLeg);
      });

      // Armored Royal Torso & Draped Sash
      const riderTorso = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.095, 0.36, 12), bronzeMat);
      riderTorso.position.set(0, 2.18, 0.02);
      riderTorso.castShadow = true;
      sg.add(riderTorso);

      const chestSash = new THREE.Mesh(new THREE.TorusGeometry(0.115, 0.022, 8, 16), darkBronzeMat);
      chestSash.rotation.x = Math.PI / 2.6;
      chestSash.rotation.y = 0.45;
      chestSash.position.set(0, 2.20, 0.03);
      sg.add(chestSash);

      // Noble Head & Maratha Mawali Pagadi (Royal Turban with Kalgi Plume)
      const riderHead = new THREE.Mesh(new THREE.SphereGeometry(0.078, 12, 10), bronzeMat);
      riderHead.position.set(0, 2.43, 0.03);
      riderHead.castShadow = true;
      sg.add(riderHead);

      const turbanRing = new THREE.Mesh(new THREE.TorusGeometry(0.082, 0.036, 8, 16), bladeBronzeMat);
      turbanRing.rotation.x = Math.PI / 2 - 0.18;
      turbanRing.position.set(0, 2.47, 0.02);
      sg.add(turbanRing);

      const turbanCrown = new THREE.Mesh(new THREE.SphereGeometry(0.078, 12, 10), bladeBronzeMat);
      turbanCrown.scale.set(1.0, 0.85, 1.15);
      turbanCrown.position.set(0, 2.50, 0.01);
      sg.add(turbanCrown);

      const kalgiPlume = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.12, 6), bladeBronzeMat);
      kalgiPlume.rotation.x = -0.2;
      kalgiPlume.position.set(0.02, 2.57, 0.08);
      sg.add(kalgiPlume);

      // Left Arm Holding Reins
      const leftArm = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.026, 0.28, 8), bronzeMat);
      leftArm.rotation.x = -1.05;
      leftArm.rotation.z = -0.25;
      leftArm.position.set(-0.12, 2.25, 0.16);
      sg.add(leftArm);

      // Reins Cord
      const rein = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.36, 6), darkBronzeMat);
      rein.rotation.x = 1.1;
      rein.position.set(-0.04, 2.18, 0.35);
      sg.add(rein);

      // Right Arm Raised with Bhavani Talwar (Royal Curved Sword)
      const rightUpperArm = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.028, 0.24, 8), bronzeMat);
      rightUpperArm.rotation.z = -0.82;
      rightUpperArm.rotation.x = -0.35;
      rightUpperArm.position.set(0.17, 2.34, 0.06);
      rightUpperArm.castShadow = true;
      sg.add(rightUpperArm);

      const rightForeArm = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.024, 0.22, 8), bronzeMat);
      rightForeArm.rotation.z = -0.35;
      rightForeArm.rotation.x = -0.55;
      rightForeArm.position.set(0.25, 2.46, 0.14);
      rightForeArm.castShadow = true;
      sg.add(rightForeArm);

      const swordHilt = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.022, 0.11, 8), darkBronzeMat);
      swordHilt.rotation.z = -0.22;
      swordHilt.rotation.x = -0.2;
      swordHilt.position.set(0.29, 2.58, 0.20);
      sg.add(swordHilt);

      const swordGuard = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.018, 10), bladeBronzeMat);
      swordGuard.rotation.z = -0.22;
      swordGuard.position.set(0.30, 2.62, 0.21);
      sg.add(swordGuard);

      const swordBlade = new THREE.Mesh(new THREE.BoxGeometry(0.024, 0.56, 0.048), bladeBronzeMat);
      swordBlade.rotation.z = -0.26;
      swordBlade.rotation.x = 0.14;
      swordBlade.position.set(0.37, 2.88, 0.24);
      swordBlade.castShadow = true;
      sg.add(swordBlade);

      return sg;
    }

    const shivajiStatue = createShivajiMaharajStatue();
    shivajiStatue.position.set(0, 0.0, 8.35);
    shivajiStatue.rotation.y = 0.18;
    buildingGroup.add(shivajiStatue);

    // =========================================================================
    // 6. Balanced Lighting Environment (Architectural Warm Key + Crisp Frost Rim)
    // =========================================================================
    const hemiLight = new THREE.HemisphereLight(0xedeae2, 0x090b0c, 1.15);
    scene.add(hemiLight);

    const sunLight = new THREE.DirectionalLight(0xfffaf0, 2.4);
    sunLight.position.set(16, 20, 18);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 1024;
    sunLight.shadow.mapSize.height = 1024;
    sunLight.shadow.camera.near = 1.0;
    sunLight.shadow.camera.far = 60;
    sunLight.shadow.camera.left = -16;
    sunLight.shadow.camera.right = 16;
    sunLight.shadow.camera.top = 16;
    sunLight.shadow.camera.bottom = -16;
    sunLight.shadow.bias = -0.0003;
    scene.add(sunLight);

    const frostRimLight = new THREE.DirectionalLight(0xdce6e2, 1.25);
    frostRimLight.position.set(-18, 12, -14);
    scene.add(frostRimLight);

    // =========================================================================
    // 7. Mouse Orbit, Parallax & Scroll Controls
    // =========================================================================
    let isDragging = false;
    let interactMode = false;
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
        if (interactMode) {
          mouseParallaxX = 0;
          mouseParallaxY = 0;
          return;
        }
        const nx = (e.clientX / window.innerWidth) * 2 - 1;
        const ny = (e.clientY / window.innerHeight) * 2 - 1;
        mouseParallaxX = nx * 0.18;
        mouseParallaxY = -ny * 0.10;
      } else {
        const dx = e.clientX - prevMouse.x;
        const dy = e.clientY - prevMouse.y;
        targetRotY += dx * 0.007;
        targetRotX = Math.max(-0.35, Math.min(0.45, targetRotX + dy * 0.004));
        prevMouse = { x: e.clientX, y: e.clientY };
      }
    }, { passive: true });

    window.addEventListener('mousedown', function (e) {
      if (!interactMode && e.target.closest('a, button, input, textarea, select, .hh-hero-preview-frame, .hh-hero-stat-card, .hh-landing-navbar, .dropdown-menu, .hh-portal-card-liquid, .hh-hostel-house-card, .hh-ai-bento-card, .hh-3d-bg-dock')) return;
      if (interactMode && e.target.closest('a, button, .hh-landing-navbar, .hh-3d-interact-bar, .hh-floating-nav')) return;
      isDragging = true;
      stage.classList.add('is-grabbing');
      prevMouse = { x: e.clientX, y: e.clientY };
    });

    window.addEventListener('mouseup', function () {
      isDragging = false;
      stage.classList.remove('is-grabbing');
    });

    // Mouse wheel zoom inside Interactive 3D Mode
    stage.addEventListener('wheel', function (e) {
      if (!interactMode) return;
      e.preventDefault();
      const delta = e.deltaY > 0 ? 0.1 : -0.1;
      targetZoom = Math.max(0.48, Math.min(1.85, targetZoom + delta));
    }, { passive: false });

    // Escape key exits Interactive 3D Mode
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && interactMode && typeof window.hhToggle3DInteract === 'function') {
        window.hhToggle3DInteract(false);
      }
    });

    // Touch Support
    window.addEventListener('touchstart', function (e) {
      if (e.touches.length === 1 && !e.target.closest('a, button, input, textarea, .hh-hero-preview-frame, .hh-hero-stat-card, .hh-3d-bg-dock, .hh-3d-interact-bar')) {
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
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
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

    // --- 8. Master Animation Loop (Pauses when tab hidden to save GPU/CPU) ---
    let lastTime = performance.now();
    let lastRender = 0;

    function renderLoop(now) {
      requestAnimationFrame(renderLoop);
      if (document.hidden) return;
      // Target smooth ~45-60fps while letting composited glass blur breathe cleanly
      if (now - lastRender < 18) return;
      lastRender = now;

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

      if (interactMode) {
        // Centered unobstructed showcase framing during Interactive 3D Inspect Mode
        targetCamX = 0.0;
        targetCamY = 6.8;
        targetCamZ = 18.2;
        targetLookX = 0.0;
        targetLookY = 2.7;
        targetBuildingX = 0.0;
        targetBuildingY = 0.0;
        scrollRotY = 0.0;
      } else if (scrollProgress <= 0.22) {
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

      // Gentle breeze ripple on Indian & Karnataka flags
      for (let fi = 0; fi < wavingFlags.length; fi++) {
        const fObj = wavingFlags[fi];
        const posAttr = fObj.geom.attributes.position;
        for (let vi = 0; vi < posAttr.count; vi++) {
          const vx = posAttr.getX(vi);
          const vy = posAttr.getY(vi);
          const factor = vx / fObj.width;
          const waveZ = Math.sin(timeSec * 3.1 - vx * 3.8 + vy * 1.4 + fObj.phase) * 0.085 * factor;
          posAttr.setZ(vi, waveZ);
        }
        posAttr.needsUpdate = true;
      }

      renderer.render(scene, camera);
    }

    requestAnimationFrame(renderLoop);
    stage.classList.add('is-loaded');

    // Controls bindings
    window.hhZoomIn = function () { targetZoom = Math.max(0.48, targetZoom - 0.18); };
    window.hhZoomOut = function () { targetZoom = Math.min(1.85, targetZoom + 0.18); };
    window.hhRotate3D = function (deltaY) { targetRotY += deltaY; };
    window.hhFocus3DPreset = function (preset) {
      if (preset === 'front') {
        targetRotY = 0.0;
        targetRotX = -0.08;
        targetZoom = 0.72;
      } else if (preset === 'aerial') {
        targetRotY = 0.55;
        targetRotX = 0.35;
        targetZoom = 1.05;
      } else {
        targetRotY = 0.0;
        targetRotX = 0.0;
        targetZoom = 1.0;
      }
    };
    window.hhResetView = function () {
      targetRotY = 0.0;
      targetRotX = 0.0;
      targetZoom = 1.0;
    };
    window.hhToggle3DInteract = function (forceState) {
      interactMode = (typeof forceState === 'boolean') ? forceState : !interactMode;
      const bar = document.getElementById('hh3DInteractBar');
      document.body.classList.toggle('hh-3d-interact-active', interactMode);
      if (bar) {
        bar.classList.toggle('d-none', !interactMode);
      }
      if (interactMode) {
        mouseParallaxX = 0;
        mouseParallaxY = 0;
      } else {
        isDragging = false;
        stage.classList.remove('is-grabbing');
      }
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
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, window.innerWidth <= 767 ? 1.15 : 1.5));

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

    // 8. Clean Base Ring on Ground (No Glowing Cylinder)
    const holoRingGeom = new THREE.TorusGeometry(1.1, 0.028, 12, 48);
    const holoRing = new THREE.Mesh(holoRingGeom, limeGlowMat);
    holoRing.rotation.x = Math.PI / 2;
    holoRing.position.y = -0.75;
    scene.add(holoRing);

    // Robot Lighting
    const rHemiLight = new THREE.HemisphereLight(0xf5f3ef, 0x050606, 1.5);
    scene.add(rHemiLight);

    // Animation Loop (Runs only while visible on screen)
    let robotVisible = true;
    if ('IntersectionObserver' in window) {
      const robotObserver = new IntersectionObserver((entries) => {
        robotVisible = entries.some(e => e.isIntersecting);
      }, { threshold: 0.05 });
      robotObserver.observe(canvas);
    }

    function animateRobot(now) {
      requestAnimationFrame(animateRobot);
      if (document.hidden || !robotVisible) return;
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
