/**
 * Tokamak3D — Clean, Presentation-Quality Scientific Tokamak Model
 *
 * Visual Hierarchy:
 * 1. PLASMA — Primary focus: smooth, glowing toroidal donut (warm orange/pink/white)
 * 2. VACUUM VESSEL — Clearly visible: dark graphite/slate metallic D-shaped cutaway structure
 * 3. TOROIDAL COILS — Secondary: 10 restrained blue D-shaped coils surrounding the vessel (rear-only in cross-section)
 * 4. POLOIDAL COILS — Secondary: 4 outer ring coils (muted copper/metallic, rear-only in cross-section)
 * 5. MAGNETIC FIELD LINES — Subtle: 14 thin, semi-transparent streamlines (amber toroidal B_φ, blue poloidal B_θ)
 * 6. PARTICLES — Very subtle: low-density points following magnetic confinement
 *
 * Driven in real-time by the continuous simulation state (Te, ne, Bt, Ip, ΔR, ΔZ, stability).
 */

import * as THREE from './three.module.js';
import { OrbitControls } from './OrbitControls.js';

export class Tokamak3D {
  constructor(container) {
    this.container = container;
    this.width = container.clientWidth || 760;
    this.height = container.clientHeight || 460;

    // View Options
    this.viewMode = 'section'; // 'section' or '3d'
    this.showFieldLines = true;
    this.showParticles = true;

    // Animation & State
    this.animTime = 0;
    this.simState = null;

    this.initScene();
    this.buildGeometry();
    this.buildPlasma();
    this.buildFieldLines();
    this.buildParticles();
    this.setupResize();
    this.animate();
  }

