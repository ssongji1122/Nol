# NOL Motion Patterns Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Replace the 3 motion pattern drawing routines in `nol_motion_v2.html` to match the actual NOL pattern images, with a ball that travels inside each pattern's path.

**Architecture:** Keep the existing control panel, state management, GIF recording, and render loop from `nol_motion_v2.html`. Replace only the drawing functions (`drawBackground`, pattern-specific draw code, `getBarHeights`, ball rendering) and update theme presets to match the white/light backgrounds of the original patterns.

**Tech Stack:** Vanilla Canvas 2D API, existing GIF.js integration

**Reference Images:**
- `BBB/NOP_pattern_1.png` — N-Wave: blue gradient N/W curved strokes on white BG, small ball
- `BBB/NOL_pattern_2.png` — Vertical: blue gradient vertical capsule bars on white BG, ball at bar top
- `BBB/NOL_pattern_3.png` — Horizontal: mint/green gradient horizontal capsule bars + dots in 3-row grid on white BG

---

### Task 1: Update Theme Presets & Background

**Files:**
- Modify: `nol_motion_v2.html:440-485` (state + themes)
- Modify: `nol_motion_v2.html:514-540` (drawBackground)

**Step 1: Update theme presets to match pattern images**

Replace the `themes` object and default `state.colors`:

```javascript
const themes = {
  blue: {
    bgTop: '#ffffff',
    bgBottom: '#ffffff',
    barTopColor: '#0038F2',
    barBottomColor: '#b8d4ff',
  },
  pink: {
    bgTop: '#ffffff',
    bgBottom: '#f8f0f5',
    barTopColor: '#FF00CC',
    barBottomColor: '#ffb8e6',
  },
  teal: {
    bgTop: '#ffffff',
    bgBottom: '#ffffff',
    barTopColor: '#00D4A0',
    barBottomColor: '#b8fff0',
  }
};
```

Update default state colors to match blue theme (white BG).

**Step 2: Verify background renders as white**

Open `nol_motion_v2.html` in browser, confirm background is white.

**Step 3: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: update theme presets to white backgrounds matching pattern images"
```

---

### Task 2: Implement Pattern 2 — Vertical Capsule Bars

**Files:**
- Modify: `nol_motion_v2.html:648-698` (getBarHeights → replace vertical case)
- Modify: `nol_motion_v2.html:720-755` (render loop → bar drawing)

**Why Pattern 2 first:** It's closest to the existing implementation (vertical bars already exist). This gives us a working reference before tackling the harder patterns.

**Step 1: Update the vertical bar layout to match Pattern 2 image**

The pattern image shows ~7 vertical capsule bars with varying heights, progressively taller from left to right, with the rightmost bar being tallest. Bars have:
- Blue-to-light-blue vertical gradient (top = dark blue `#0038F2`, bottom fades to near-white)
- Round caps (capsule shape) — already implemented in `drawCapsuleBar`
- Bottom edges fade out (gradient alpha → 0 at bottom)

Update `getBarHeights` vertical case to produce a static height pattern matching the image, with subtle bounce animation:

```javascript
case 'vertical': {
  // Base heights matching pattern image (left to right, progressively taller)
  const basePattern = [0.35, 0.30, 0.40, 0.38, 0.55, 0.60, 0.50];
  const count = Math.min(n, basePattern.length);
  for (let i = 0; i < n; i++) {
    const base = i < basePattern.length ? basePattern[i] : 0.4;
    const phase = i * (Math.PI * 2 / n);
    const bounce = Math.sin(t * 2.5 + phase) * 0.08 * amp
                 + Math.sin(t * 4.1 + phase * 1.3) * 0.04 * amp;
    heights.push(Math.max(0.15, base + bounce));
  }
  break;
}
```

**Step 2: Update bar gradient to fade bottom to transparent**

Modify `buildBarGradient` to add alpha fadeout at bottom:

```javascript
function buildBarGradient(ctx, yTop, yBottom, alpha) {
  const tc = hexToRgb(state.colors.barTopColor);
  const bc = hexToRgb(state.colors.barBottomColor);
  const bodyGrad = ctx.createLinearGradient(0, yTop, 0, yBottom);
  bodyGrad.addColorStop(0, `rgba(${tc.r},${tc.g},${tc.b},${alpha})`);
  bodyGrad.addColorStop(0.6, `rgba(${bc.r},${bc.g},${bc.b},${alpha * 0.7})`);
  bodyGrad.addColorStop(1, `rgba(${bc.r},${bc.g},${bc.b},${alpha * 0.05})`);
  return bodyGrad;
}
```