  initScene() {
    // 1. Scene
    this.scene = new THREE.Scene();

    // 2. Camera: Three-quarter isometric perspective with generous breathing room
    // Positioned in the (+X, +Y, +Z) quadrant looking down at the tokamak center
    this.defaultCamPos = new THREE.Vector3(4.5, 4.6, 7.8);
    this.defaultTarget = new THREE.Vector3(0, -0.10, 0);

    this.camera = new THREE.PerspectiveCamera(34, this.width / this.height, 0.1, 100);
    this.camera.position.copy(this.defaultCamPos);

    // 3. High-performance WebGL Renderer
    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    this.renderer.setSize(this.width, this.height);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.18;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    this.canvas = this.renderer.domElement;
    this.canvas.id = 'tokamak-3d-canvas';
    this.canvas.style.display = 'block';
    this.canvas.style.width = '100%';
    this.canvas.style.height = '100%';
    this.container.appendChild(this.canvas);

    // 4. OrbitControls with smooth damping
    this.controls = new OrbitControls(this.camera, this.canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.05;
    this.controls.target.copy(this.defaultTarget);
    this.controls.minDistance = 5.0;
    this.controls.maxDistance = 16.0;
    this.controls.maxPolarAngle = Math.PI * 0.48; // Prevent going beneath floor
    this.controls.minPolarAngle = Math.PI * 0.12;

    // 5. Scientific Studio Lighting
    // Soft neutral ambient light
    const ambientLight = new THREE.AmbientLight(0xf8fafc, 1.4);
    this.scene.add(ambientLight);

    // Key directional light (cool white)
    const keyLight = new THREE.DirectionalLight(0xffffff, 2.2);
    keyLight.position.set(7, 12, 8);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 1024;
    keyLight.shadow.mapSize.height = 1024;
    keyLight.shadow.bias = -0.0005;
    this.scene.add(keyLight);

    // Rim directional light (subtle blue-gray fill)
    const rimLight = new THREE.DirectionalLight(0x94a3b8, 1.0);
    rimLight.position.set(-8, 6, -6);
    this.scene.add(rimLight);

    // Lower fill light for bottom vessel illumination
    const fillLight = new THREE.DirectionalLight(0x94a3b8, 0.7);
    fillLight.position.set(0, -6, 5);
    this.scene.add(fillLight);

    // Dynamic point light at plasma center
    this.plasmaLight = new THREE.PointLight(0xf97316, 0, 7, 2.0);
    this.plasmaLight.position.set(0, 0, 0);
    this.scene.add(this.plasmaLight);

    // Subtle soft floor shadow
    const floorGeo = new THREE.PlaneGeometry(16, 16);
    const floorMat = new THREE.ShadowMaterial({ opacity: 0.05 });
    const floorMesh = new THREE.Mesh(floorGeo, floorMat);
    floorMesh.rotation.x = -Math.PI / 2;
    floorMesh.position.y = -2.3;
    floorMesh.receiveShadow = true;
    this.scene.add(floorMesh);
  }

  buildGeometry() {
    this.machineGroup = new THREE.Group();
    this.scene.add(this.machineGroup);

    // Refined Scientific Materials
    // Vacuum Vessel Outer: Dark graphite / slate metallic
    this.matVesselOuter = new THREE.MeshStandardMaterial({
      color: 0x475569,       // Slate 600 metallic
      metalness: 0.65,
      roughness: 0.32,
      side: THREE.DoubleSide
    });

    // Vacuum Vessel Inner Wall: Dark carbon tile armor
    this.matVesselInner = new THREE.MeshStandardMaterial({
      color: 0x1e293b,       // Slate 800 dark graphite
      metalness: 0.35,
      roughness: 0.65,
      side: THREE.DoubleSide
    });

    // Vessel Cut Rim Face: Polished titanium / stainless steel cross-section
    this.matCutRim = new THREE.MeshStandardMaterial({
      color: 0xe2e8f0,       // Bright polished titanium edge
      metalness: 0.90,
      roughness: 0.15
    });

    // Toroidal Field Coils: Clean, restrained blue (Secondary in hierarchy)
    this.matTFCoil = new THREE.MeshStandardMaterial({
      color: 0x2563eb,       // Blue 600
      metalness: 0.60,
      roughness: 0.30,
      emissive: 0x1d4ed8,
      emissiveIntensity: 0.20
    });

    // Poloidal Field Coils: Muted copper/metallic rings (Secondary in hierarchy)
    this.matPFCoil = new THREE.MeshStandardMaterial({
      color: 0xb45309,       // Muted amber/copper 700
      metalness: 0.75,
      roughness: 0.35
    });

    // Slender, discreet center post (NOT a massive bright orange cylinder!)
    const csGeo = new THREE.CylinderGeometry(0.22, 0.22, 3.4, 24);
    const csMat = new THREE.MeshStandardMaterial({
      color: 0x1e293b,       // Dark slate
      metalness: 0.45,
      roughness: 0.55
    });
    const csMesh = new THREE.Mesh(csGeo, csMat);
    csMesh.castShadow = true;
    this.machineGroup.add(csMesh);

    // Discreet top & bottom structural flange caps
    const flangeGeo = new THREE.CylinderGeometry(0.35, 0.35, 0.08, 24);
    const flangeMat = new THREE.MeshStandardMaterial({
      color: 0x475569,
      metalness: 0.70,
      roughness: 0.30
    });
    const topFlange = new THREE.Mesh(flangeGeo, flangeMat);
    topFlange.position.y = 1.7;
    const botFlange = new THREE.Mesh(flangeGeo, flangeMat);
    botFlange.position.y = -1.7;
    this.machineGroup.add(topFlange);
    this.machineGroup.add(botFlange);

    // Vessel Groups for Cross-Section vs 3D View
    this.vesselSectionGroup = new THREE.Group();
    this.vesselFullGroup = new THREE.Group();
    this.machineGroup.add(this.vesselSectionGroup);
    this.machineGroup.add(this.vesselFullGroup);

    // Cross-Section Cutaway:
    // Camera is at (+4.5, +4.6, +7.8), looking from phi ~ 60 deg (+X, +Z).
    // The rear solid shell spans [140 deg, 340 deg] (200 deg in the back).
    // The front open cutaway spans [340 deg, 140 deg] (160 deg facing camera).
    const startAngle = (140 * Math.PI) / 180;
    const sweepAngle = (200 * Math.PI) / 180;

    // 1. Vacuum Vessel (D-Shaped Torus)
    this.buildDShapedVessel(this.vesselSectionGroup, startAngle, sweepAngle, true);
    this.buildDShapedVessel(this.vesselFullGroup, 0, Math.PI * 2.0, false);
    this.vesselFullGroup.visible = false;

    // 2. Toroidal Field (TF) Coils: Exactly 10 clean, evenly spaced coils!
    this.tfSectionGroup = new THREE.Group();
    this.tfFullGroup = new THREE.Group();
    this.machineGroup.add(this.tfSectionGroup);
    this.machineGroup.add(this.tfFullGroup);

    this.buildTFCoils();

    // 3. Poloidal Field (PF) Coils: Exactly 4 structural rings nestled around the outer vessel
    this.buildPFCoils(startAngle, sweepAngle);
  }

  buildDShapedVessel(targetGroup, startAngle, sweepAngle, addEndCaps) {
    const R0 = 2.40;    // Major radius
    const a = 1.10;     // Horizontal radius
    const b = 1.50;     // Vertical elongation
    const thick = 0.12; // Wall thickness

    const numPoloidal = 36;
    const numToroidal = Math.round(48 * (sweepAngle / (Math.PI * 2)));

    const getProfile = (theta, aRad, bRad) => {
      // D-shape with triangularity delta = 0.30
      const r = R0 + aRad * Math.cos(theta + 0.30 * Math.sin(theta));
      const y = bRad * Math.sin(theta);
      return { r, y };
    };

    // Outer & Inner surface vertices
    const outerGeo = new THREE.BufferGeometry();
    const innerGeo = new THREE.BufferGeometry();
    const outerPos = [], innerPos = [];
    const outerNorm = [], innerNorm = [];
    const indOuter = [], indInner = [];

    for (let j = 0; j <= numToroidal; j++) {
      const phi = startAngle + (j / numToroidal) * sweepAngle;
      const cosPhi = Math.cos(phi);
      const sinPhi = Math.sin(phi);

      for (let i = 0; i <= numPoloidal; i++) {
        const theta = (i / numPoloidal) * Math.PI * 2;

        const pOut = getProfile(theta, a, b);
        outerPos.push(pOut.r * cosPhi, pOut.y, pOut.r * sinPhi);

        const noX = Math.cos(theta) * cosPhi;
        const noY = Math.sin(theta);
        const noZ = Math.cos(theta) * sinPhi;
        outerNorm.push(noX, noY, noZ);

        const pIn = getProfile(theta, a - thick, b - thick);
        innerPos.push(pIn.r * cosPhi, pIn.y, pIn.r * sinPhi);
        innerNorm.push(-noX, -noY, -noZ);
      }
    }

    for (let j = 0; j < numToroidal; j++) {
      for (let i = 0; i < numPoloidal; i++) {
        const p1 = j * (numPoloidal + 1) + i;
        const p2 = p1 + 1;
        const p3 = (j + 1) * (numPoloidal + 1) + i;
        const p4 = p3 + 1;

        indOuter.push(p1, p3, p2, p2, p3, p4);
        indInner.push(p1, p2, p3, p2, p4, p3);
      }
    }

    outerGeo.setAttribute('position', new THREE.Float32BufferAttribute(outerPos, 3));
    outerGeo.setAttribute('normal', new THREE.Float32BufferAttribute(outerNorm, 3));
    outerGeo.setIndex(indOuter);

    innerGeo.setAttribute('position', new THREE.Float32BufferAttribute(innerPos, 3));
    innerGeo.setAttribute('normal', new THREE.Float32BufferAttribute(innerNorm, 3));
    innerGeo.setIndex(indInner);

    const outerMesh = new THREE.Mesh(outerGeo, this.matVesselOuter);
    outerMesh.castShadow = true;
    outerMesh.receiveShadow = true;
    targetGroup.add(outerMesh);

    const innerMesh = new THREE.Mesh(innerGeo, this.matVesselInner);
    innerMesh.receiveShadow = true;
    targetGroup.add(innerMesh);

    // End-caps closing the sliced vessel wall in cross-section mode
    if (addEndCaps) {
      for (const j of [0, numToroidal]) {
        const phi = startAngle + (j / numToroidal) * sweepAngle;
        const cosPhi = Math.cos(phi);
        const sinPhi = Math.sin(phi);

        const capGeo = new THREE.BufferGeometry();
        const capPos = [];
        const capNorm = [];
        const capInd = [];

        // Outward face normal pointing into the open cutaway
        const fnX = (j === 0) ? sinPhi : -sinPhi;
        const fnZ = (j === 0) ? -cosPhi : cosPhi;

        for (let i = 0; i <= numPoloidal; i++) {
          const theta = (i / numPoloidal) * Math.PI * 2;
          const pOut = getProfile(theta, a, b);
          const pIn = getProfile(theta, a - thick, b - thick);

          capPos.push(pOut.r * cosPhi, pOut.y, pOut.r * sinPhi);
          capPos.push(pIn.r * cosPhi, pIn.y, pIn.r * sinPhi);
          capNorm.push(fnX, 0, fnZ, fnX, 0, fnZ);
        }

        for (let i = 0; i < numPoloidal; i++) {
          const v1 = i * 2, v2 = v1 + 1, v3 = (i + 1) * 2, v4 = v3 + 1;
          if (j === 0) {
            capInd.push(v1, v2, v3, v2, v4, v3);
          } else {
            capInd.push(v1, v3, v2, v2, v3, v4);
          }
        }

        capGeo.setAttribute('position', new THREE.Float32BufferAttribute(capPos, 3));
        capGeo.setAttribute('normal', new THREE.Float32BufferAttribute(capNorm, 3));
        capGeo.setIndex(capInd);

        const capMesh = new THREE.Mesh(capGeo, this.matCutRim);
        targetGroup.add(capMesh);
      }
    }
  }

  buildTFCoils() {
    // Exactly 10 major toroidal coils (clean, well-separated, never tangled!)
    const totalCoils = 10;
    const R0 = 2.40;
    const aCoil = 1.38;
    const bCoil = 1.78;

    // Single D-shaped coil loop path in the X-Y plane (positive X)
    const points = [];
    const numPts = 44;
    for (let i = 0; i <= numPts; i++) {
      const theta = (i / numPts) * Math.PI * 2;
      const r = R0 + aCoil * Math.cos(theta + 0.30 * Math.sin(theta));
      const y = bCoil * Math.sin(theta);
      points.push(new THREE.Vector3(r, y, 0));
    }
    const coilPath = new THREE.CatmullRomCurve3(points, true);
    // Restrained tube thickness (0.058)
    const coilGeo = new THREE.TubeGeometry(coilPath, 56, 0.058, 8, true);

    for (let i = 0; i < totalCoils; i++) {
      const phi = (i / totalCoils) * Math.PI * 2;
      const deg = Math.round((phi * 180 / Math.PI)) % 360;

      const coilMesh = new THREE.Mesh(coilGeo, this.matTFCoil);
      // NOTE: Three.js rotation.y is clockwise, so -phi maps (x, 0) to (x*cos(phi), x*sin(phi))
      coilMesh.rotation.y = -phi;
      coilMesh.castShadow = true;

      // Add to full 3D group
      this.tfFullGroup.add(coilMesh.clone());

      // In Cross-Section mode: ONLY include coils that lie inside the rear shell region [150 deg, 330 deg]!
      // This strictly omits all coils in the front [330 deg, 150 deg] facing the camera.
      if (deg >= 150 && deg <= 330) {
        this.tfSectionGroup.add(coilMesh);
      }
    }
    this.tfFullGroup.visible = false;
  }

  buildPFCoils(startAngle, sweepAngle) {
    // Exactly 4 outer structural coils nestled cleanly around the exterior of the vessel:
    // 2 upper outer shoulders, 2 lower outer shoulders
    const pfSpecs = [
      { r: 3.35, y: 1.15, tube: 0.055 },
      { r: 2.30, y: 1.70, tube: 0.052 },
      { r: 2.30, y: -1.70, tube: 0.052 },
      { r: 3.35, y: -1.15, tube: 0.055 }
    ];

    for (const spec of pfSpecs) {
      // In Section mode: build curve matching the rear shell arc
      const ptsSec = [];
      const numPts = 36;
      for (let i = 0; i <= numPts; i++) {
        const phi = startAngle + (i / numPts) * sweepAngle;
        ptsSec.push(new THREE.Vector3(spec.r * Math.cos(phi), spec.y, spec.r * Math.sin(phi)));
      }
      const pathSec = new THREE.CatmullRomCurve3(ptsSec, false);
      const geoSec = new THREE.TubeGeometry(pathSec, 36, spec.tube, 8, false);
      const meshSec = new THREE.Mesh(geoSec, this.matPFCoil);
      this.vesselSectionGroup.add(meshSec);

      // In full 3D mode: full 360 circle
      const geoFull = new THREE.TorusGeometry(spec.r, spec.tube, 8, 48, Math.PI * 2);
      geoFull.rotateX(Math.PI / 2);
      const meshFull = new THREE.Mesh(geoFull, this.matPFCoil);
      meshFull.position.y = spec.y;
      this.vesselFullGroup.add(meshFull);
    }
  }

  buildPlasma() {
    // PRIMARY FOCUS: Glowing volumetric toroidal plasma volume with radial opacity & emissive color gradient
    this.plasmaGroup = new THREE.Group();
    this.scene.add(this.plasmaGroup);

    this.plasmaMajorRadius = 2.40;
    this.plasmaBaseMinorRadius = 0.48; // Plasma boundary radius (~42% of vessel volume)

    // 1. Bright Core Torus (85–100% opacity, incandescent white/yellow core)
    this.plasmaCoreGeo = new THREE.TorusGeometry(this.plasmaMajorRadius, this.plasmaBaseMinorRadius * 0.38, 36, 120);
    this.plasmaCoreGeo.rotateX(Math.PI / 2);
    this.plasmaCoreMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      emissive: 0xfef08a,     // Pale incandescent core
      emissiveIntensity: 2.2,
      transparent: true,
      opacity: 0.92,          // 85–100% opacity
      roughness: 0.15,
      depthWrite: false
    });
    this.plasmaCore = new THREE.Mesh(this.plasmaCoreGeo, this.plasmaCoreMat);
    this.plasmaCore.renderOrder = 4;
    this.plasmaGroup.add(this.plasmaCore);