**Step 3: Update ball to bounce along bar tops**

In the render loop, update ball logic so it:
- Moves left-to-right across bar tops (horizontal travel)
- At each bar, dips down inside the bar then bounces back up to the top
- Ball size = slightly smaller than bar width

```javascript
// Ball for vertical pattern: travels along bar tops with bounce
const ballRadius = barW * 0.5;
const ballCycleTime = 6; // seconds for full left-to-right pass
const ballProgress = ((time / ballCycleTime) % 1); // 0..1
const ballPos = ballProgress * (n - 1);
const ballIdx = Math.floor(ballPos);
const ballFrac = ballPos - ballIdx;
const nextIdx = Math.min(ballIdx + 1, n - 1);

// X: interpolate between bar centers
const ballCx = startX + (ballIdx + ballFrac) * (barW + gap);

// Y: bounce down into bar then back up at each bar
const barTopY1 = baseY - heights[ballIdx] * maxBarH;
const barTopY2 = baseY - heights[nextIdx] * maxBarH;
const interpTopY = barTopY1 + (barTopY2 - barTopY1) * ballFrac;
// Parabolic dip: ball goes into bar at mid-transition
const dipDepth = barW * 2;
const dipCurve = 4 * ballFrac * (1 - ballFrac); // 0→1→0 parabola
const ballCy = interpTopY - ballRadius + dipCurve * dipDepth;
```

**Step 4: Verify in browser**

Open file, select "Vertical" motion, confirm:
- Bars match pattern image layout
- Ball bounces along bar tops
- Bottom of bars fades out

**Step 5: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Pattern 2 vertical bars matching reference image"
```

---

### Task 3: Implement Pattern 1 — N-Wave Curved Strokes

**Files:**
- Modify: `nol_motion_v2.html` — add new `drawNWavePath()` function
- Modify: `nol_motion_v2.html` — update render loop for nwave case

**This is the most complex pattern.** The original image shows thick curved strokes forming an N/W shape — NOT straight bars.

**Step 1: Define the N-wave path as a series of cubic bezier curves**

Analyze the pattern image: two large N/W-shaped strokes (one darker blue in back, one lighter blue in front), each made of connected curves. The path goes:
- Down from top-left
- Sharp V at bottom
- Up to top-center
- Sharp V at bottom-right
- Up to top-right

Create a path definition function:

```javascript
function getNWavePath(w, h, t) {
  // Main N/W path points (normalized 0-1 coordinates)
  // Two strokes offset from each other
  const amp = state.amplitude / 100;
  const wobble = Math.sin(t * 1.5) * 0.02 * amp;

  // Stroke 1 (back, darker/larger)
  const path1 = [
    { x: -0.05, y: 0.15 + wobble },      // start top-left (off canvas)
    { x: 0.15,  y: 0.75 - wobble },       // down to V bottom
    { x: 0.35,  y: 0.10 + wobble },       // up to peak
    { x: 0.55,  y: 0.80 - wobble },       // down to V bottom
    { x: 0.75,  y: 0.15 + wobble },       // up to peak
    { x: 0.95,  y: 0.70 - wobble },       // down (off canvas)
  ];

  // Stroke 2 (front, lighter/smaller, offset down-right)
  const path2 = path1.map(p => ({
    x: p.x + 0.08,
    y: p.y + 0.15,
  }));

  return { path1, path2 };
}
```

**Step 2: Draw thick gradient stroke along path**

```javascript
function drawThickCurvePath(points, strokeWidth, t) {
  const tc = hexToRgb(state.colors.barTopColor);
  const bc = hexToRgb(state.colors.barBottomColor);
  const alpha = state.barAlpha / 100;

  // Convert normalized points to canvas coordinates
  const pts = points.map(p => ({ x: p.x * W, y: p.y * H }));

  // Draw thick path using lineCap round
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.lineWidth = strokeWidth;

  // Create gradient along the path
  const grad = ctx.createLinearGradient(0, 0, W, H);
  grad.addColorStop(0, `rgba(${tc.r},${tc.g},${tc.b},${alpha})`);
  grad.addColorStop(1, `rgba(${bc.r},${bc.g},${bc.b},${alpha * 0.3})`);
  ctx.strokeStyle = grad;

  // Draw smooth curve through points using quadratic bezier
  ctx.beginPath();
  ctx.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length - 1; i++) {
    const cpx = (pts[i].x + pts[i + 1].x) / 2;
    const cpy = (pts[i].y + pts[i + 1].y) / 2;
    ctx.quadraticCurveTo(pts[i].x, pts[i].y, cpx, cpy);
  }
  const last = pts[pts.length - 1];
  ctx.lineTo(last.x, last.y);
  ctx.stroke();
  ctx.restore();
}
```

**Step 3: Ball follows the N-wave path interior**

```javascript
function getBallPosOnPath(points, progress) {
  // progress: 0..1 along the path
  const totalSegments = points.length - 1;
  const segProgress = progress * totalSegments;
  const segIdx = Math.min(Math.floor(segProgress), totalSegments - 1);
  const segFrac = segProgress - segIdx;

  const p1 = points[segIdx];
  const p2 = points[segIdx + 1];

  // Simple lerp between points (could use bezier for smoother)
  return {
    x: (p1.x + (p2.x - p1.x) * segFrac) * W,
    y: (p1.y + (p2.y - p1.y) * segFrac) * H,
  };
}
```

Ball travels along path1 (the front stroke), with radius shrinking as path gets narrower:

```javascript
// In render loop, nwave case:
const { path1, path2 } = getNWavePath(W, H, time);
drawThickCurvePath(path2, barW * 1.4, time);  // back stroke (wider, lighter)
drawThickCurvePath(path1, barW, time);          // front stroke

const ballProgress = ((time * 0.15) % 1);
const ballPos = getBallPosOnPath(path1, ballProgress);
const tubeWidthAtPos = barW * (0.8 + 0.2 * Math.sin(ballProgress * Math.PI));
drawBall(ballPos.x, ballPos.y, tubeWidthAtPos * 0.4);
```

**Step 4: Update render loop to branch on motion type**

Replace the single bar-drawing loop with a switch on `state.motion`:

```javascript
switch (state.motion) {
  case 'nwave':
    drawNWavePattern(time);
    break;
  case 'vertical':
    drawVerticalPattern(time);
    break;
  case 'horizontal':
    drawHorizontalPattern(time);
    break;
}
```

Each function encapsulates its own bar/path drawing + ball logic.

**Step 5: Verify in browser**

- Select N-Wave → see two overlapping N/W curved strokes
- Ball travels along the front stroke left→right
- Strokes gently wobble

**Step 6: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Pattern 1 N-Wave curved strokes with ball path"
```

---

### Task 4: Implement Pattern 3 — Horizontal Capsules + Dots Grid

**Files:**
- Modify: `nol_motion_v2.html` — add `drawHorizontalPattern()` function

**Step 1: Analyze Pattern 3 layout**

From the image: 3 rows x 3-4 columns grid of:
- Horizontal capsule bars (rounded rectangles, varying widths)
- Circular dots (some small, some same size as bar height)
- Color: mint/green gradient (`#00D4A0` → fades to white/transparent)
- Layout is NOT diagonal — bars are purely horizontal

Grid rows at approximately y = 35%, 55%, 75% of canvas height.

**Step 2: Draw horizontal capsule bars**

```javascript
function drawHorizontalCapsule(cx, cy, width, barH) {
  const radius = barH / 2;
  if (width < barH) return;

  const tc = hexToRgb(state.colors.barTopColor);
  const bc = hexToRgb(state.colors.barBottomColor);
  const alpha = state.barAlpha / 100;
  const glowI = state.glow / 100;

  // Glow
  if (glowI > 0) {
    const glowR = barH * 1.5;
    const grad = ctx.createRadialGradient(cx, cy, radius, cx, cy, glowR);
    grad.addColorStop(0, `rgba(${tc.r},${tc.g},${tc.b},${glowI * 0.2})`);
    grad.addColorStop(1, `rgba(${tc.r},${tc.g},${tc.b},0)`);
    ctx.fillStyle = grad;
    ctx.fillRect(cx - width/2 - glowR, cy - glowR, width + glowR*2, glowR*2);
  }

  // Capsule body
  ctx.save();
  ctx.beginPath();
  const left = cx - width / 2;
  const right = cx + width / 2;
  const top = cy - radius;
  const bottom = cy + radius;
  ctx.arc(left + radius, cy, radius, Math.PI * 0.5, Math.PI * 1.5);
  ctx.lineTo(right - radius, top);
  ctx.arc(right - radius, cy, radius, Math.PI * 1.5, Math.PI * 0.5);
  ctx.lineTo(left + radius, bottom);
  ctx.closePath();

  // Horizontal gradient: solid → fade out
  const hGrad = ctx.createLinearGradient(left, 0, right, 0);
  hGrad.addColorStop(0, `rgba(${tc.r},${tc.g},${tc.b},${alpha})`);
  hGrad.addColorStop(0.5, `rgba(${bc.r},${bc.g},${bc.b},${alpha * 0.6})`);
  hGrad.addColorStop(1, `rgba(${bc.r},${bc.g},${bc.b},${alpha * 0.05})`);
  ctx.fillStyle = hGrad;
  ctx.fill();
  ctx.restore();
}
```