    // 2. Middle Layer Torus (55–75% opacity, warm golden yellow)
    this.plasmaMidGeo = new THREE.TorusGeometry(this.plasmaMajorRadius, this.plasmaBaseMinorRadius * 0.70, 36, 120);
    this.plasmaMidGeo.rotateX(Math.PI / 2);
    this.plasmaMidMat = new THREE.MeshStandardMaterial({
      color: 0xfde047,        // Luminous yellow
      emissive: 0xf59e0b,     // Golden amber emissive
      emissiveIntensity: 1.6,
      transparent: true,
      opacity: 0.65,          // 55–75% opacity
      roughness: 0.25,
      depthWrite: false,
      side: THREE.DoubleSide
    });
    this.plasmaMid = new THREE.Mesh(this.plasmaMidGeo, this.plasmaMidMat);
    this.plasmaMid.renderOrder = 5;
    this.plasmaGroup.add(this.plasmaMid);

    // 3. Outer Edge Mantle (15–40% opacity, vibrant orange)
    this.plasmaOuterGeo = new THREE.TorusGeometry(this.plasmaMajorRadius, this.plasmaBaseMinorRadius, 36, 120);
    this.plasmaOuterGeo.rotateX(Math.PI / 2);
    this.plasmaOuterMat = new THREE.MeshStandardMaterial({
      color: 0xf97316,        // Plasma orange
      emissive: 0xea580c,     // Deep warm orange
      emissiveIntensity: 1.1,
      transparent: true,
      opacity: 0.28,          // 15–40% opacity
      roughness: 0.35,
      depthWrite: false,
      side: THREE.DoubleSide
    });
    this.plasmaOuter = new THREE.Mesh(this.plasmaOuterGeo, this.plasmaOuterMat);
    this.plasmaOuter.renderOrder = 6;
    this.plasmaGroup.add(this.plasmaOuter);