**Step 3: Define grid layout matching image**

```javascript
function drawHorizontalPattern(t) {
  drawBackground();
  const amp = state.amplitude / 100;
  const barH = state.barWidth * (W / 420) * 0.7;

  // 3 rows of elements: mix of capsules and dots
  const elements = [
    // Row 1 (y ~35%)
    { type: 'dot',  cx: 0.12, cy: 0.33, size: 0.06, phase: 0 },
    { type: 'bar',  cx: 0.32, cy: 0.33, w: 0.22, phase: 0.5 },
    { type: 'dot',  cx: 0.58, cy: 0.33, size: 0.05, phase: 1.0 },
    { type: 'bar',  cx: 0.82, cy: 0.33, w: 0.25, phase: 1.5 },
    // Row 2 (y ~52%)
    { type: 'bar',  cx: 0.18, cy: 0.52, w: 0.28, phase: 2.0 },
    { type: 'bar',  cx: 0.50, cy: 0.52, w: 0.15, phase: 2.5 },
    { type: 'bar',  cx: 0.78, cy: 0.52, w: 0.25, phase: 3.0 },
    // Row 3 (y ~71%)
    { type: 'bar',  cx: 0.15, cy: 0.71, w: 0.22, phase: 3.5 },
    { type: 'bar',  cx: 0.42, cy: 0.71, w: 0.20, phase: 4.0 },
    { type: 'bar',  cx: 0.65, cy: 0.71, w: 0.18, phase: 4.5 },
    { type: 'dot',  cx: 0.88, cy: 0.71, size: 0.04, phase: 5.0 },
  ];

  for (const el of elements) {
    const xShift = Math.sin(t * 1.8 + el.phase) * 0.03 * amp;
    if (el.type === 'bar') {
      const wStretch = el.w + Math.sin(t * 2.0 + el.phase) * 0.04 * amp;
      drawHorizontalCapsule(
        (el.cx + xShift) * W,
        el.cy * H,
        wStretch * W,
        barH
      );
    } else {
      const r = (el.size + Math.sin(t * 2.5 + el.phase) * 0.005 * amp) * W;
      drawBall((el.cx + xShift) * W, el.cy * H, r);
    }
  }

  // Ball: travels horizontally through bars, row by row
  const ballCycleTime = 8;
  const progress = ((time / ballCycleTime) % 1);
  // Map progress to path: row1 left→right, row2 right→left, row3 left→right
  const rowIdx = Math.floor(progress * 3);
  const rowProgress = (progress * 3) % 1;
  const rows = [0.33, 0.52, 0.71];
  const isReverse = rowIdx % 2 === 1;
  const xProgress = isReverse ? 1 - rowProgress : rowProgress;

  const ballX = (0.05 + xProgress * 0.9) * W;
  const ballY = rows[Math.min(rowIdx, 2)] * H;
  drawBall(ballX, ballY, barH * 0.55);

  drawNoise();
}
```

**Step 4: Verify in browser**

- Select "Horizontal" → see 3-row grid of horizontal capsules + dots
- Ball flows left→right→left across rows
- Mint/teal color scheme when teal theme selected

**Step 5: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Pattern 3 horizontal capsule grid with ball path"
```

---

### Task 5: Refactor Render Loop — Unified Pattern Dispatch

**Files:**
- Modify: `nol_motion_v2.html:700-770` (render function)

**Step 1: Extract each pattern into its own function**

Move all drawing logic into `drawNWavePattern(t)`, `drawVerticalPattern(t)`, `drawHorizontalPattern(t)`.

**Step 2: Clean up the render function**

```javascript
function render(timestamp) {
  if (!lastTime) lastTime = timestamp;
  const dt = (timestamp - lastTime) / 1000;
  lastTime = timestamp;
  if (!paused) time += dt * (state.speed / 50);

  // FPS counter
  frameCount++;
  fpsTime += dt;
  if (fpsTime >= 1) {
    document.getElementById('fps').textContent = Math.round(frameCount / fpsTime) + ' fps';
    frameCount = 0;
    fpsTime = 0;
  }

  // Dispatch to pattern
  switch (state.motion) {
    case 'nwave':      drawNWavePattern(time); break;
    case 'vertical':   drawVerticalPattern(time); break;
    case 'horizontal': drawHorizontalPattern(time); break;
  }

  // Recording
  if (recording && gif) {
    recFrameCount++;
    if (recFrameCount % 2 === 0) {
      gif.addFrame(ctx, { copy: true, delay: 42 });
    }
  }

  requestAnimationFrame(render);
}
```

**Step 3: Remove unused `getBarHeights` function** (replaced by per-pattern logic)

**Step 4: Verify all 3 patterns switch cleanly in browser**

Click each motion button, confirm:
- N-Wave: curved strokes + ball traveling along N path
- Vertical: capsule bars + ball bouncing along tops
- Horizontal: grid layout + ball flowing through rows

**Step 5: Commit**

```bash
git add nol_motion_v2.html
git commit -m "refactor: unify render loop with pattern dispatch, remove getBarHeights"
```

---

### Task 6: Auto-Switch Theme Colors Per Pattern

**Files:**
- Modify: `nol_motion_v2.html` — `setMotion()` function

**Step 1: Link motion selection to appropriate theme**

When user clicks a motion pattern, auto-apply the matching color scheme:

```javascript
function setMotion(name) {
  state.motion = name;
  document.querySelectorAll('.motion-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.motion === name);
  });

  // Auto-apply matching theme
  const motionThemeMap = {
    nwave: 'blue',
    vertical: 'blue',
    horizontal: 'teal',
  };
  setTheme(motionThemeMap[name]);
}
```

**Step 2: Verify theme auto-switches**

- Click N-Wave → blue theme (white BG, blue strokes)
- Click Vertical → blue theme
- Click Horizontal → teal theme (white BG, mint/green elements)

**Step 3: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: auto-switch theme when changing motion pattern"
```

---

### Task 7: Visual Polish — Match Pattern Images Exactly

**Files:**
- Modify: `nol_motion_v2.html` — fine-tune all drawing parameters

**Step 1: Compare each pattern side-by-side with reference images**

Open `BBB/NOP_pattern_1.png`, `BBB/NOL_pattern_2.png`, `BBB/NOL_pattern_3.png` alongside the live preview.

**Step 2: Adjust specific values**

Items to tune:
- N-Wave stroke thickness and curve control points to match the N/W letter shapes
- Vertical bar spacing, widths, and height proportions
- Horizontal grid element sizes and positions
- Gradient color stops (dark blue `#0038F2` top → light `#b8d4ff` → transparent bottom)
- Ball glow intensity per pattern
- Noise overlay intensity (subtle grain)

**Step 3: Verify each pattern is visually close to the reference**

**Step 4: Commit**

```bash
git add nol_motion_v2.html
git commit -m "style: fine-tune pattern visuals to match reference images"
```

---

### Task 8: Test GIF Recording for Each Pattern

**Files:**
- No code changes expected (testing existing recording feature)

**Step 1: Record N-Wave GIF**

- Select N-Wave, click "Record GIF (3s)"
- Verify exported file `nol_motion_blue_nwave.gif` plays correctly

**Step 2: Record Vertical GIF**

- Select Vertical, record, verify

**Step 3: Record Horizontal GIF**

- Select Horizontal, record, verify

**Step 4: Check GIF quality**

- File sizes reasonable (<5MB each)
- Animation smooth (~24fps effective)
- Colors match

**Step 5: Commit if any recording fixes needed**

```bash
git add nol_motion_v2.html
git commit -m "fix: adjust recording parameters for pattern GIF quality"
```