    // 4. Subtle Pink/Orange Edge Boundary
    this.plasmaEdgeGeo = new THREE.TorusGeometry(this.plasmaMajorRadius, this.plasmaBaseMinorRadius * 1.14, 30, 96);
    this.plasmaEdgeGeo.rotateX(Math.PI / 2);
    this.plasmaEdgeMat = new THREE.MeshBasicMaterial({
      color: 0xf43f5e,        // Subtle rose / pink-orange edge
      transparent: true,
      opacity: 0.22,          // Edge falloff
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide
    });
    this.plasmaEdge = new THREE.Mesh(this.plasmaEdgeGeo, this.plasmaEdgeMat);
    this.plasmaEdge.renderOrder = 7;
    this.plasmaGroup.add(this.plasmaEdge);

    // 5. Soft Glow Halo (Atmospheric coronal glow around the plasma)
    this.plasmaHaloGeo = new THREE.TorusGeometry(this.plasmaMajorRadius, this.plasmaBaseMinorRadius * 1.30, 26, 80);
    this.plasmaHaloGeo.rotateX(Math.PI / 2);
    this.plasmaHaloMat = new THREE.MeshBasicMaterial({
      color: 0xfb7185,        // Soft pink/orange corona
      transparent: true,
      opacity: 0.14,          // Very soft diffuse aura
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide
    });
    this.plasmaHalo = new THREE.Mesh(this.plasmaHaloGeo, this.plasmaHaloMat);
    this.plasmaHalo.renderOrder = 8;
    this.plasmaGroup.add(this.plasmaHalo);

    this.setPlasmaVisibility(false);
  }

  buildFieldLines() {
    // 1. Group for Cross-Section View: Helical field lines in cutaway chamber + poloidal flux contours in cut planes
    this.fieldSectionGroup = new THREE.Group();
    this.scene.add(this.fieldSectionGroup);

    // 2. Group for 3D View: Full 360 helical field cage around the toroidal chamber
    this.fieldFullGroup = new THREE.Group();
    this.fieldFullGroup.visible = false;
    this.scene.add(this.fieldFullGroup);

    // Luminous cyan/blue thin line material (subtle glow, semi-transparent)
    this.fieldLineMat = new THREE.LineBasicMaterial({
      color: 0x38bdf8,       // Blue / cyan 400
      transparent: true,
      opacity: 0.85,
      depthWrite: false,
      depthTest: true
    });

    // 3D View line material: semi-transparent glowing overlay with depth-aware vertex luminosity
    this.fieldLineMat3D = new THREE.LineBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: 0.75,
      depthWrite: false,
      depthTest: false
    });

    this.numFieldLines = 12;
    this.sectionHelicalLines = [];
    this.fullHelicalLines = [];
    this.poloidalFluxLines = [];

    // Cutaway angles matching the vacuum vessel
    this.vesselStartAngle = (140 * Math.PI) / 180;
    this.vesselSweepAngle = (200 * Math.PI) / 180;

    // Cross-Section Helical Lines (wrapping plasma strictly inside the rear cutaway vessel [140 deg, 340 deg])
    for (let k = 0; k < this.numFieldLines; k++) {
      const geo = new THREE.BufferGeometry();
      const line = new THREE.Line(geo, this.fieldLineMat);
      line.renderOrder = 10;
      this.fieldSectionGroup.add(line);
      this.sectionHelicalLines.push(line);
    }

    // Poloidal flux loops in the cross-sectional cut planes (at 140 deg and 340 deg)
    const cutAngles = [
      this.vesselStartAngle,
      this.vesselStartAngle + this.vesselSweepAngle
    ];
    const fluxRadii = [0.24, 0.38, 0.52]; // Nested magnetic flux surfaces
    for (const phiCut of cutAngles) {
      for (const rFlux of fluxRadii) {
        const pts = [];
        const steps = 44;
        for (let i = 0; i <= steps; i++) {
          const th = (i / steps) * Math.PI * 2;
          const r = this.plasmaMajorRadius + rFlux * Math.cos(th + 0.22 * Math.sin(th));
          const y = rFlux * 1.25 * Math.sin(th);
          pts.push(new THREE.Vector3(r * Math.cos(phiCut), y, r * Math.sin(phiCut)));
        }
        const geo = new THREE.BufferGeometry().setFromPoints(pts);
        const loop = new THREE.Line(geo, this.fieldLineMat);
        loop.renderOrder = 10;
        this.fieldSectionGroup.add(loop);
        this.poloidalFluxLines.push(loop);
      }
    }

    // 3D Full Helical Lines (full 360-degree helical field structure around the toroidal chamber)
    for (let k = 0; k < this.numFieldLines; k++) {
      const geo = new THREE.BufferGeometry();
      const line = new THREE.Line(geo, this.fieldLineMat3D);
      line.renderOrder = 20;
      this.fieldFullGroup.add(line);
      this.fullHelicalLines.push(line);
    }

    // Initialize with default Bt=3.6 T, Ip=1.2 MA
    this.updateFieldLineGeometries(3.6, 1.2);
  }

  updateFieldLineGeometries(bt, ip) {
    if (!this.sectionHelicalLines || !this.fullHelicalLines) return;

    const safeBt = Math.max(0.1, Number(bt) || 3.0);
    const safeIp = Math.max(0.0, Number(ip) || 0.0);

    // Physics connection:
    // Toroidal field (Bt): increases toroidal component -> lines become more toroidally oriented.
    // Plasma current (Ip): increases poloidal component -> lines become more tightly wound / helical.
    const pitch = 0.22 + (safeIp / (safeBt + 0.35)) * 0.65;
    this.currentPitch = pitch;

    const stepsSec = 72;
    const stepsFull = 120;

    // 1. Cross-Section Helical Lines (nested flux surfaces: internal lines threading plasma + outer cage)
    for (let k = 0; k < this.numFieldLines; k++) {
      const line = this.sectionHelicalLines[k];
      const theta0 = (k / this.numFieldLines) * Math.PI * 2;
      const pts = [];
      // Distribute streamlines: 4 internal lines threading through the plasma (r=0.38), 8 wrapping around (r=0.52)
      const rFlux = (k % 3 === 0) ? 0.38 : 0.52;

      for (let i = 0; i <= stepsSec; i++) {
        const u = i / stepsSec;
        const phi = this.vesselStartAngle + u * this.vesselSweepAngle;
        const theta = theta0 + u * this.vesselSweepAngle * pitch;

        const r = this.plasmaMajorRadius + rFlux * Math.cos(theta + 0.22 * Math.sin(theta));
        const y = rFlux * 1.25 * Math.sin(theta);
        pts.push(new THREE.Vector3(r * Math.cos(phi), y, r * Math.sin(phi)));
      }
      line.geometry.setFromPoints(pts);
    }

    // 2. 3D Full Helical Lines (depth-aware vertex shading: foreground lines are clear & crisp)
    const camDirX = 0.50, camDirZ = 0.86; // Direction towards camera azimuth ~60 deg
    for (let k = 0; k < this.numFieldLines; k++) {
      const line = this.fullHelicalLines[k];
      const theta0 = (k / this.numFieldLines) * Math.PI * 2;
      const pts = [];
      const colors = [];
      const rFlux = (k % 3 === 0) ? 0.38 : 0.52;

      for (let i = 0; i <= stepsFull; i++) {
        const u = i / stepsFull;
        const phi = u * Math.PI * 2;
        const theta = theta0 + phi * pitch;

        const r = this.plasmaMajorRadius + rFlux * Math.cos(theta + 0.22 * Math.sin(theta));
        const y = rFlux * 1.25 * Math.sin(theta);
        const x = r * Math.cos(phi);
        const z = r * Math.sin(phi);

        pts.push(new THREE.Vector3(x, y, z));

        // Surface-normal dot product with camera direction:
        // Only points on the outer surface of the torus facing the camera are rendered.
        // This ensures a clean, single-layer set of parallel helices with ZERO diamond mesh or cross-hatching.
        const nx = Math.cos(theta) * Math.cos(phi);
        const ny = Math.sin(theta);
        const nz = Math.cos(theta) * Math.sin(phi);
        const normalFacing = nx * camDirX + ny * 0.46 + nz * camDirZ;

        const brightness = (normalFacing <= 0.05) ? 0.0 : Math.min(1.0, (normalFacing - 0.05) / 0.55);
        colors.push(0.22 * brightness, 0.74 * brightness, 0.97 * brightness);
      }
      line.geometry.setFromPoints(pts);
      line.geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
    }
  }

  buildParticles() {
    this.particlesGroup = new THREE.Group();
    this.scene.add(this.particlesGroup);

    // 24 glowing markers smoothly drifting along the magnetic field lines
    const count = 24;
    const positions = new Float32Array(count * 3);
    this.particleData = [];

    for (let i = 0; i < count; i++) {
      const lineIdx = i % this.numFieldLines;
      const u = (Math.floor(i / this.numFieldLines) * 0.45 + (i * 0.17)) % 1.0;
      const speed = 0.0028 + (i % 3) * 0.0008; // Calm, steady drift

      this.particleData.push({ lineIdx, u, speed });
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

    const mat = new THREE.PointsMaterial({
      color: 0x67e8f9,       // Luminous cyan 300
      size: 0.046,
      transparent: true,
      opacity: 0.75,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });

    this.particleSystem = new THREE.Points(geo, mat);
    this.particlesGroup.add(this.particleSystem);
  }

  setPlasmaVisibility(visible) {
    this.plasmaGroup.visible = visible;
    if (!visible) {
      this.plasmaLight.intensity = 0;
    }
  }

  setViewMode(mode) {
    this.viewMode = mode;
    const isSection = (mode === 'section');
    this.vesselSectionGroup.visible = isSection;
    this.tfSectionGroup.visible = isSection;
    this.vesselFullGroup.visible = !isSection;
    this.tfFullGroup.visible = !isSection;

    // Show corresponding field line structure:
    // Cross-section: helical lines in cutaway chamber + poloidal flux contours in cut planes
    // 3D View: full 360 helical field cage around the toroidal chamber
    if (this.fieldSectionGroup) {
      this.fieldSectionGroup.visible = this.showFieldLines && isSection;
    }
    if (this.fieldFullGroup) {
      this.fieldFullGroup.visible = this.showFieldLines && !isSection;
    }
  }

  setFieldLinesVisible(visible) {
    this.showFieldLines = visible;
    const isSection = (this.viewMode === 'section');
    if (this.fieldSectionGroup) this.fieldSectionGroup.visible = visible && isSection;
    if (this.fieldFullGroup) this.fieldFullGroup.visible = visible && !isSection;
  }

  setParticlesVisible(visible) {
    this.showParticles = visible;
    this.particlesGroup.visible = visible;
  }

  resetCamera() {
    this.camera.position.copy(this.defaultCamPos);
    this.controls.target.copy(this.defaultTarget);
    this.controls.update();
  }

  updateState(s) {
    if (!s) return;
    this.simState = s;

    // Coil energization feedback for VACUUM state
    if (this.matTFCoil) {
      const tfEnergized = s.toroidal_field > 0.1;
      this.matTFCoil.emissiveIntensity = tfEnergized ? 0.35 : 0.10;
    }

    const hasPlasma = (s.density > 0.005 || s.temperature > 0.01 || s.plasma_current > 10e3) && s.running;
    this.setPlasmaVisibility(hasPlasma);

    if (hasPlasma) {
      const tempNorm = Math.min((s.temperature || 0) / 15, 1.0);
      const densNorm = Math.min((s.density || 0) / 5, 1.0);
      const confNorm = Math.min(1.0, Math.max(0.2, s.confinement_quality ?? 0.5));

      // 1. Plasma Position Displacement (ΔR, ΔZ)
      const dx = (s.position_horizontal || 0) * 1.5;
      const dy = (s.position_vertical || 0) * 1.5;
      this.plasmaGroup.position.set(dx, dy, 0);

      // 2. Plasma Dimensions: Smoothly expands with density and confinement
      const sizeScale = (0.75 + 0.25 * densNorm) * (0.80 + 0.20 * confNorm);
      const elongY = 1.20 * sizeScale; // Poloidal vertical elongation
      this.plasmaCore.scale.set(1, elongY, 1);
      this.plasmaMid.scale.set(1, elongY, 1);
      this.plasmaOuter.scale.set(1, elongY, 1);
      this.plasmaEdge.scale.set(1, elongY, 1);
      this.plasmaHalo.scale.set(1, elongY, 1);

      // 3. Emissive Hot-Plasma Gradient:
      // white/yellow core -> yellow -> orange -> subtle pink/orange edge
      let coreColor, midColor, outerColor, edgeColor;
      if (tempNorm < 0.20) {
        // Cold ionization: pale incandescent yellow core, warm yellow mid, soft orange outer, pink edge
        coreColor = new THREE.Color(0xfef08a);
        midColor = new THREE.Color(0xeab308);
        outerColor = new THREE.Color(0xf97316);
        edgeColor = new THREE.Color(0xf43f5e);
      } else if (tempNorm < 0.65) {
        // Warm Ohmic: brilliant incandescent white/yellow core, glowing amber-yellow mid, radiant orange outer, pink/orange edge
        coreColor = new THREE.Color(0xfffbeb);
        midColor = new THREE.Color(0xf59e0b);
        outerColor = new THREE.Color(0xea580c);
        edgeColor = new THREE.Color(0xf43f5e);
      } else {
        // High-temperature thermonuclear: white-hot core, vivid yellow mid, intense orange outer, radiant pink/orange edge
        coreColor = new THREE.Color(0xffffff);
        midColor = new THREE.Color(0xfde047);
        outerColor = new THREE.Color(0xf97316);
        edgeColor = new THREE.Color(0xfb7185);
      }

      this.plasmaCoreMat.emissive.copy(coreColor);
      this.plasmaMidMat.emissive.copy(midColor);
      this.plasmaOuterMat.emissive.copy(outerColor);
      this.plasmaEdgeMat.color.copy(edgeColor);
      this.plasmaHaloMat.color.copy(edgeColor);

      // Radial opacity gradient strictly adhering to requirements:
      // bright core: 85–100% opacity
      // middle: 55–75%
      // outer edge: 15–40%
      this.plasmaCoreMat.opacity = Math.min(0.96, Math.max(0.85, 0.88 + 0.08 * densNorm));
      this.plasmaMidMat.opacity = Math.min(0.74, Math.max(0.55, 0.60 + 0.12 * densNorm));
      this.plasmaOuterMat.opacity = Math.min(0.38, Math.max(0.18, 0.24 + 0.12 * densNorm));
      this.plasmaEdgeMat.opacity = Math.min(0.26, Math.max(0.14, 0.18 + 0.06 * densNorm));
      this.plasmaHaloMat.opacity = Math.min(0.18, Math.max(0.10, 0.12 + 0.04 * densNorm));

      const fusionNorm = Math.min(1.0, (s.fusion_power || 0) / 20e6);
      const intensity = 1.0 + 1.4 * tempNorm + 1.2 * fusionNorm;
      this.plasmaCoreMat.emissiveIntensity = intensity * 1.35;
      this.plasmaMidMat.emissiveIntensity = intensity * 1.0;
      this.plasmaOuterMat.emissiveIntensity = intensity * 0.75;

      // Center point light
      this.plasmaLight.position.set(dx, dy, 0);
      this.plasmaLight.color.copy(outerColor);
      this.plasmaLight.intensity = Math.min(5.5, 0.6 + 2.8 * tempNorm + 2.0 * fusionNorm);

      // 4. Subtle Stability Oscillation (slight, never random flickering!)
      if (s.stability < 0.50) {
        const wobble = (0.50 - s.stability) * 0.05;
        const wx = Math.sin(this.animTime * 12) * wobble;
        const wy = Math.cos(this.animTime * 9) * wobble * 0.7;
        this.plasmaGroup.position.set(dx + wx, dy + wy, 0);
      }
    }

    // 5. Magnetic Field Line Intensity & Geometry Physics Response
    if (this.showFieldLines) {
      const rawIp = Number(s.plasma_current) || 0;
      const ipVal = rawIp > 1000 ? rawIp / 1e6 : rawIp; // Convert A to MA (e.g. 800,000 A -> 0.8 MA)
      const btVal = (s.toroidal_field !== undefined && s.toroidal_field !== null) ? Number(s.toroidal_field) : 3.0;
      this.updateFieldLineGeometries(btVal, ipVal);

      const btNorm = Math.min(btVal / 4.0, 1.0);
      const ipNorm = Math.min(ipVal / 2.0, 1.0);
      if (this.fieldLineMat) {
        this.fieldLineMat.opacity = Math.max(0.60, Math.min(0.90, 0.65 + 0.18 * btNorm + 0.10 * ipNorm));
      }
      if (this.fieldLineMat3D) {
        this.fieldLineMat3D.opacity = Math.max(0.65, Math.min(0.95, 0.70 + 0.18 * btNorm + 0.10 * ipNorm));
      }
    }
  }

  setupResize() {
    this.resizeObserver = new ResizeObserver(() => {
      this.width = this.container.clientWidth;
      this.height = this.container.clientHeight;
      if (this.width > 0 && this.height > 0) {
        this.camera.aspect = this.width / this.height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(this.width, this.height);
      }
    });
    this.resizeObserver.observe(this.container);
  }

  animate() {
    requestAnimationFrame(() => this.animate());

    this.animTime += 0.016;

    // Smooth OrbitControls damping
    this.controls.update();

    // Calm, stable field lines: lines remain fixed in the machine reference frame (no aggressive spinning)

    // Slowly animate particles/markers along the field lines if enabled
    if (this.showParticles && this.particleSystem && this.simState && this.simState.running) {
      const posAttr = this.particleSystem.geometry.attributes.position;
      const positions = posAttr.array;
      const count = this.particleData.length;
      const isSection = (this.viewMode === 'section');
      const pitch = this.currentPitch || 0.42;

      for (let i = 0; i < count; i++) {
        const p = this.particleData[i];
        p.u = (p.u + p.speed) % 1.0;

        const theta0 = (p.lineIdx / this.numFieldLines) * Math.PI * 2;
        let phi, theta;
        const rFlux = (p.lineIdx % 3 === 0) ? 0.38 : 0.52;

        if (isSection) {
          phi = this.vesselStartAngle + p.u * this.vesselSweepAngle;
          theta = theta0 + p.u * this.vesselSweepAngle * pitch;
        } else {
          phi = p.u * Math.PI * 2;
          theta = theta0 + phi * pitch;
        }

        const r = this.plasmaMajorRadius + rFlux * Math.cos(theta + 0.22 * Math.sin(theta));
        const y = rFlux * 1.25 * Math.sin(theta);

        positions[i * 3 + 0] = r * Math.cos(phi);
        positions[i * 3 + 1] = y;
        positions[i * 3 + 2] = r * Math.sin(phi);
      }
      posAttr.needsUpdate = true;
    }

    this.renderer.render(this.scene, this.camera);
  }
}
