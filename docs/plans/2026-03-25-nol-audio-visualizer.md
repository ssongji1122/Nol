# NOL Audio Visualizer Integration Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add "Audio Mode" to `nol_motion_v2.html` where the same visual patterns (N-Wave, Vertical, Horizontal) react to real audio input instead of math functions. Include 6 visualization function options and support mic, file upload, and built-in demo audio sources.

**Architecture:** Add a Mode toggle (Motion / Audio) to the control panel. In Audio Mode, Web Audio API's AnalyserNode produces frequency/time-domain data that replaces the math-generated `heights[]` array. The drawing functions remain identical — only the data source changes. Visualization functions (FFT Spectrum, Waveform, Beat Pulse, Spiral, Lavalamp, Particle Burst) post-process the raw audio data before feeding it to the drawing pipeline.

**Tech Stack:** Web Audio API (AnalyserNode, MediaStreamSource, MediaElementSource), existing Canvas 2D drawing functions, no external dependencies

**Prerequisite:** Complete `2026-03-25-nol-motion-patterns.md` first (pattern drawing functions must exist)

---

### Task 1: Add Mode Toggle UI (Motion / Audio)

**Files:**
- Modify: `nol_motion_v2.html` — HTML controls section (~line 280-310)
- Modify: `nol_motion_v2.html` — CSS styles
- Modify: `nol_motion_v2.html` — JS state object

**Step 1: Add mode toggle buttons to HTML**

Insert after the subtitle, before Color Theme section:

```html
<!-- Mode Toggle -->
<div class="section">
  <div class="section-title">Mode</div>
  <div class="mode-grid">
    <button class="mode-btn active" data-mode="motion" onclick="setMode('motion')">Motion</button>
    <button class="mode-btn" data-mode="audio" onclick="setMode('audio')">Audio</button>
  </div>
</div>
```

**Step 2: Add CSS for mode buttons**

```css
.mode-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.mode-btn {
  padding: 10px 8px;
  border: 2px solid #333;
  border-radius: 8px;
  background: #1a1a24;
  color: #ccc;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  text-align: center;
  transition: all 0.2s;
}

.mode-btn:hover { border-color: #555; }
.mode-btn.active { border-color: #f59e0b; background: #2a2518; color: #fbbf24; }
```

**Step 3: Add mode to JS state and toggle function**

```javascript
// Add to state object
state.mode = 'motion'; // 'motion' | 'audio'

function setMode(mode) {
  state.mode = mode;
  document.querySelectorAll('.mode-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.mode === mode);
  });

  // Show/hide audio-specific controls
  const audioControls = document.getElementById('audioControls');
  if (audioControls) {
    audioControls.style.display = mode === 'audio' ? 'block' : 'none';
  }

  // Stop audio when switching to motion mode
  if (mode === 'motion' && audioContext) {
    stopAudio();
  }
}
```

**Step 4: Verify mode toggle renders and switches**

Open in browser, confirm:
- Two buttons appear: Motion (active by default) / Audio
- Clicking toggles active state visually

**Step 5: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: add Motion/Audio mode toggle UI"
```

---

### Task 2: Add Audio Source Controls UI

**Files:**
- Modify: `nol_motion_v2.html` — HTML controls section
- Modify: `nol_motion_v2.html` — CSS

**Step 1: Add audio controls section (hidden by default)**

Insert after the Mode Toggle section:

```html
<!-- Audio Controls (hidden in motion mode) -->
<div id="audioControls" class="section" style="display: none;">
  <div class="section-title">Audio Source</div>
  <div class="audio-source-grid">
    <button class="source-btn active" data-source="demo" onclick="setAudioSource('demo')">Demo</button>
    <button class="source-btn" data-source="mic" onclick="setAudioSource('mic')">Mic</button>
    <button class="source-btn" data-source="file" onclick="setAudioSource('file')">File</button>
  </div>

  <!-- File upload (hidden unless file source selected) -->
  <div id="fileUploadWrap" style="display:none; margin-top: 8px;">
    <input type="file" id="audioFile" accept="audio/*"
           style="font-size: 11px; color: #aaa;" onchange="loadAudioFile(event)">
  </div>

  <!-- Audio playback controls -->
  <div id="audioPlayback" style="margin-top: 10px; display: none;">
    <button class="action-btn btn-secondary" id="audioPlayBtn" onclick="toggleAudioPlayback()">
      Play
    </button>
    <div class="slider-group" style="margin-top: 8px;">
      <div class="slider-label"><span>Volume</span><span id="volumeVal">80</span></div>
      <input type="range" id="volume" min="0" max="100" value="80" oninput="setVolume()">
    </div>
  </div>

  <div class="divider"></div>

  <div class="section-title">Visualization</div>
  <select id="vizFunction" class="viz-select" onchange="setVizFunction()">
    <option value="spectrum">FFT Spectrum</option>
    <option value="waveform">Waveform</option>
    <option value="beatpulse">Beat Pulse</option>
    <option value="spiral">Spiral / Radial</option>
    <option value="lavalamp">Lavalamp / Blob</option>
    <option value="particles">Particle Burst</option>
  </select>

  <div class="slider-group" style="margin-top: 10px;">
    <div class="slider-label"><span>Sensitivity</span><span id="sensitivityVal">50</span></div>
    <input type="range" id="sensitivity" min="1" max="100" value="50" oninput="updateAudioParam()">
  </div>

  <div class="slider-group">
    <div class="slider-label"><span>Smoothing</span><span id="smoothingVal">70</span></div>
    <input type="range" id="smoothing" min="0" max="99" value="70" oninput="updateAudioParam()">
  </div>

  <div class="slider-group">
    <div class="slider-label"><span>Reactivity</span><span id="reactivityVal">60</span></div>
    <input type="range" id="reactivity" min="10" max="100" value="60" oninput="updateAudioParam()">
  </div>
</div>
```

**Step 2: Add CSS for audio controls**

```css
.audio-source-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 8px;
}

.source-btn {
  padding: 8px 6px;
  border: 2px solid #333;
  border-radius: 8px;
  background: #1a1a24;
  color: #ccc;
  cursor: pointer;
  font-size: 11px;
  font-weight: 600;
  text-align: center;
  transition: all 0.2s;
}

.source-btn:hover { border-color: #555; }
.source-btn.active { border-color: #f59e0b; background: #2a2518; color: #fbbf24; }

.viz-select {
  width: 100%;
  padding: 8px;
  border: 2px solid #333;
  border-radius: 8px;
  background: #1a1a24;
  color: #ccc;
  font-size: 11px;
  cursor: pointer;
}
```

**Step 3: Verify controls appear when Audio mode selected**

Click "Audio" mode → audio controls section becomes visible.
Click "Motion" mode → audio controls hidden.

**Step 4: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: add audio source and visualization function controls UI"
```

---

### Task 3: Web Audio API Core — AnalyserNode Setup

**Files:**
- Modify: `nol_motion_v2.html` — JS section (add audio engine)

**Step 1: Add audio engine variables and initialization**

```javascript
// ═══════════════════════════════════════
// Audio Engine
// ═══════════════════════════════════════
let audioContext = null;
let analyser = null;
let audioSource = null;
let audioElement = null;
let micStream = null;
let frequencyData = null;
let timeDomainData = null;
let isAudioPlaying = false;

const audioState = {
  source: 'demo',        // 'demo' | 'mic' | 'file'
  vizFunction: 'spectrum',
  sensitivity: 50,
  smoothing: 70,
  reactivity: 60,
  volume: 80,
  // Beat detection state
  beatEnergy: 0,
  beatThreshold: 0,
  beatDecay: 0.98,
  isBeat: false,
  // Particle state
  particles: [],
};

function initAudio() {
  if (audioContext) return;
  audioContext = new (window.AudioContext || window.webkitAudioContext)();
  analyser = audioContext.createAnalyser();
  analyser.fftSize = 256;
  analyser.smoothingTimeConstant = audioState.smoothing / 100;
  frequencyData = new Uint8Array(analyser.frequencyBinCount);
  timeDomainData = new Uint8Array(analyser.frequencyBinCount);
}

function updateAudioParam() {
  audioState.sensitivity = parseInt(document.getElementById('sensitivity').value);
  audioState.smoothing = parseInt(document.getElementById('smoothing').value);
  audioState.reactivity = parseInt(document.getElementById('reactivity').value);
  document.getElementById('sensitivityVal').textContent = audioState.sensitivity;
  document.getElementById('smoothingVal').textContent = audioState.smoothing;
  document.getElementById('reactivityVal').textContent = audioState.reactivity;

  if (analyser) {
    analyser.smoothingTimeConstant = audioState.smoothing / 100;
  }
}
```

**Step 2: Verify no JS errors on page load**

Open browser console, confirm no errors. Audio context not created until user interaction.

**Step 3: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: add Web Audio API core with AnalyserNode setup"
```

---

### Task 4: Audio Sources — Demo, Mic, File

**Files:**
- Modify: `nol_motion_v2.html` — JS audio engine section

**Step 1: Implement demo audio source (oscillator-based)**

```javascript
function startDemoAudio() {
  initAudio();
  stopAudioSource();

  // Create a rich demo sound: multiple oscillators + noise
  const gain = audioContext.createGain();
  gain.gain.value = audioState.volume / 100;
  gain.connect(audioContext.destination);
  gain.connect(analyser);

  // Bass oscillator
  const osc1 = audioContext.createOscillator();
  osc1.type = 'sine';
  osc1.frequency.value = 80;
  const g1 = audioContext.createGain();
  g1.gain.value = 0.3;
  osc1.connect(g1).connect(gain);
  osc1.start();

  // Mid oscillator with LFO
  const osc2 = audioContext.createOscillator();
  osc2.type = 'triangle';
  osc2.frequency.value = 440;
  const lfo = audioContext.createOscillator();
  lfo.frequency.value = 2;
  const lfoGain = audioContext.createGain();
  lfoGain.gain.value = 100;
  lfo.connect(lfoGain).connect(osc2.frequency);
  lfo.start();
  const g2 = audioContext.createGain();
  g2.gain.value = 0.15;
  osc2.connect(g2).connect(gain);
  osc2.start();

  // High shimmer
  const osc3 = audioContext.createOscillator();
  osc3.type = 'sawtooth';
  osc3.frequency.value = 2000;
  const g3 = audioContext.createGain();
  g3.gain.value = 0.05;
  osc3.connect(g3).connect(gain);
  osc3.start();

  audioSource = { type: 'demo', nodes: [osc1, osc2, osc3, lfo], gain };
  isAudioPlaying = true;
  updatePlayBtn();
}
```

**Step 2: Implement mic source**

```javascript
async function startMicAudio() {
  initAudio();
  stopAudioSource();

  try {
    micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const source = audioContext.createMediaStreamSource(micStream);
    source.connect(analyser);
    // Don't connect to destination (no feedback)
    audioSource = { type: 'mic', stream: micStream, source };
    isAudioPlaying = true;
    updatePlayBtn();
  } catch (e) {
    console.error('Mic access denied:', e);
    alert('마이크 접근이 거부되었습니다. 브라우저 설정을 확인해주세요.');
  }
}
```

**Step 3: Implement file upload source**

```javascript
function loadAudioFile(event) {
  const file = event.target.files[0];
  if (!file) return;

  initAudio();
  stopAudioSource();

  if (audioElement) {
    audioElement.pause();
    audioElement.remove();
  }

  audioElement = new Audio();
  audioElement.src = URL.createObjectURL(file);
  audioElement.crossOrigin = 'anonymous';
  audioElement.loop = true;
  audioElement.volume = audioState.volume / 100;

  const source = audioContext.createMediaElementSource(audioElement);
  source.connect(analyser);
  analyser.connect(audioContext.destination);

  audioSource = { type: 'file', element: audioElement, source };
  document.getElementById('audioPlayback').style.display = 'block';
  // Auto-play
  audioElement.play();
  isAudioPlaying = true;
  updatePlayBtn();
}
```

**Step 4: Implement source switching and cleanup**

```javascript
function stopAudioSource() {
  if (audioSource) {
    if (audioSource.type === 'demo' && audioSource.nodes) {
      audioSource.nodes.forEach(n => { try { n.stop(); } catch(e) {} });
      audioSource.gain.disconnect();
    }
    if (audioSource.type === 'mic' && audioSource.stream) {
      audioSource.stream.getTracks().forEach(t => t.stop());
      audioSource.source.disconnect();
    }
    if (audioSource.type === 'file' && audioSource.element) {
      audioSource.element.pause();
      audioSource.source.disconnect();
    }
    audioSource = null;
  }
  isAudioPlaying = false;
  updatePlayBtn();
}

function stopAudio() {
  stopAudioSource();
  if (audioElement) {
    audioElement.pause();
  }
}

function setAudioSource(source) {
  audioState.source = source;
  document.querySelectorAll('.source-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.source === source);
  });
  document.getElementById('fileUploadWrap').style.display =
    source === 'file' ? 'block' : 'none';
  document.getElementById('audioPlayback').style.display =
    source === 'file' ? 'block' : 'none';

  // Auto-start for demo and mic
  if (source === 'demo') startDemoAudio();
  if (source === 'mic') startMicAudio();
}

function toggleAudioPlayback() {
  if (!audioSource) return;
  if (isAudioPlaying) {
    if (audioSource.type === 'file') audioElement.pause();
    stopAudioSource();
  } else {
    if (audioState.source === 'demo') startDemoAudio();
    if (audioState.source === 'mic') startMicAudio();
    if (audioState.source === 'file' && audioElement) {
      audioElement.play();
      isAudioPlaying = true;
    }
  }
  updatePlayBtn();
}

function updatePlayBtn() {
  const btn = document.getElementById('audioPlayBtn');
  if (btn) btn.textContent = isAudioPlaying ? 'Stop' : 'Play';
}

function setVolume() {
  audioState.volume = parseInt(document.getElementById('volume').value);
  document.getElementById('volumeVal').textContent = audioState.volume;
  if (audioElement) audioElement.volume = audioState.volume / 100;
  if (audioSource && audioSource.gain) audioSource.gain.gain.value = audioState.volume / 100;
}
```

**Step 5: Verify each source works**

- Switch to Audio mode → Demo auto-plays, hear oscillator sound, no errors
- Switch to Mic → permission prompt appears
- Upload an audio file → playback starts

**Step 6: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement demo, mic, and file audio sources"
```

---

### Task 5: Audio Data → Heights Bridge

**Files:**
- Modify: `nol_motion_v2.html` — JS render loop

**Step 1: Create function that converts audio data to heights array**

This is the key bridge — same `heights[]` format the drawing functions expect:

```javascript
function getAudioHeights() {
  if (!analyser || !isAudioPlaying) {
    // Return flat zeros if no audio
    return new Array(state.barCount).fill(0.1);
  }

  analyser.getByteFrequencyData(frequencyData);
  analyser.getByteTimeDomainData(timeDomainData);

  const n = state.barCount;
  const sensitivity = audioState.sensitivity / 50; // 0..2 multiplier
  const heights = [];

  // Map frequency bins to bar count
  const binCount = frequencyData.length;
  const binsPerBar = Math.floor(binCount / n);

  for (let i = 0; i < n; i++) {
    let sum = 0;
    const start = i * binsPerBar;
    for (let j = start; j < start + binsPerBar && j < binCount; j++) {
      sum += frequencyData[j];
    }
    const avg = sum / binsPerBar / 255; // normalize 0..1
    heights.push(Math.min(1, avg * sensitivity * 1.5 + 0.05));
  }

  return heights;
}
```

**Step 2: Update render loop to use audio heights in audio mode**

In the render function, where `getBarHeights(time)` is called, add branching:

```javascript
// In render loop:
let heights;
if (state.mode === 'audio') {
  heights = getAudioHeights();
} else {
  heights = getBarHeights(time);
}
```

This applies to the vertical and horizontal patterns. N-Wave path will use audio data to modulate the curve wobble amplitude.

**Step 3: Verify vertical bars respond to demo audio**

- Set mode: Audio, pattern: Vertical, source: Demo
- Bars should bounce in response to oscillator frequencies

**Step 4: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: bridge audio FFT data to visual heights array"
```

---

### Task 6: Visualization Function — FFT Spectrum (Default)

**Files:**
- Modify: `nol_motion_v2.html` — JS visualization functions

**Step 1: Implement FFT Spectrum processor**

This is the default — direct frequency-to-height mapping (already done in Task 5's `getAudioHeights`). Add smoothing with reactivity:

```javascript
let prevHeights = null;

function processSpectrum() {
  const raw = getAudioHeights();
  const reactivity = audioState.reactivity / 100;

  if (!prevHeights || prevHeights.length !== raw.length) {
    prevHeights = raw.slice();
    return raw;
  }

  // Smooth transition (reactivity controls how fast bars follow audio)
  const smoothed = raw.map((h, i) => {
    return prevHeights[i] + (h - prevHeights[i]) * reactivity;
  });
  prevHeights = smoothed.slice();
  return smoothed;
}
```

**Step 2: Verify smooth bar movement**

Bars should move smoothly with the audio, not jitter.

**Step 3: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement FFT Spectrum visualization with smoothing"
```

---

### Task 7: Visualization Function — Waveform

**Files:**
- Modify: `nol_motion_v2.html` — JS

**Step 1: Implement waveform processor**

Uses time-domain data (raw waveform) instead of frequency:

```javascript
function processWaveform() {
  if (!analyser || !isAudioPlaying) return new Array(state.barCount).fill(0.5);

  analyser.getByteTimeDomainData(timeDomainData);
  const n = state.barCount;
  const sensitivity = audioState.sensitivity / 50;
  const heights = [];
  const samplesPerBar = Math.floor(timeDomainData.length / n);

  for (let i = 0; i < n; i++) {
    let sum = 0;
    const start = i * samplesPerBar;
    for (let j = start; j < start + samplesPerBar; j++) {
      // Center around 0 (128 is silence in byte domain)
      sum += Math.abs(timeDomainData[j] - 128);
    }
    const avg = sum / samplesPerBar / 128;
    heights.push(0.5 + avg * sensitivity * 0.5);
  }
  return heights;
}
```

**Step 2: Verify oscilloscope-like wave visualization**

Switch to Waveform mode, bars should show wave oscillation pattern.

**Step 3: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Waveform visualization function"
```

---

### Task 8: Visualization Function — Beat Pulse

**Files:**
- Modify: `nol_motion_v2.html` — JS

**Step 1: Implement beat detection and pulse**

```javascript
function processBeatPulse() {
  if (!analyser || !isAudioPlaying) return new Array(state.barCount).fill(0.1);

  analyser.getByteFrequencyData(frequencyData);

  // Calculate energy from low frequencies (bass = beats)
  let energy = 0;
  const bassRange = Math.floor(frequencyData.length * 0.15); // bottom 15% = bass
  for (let i = 0; i < bassRange; i++) {
    energy += frequencyData[i];
  }
  energy = energy / bassRange / 255;

  // Beat detection: energy spike above decaying threshold
  const sensitivity = audioState.sensitivity / 50;
  audioState.beatThreshold = Math.max(
    audioState.beatThreshold * audioState.beatDecay,
    0.2
  );
  audioState.isBeat = energy * sensitivity > audioState.beatThreshold * 1.2;
  if (audioState.isBeat) {
    audioState.beatThreshold = energy * sensitivity;
    audioState.beatEnergy = 1.0; // full pulse
  }

  // Decay pulse
  audioState.beatEnergy *= 0.92;

  // All bars pulse together on beat
  const n = state.barCount;
  const baseHeight = 0.15;
  const pulseHeight = audioState.beatEnergy * 0.85;

  return new Array(n).fill(baseHeight + pulseHeight);
}
```

**Step 2: Verify beat pulse**

Play music with strong bass → all bars should pulse uniformly on each kick.

**Step 3: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Beat Pulse visualization with bass detection"
```

---

### Task 9: Visualization Function — Spiral / Radial

**Files:**
- Modify: `nol_motion_v2.html` — JS + new draw function

**Step 1: Implement spiral visualization**

This one needs a custom draw function since bars are arranged radially, not linearly:

```javascript
function drawSpiralViz(t) {
  drawBackground();

  if (!analyser || !isAudioPlaying) {
    drawNoise();
    return;
  }

  analyser.getByteFrequencyData(frequencyData);
  const sensitivity = audioState.sensitivity / 50;
  const n = frequencyData.length / 2; // use half the bins
  const cx = W / 2;
  const cy = H / 2;
  const baseRadius = Math.min(W, H) * 0.15;
  const maxRadius = Math.min(W, H) * 0.45;

  const tc = hexToRgb(state.colors.barTopColor);
  const bc = hexToRgb(state.colors.barBottomColor);
  const alpha = state.barAlpha / 100;

  ctx.save();
  ctx.lineCap = 'round';

  for (let i = 0; i < n; i++) {
    const angle = (i / n) * Math.PI * 2 - Math.PI / 2 + t * 0.3;
    const value = frequencyData[i] / 255 * sensitivity;
    const barLen = baseRadius + value * (maxRadius - baseRadius);
    const barWidth = Math.max(2, (Math.PI * 2 * baseRadius / n) * 0.8);

    const x1 = cx + Math.cos(angle) * baseRadius;
    const y1 = cy + Math.sin(angle) * baseRadius;
    const x2 = cx + Math.cos(angle) * barLen;
    const y2 = cy + Math.sin(angle) * barLen;

    // Color based on frequency position
    const colorT = i / n;
    const c = lerpColor(
      { r: tc.r, g: tc.g, b: tc.b },
      { r: bc.r, g: bc.g, b: bc.b },
      colorT
    );

    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.strokeStyle = `rgba(${c.r},${c.g},${c.b},${alpha})`;
    ctx.lineWidth = barWidth;
    ctx.stroke();
  }

  ctx.restore();

  // Center ball pulsing with overall energy
  let totalEnergy = 0;
  for (let i = 0; i < n; i++) totalEnergy += frequencyData[i];
  totalEnergy = totalEnergy / n / 255;
  const ballR = baseRadius * 0.3 + totalEnergy * baseRadius * 0.3;
  drawBall(cx, cy, ballR);

  drawNoise();
}
```

**Step 2: Wire spiral into the render dispatch**

```javascript
// In render loop, when mode is 'audio':
if (audioState.vizFunction === 'spiral') {
  drawSpiralViz(time);
  return; // skip normal pattern drawing
}
```

**Step 3: Verify spiral renders with audio**

Switch to Audio mode → Spiral → Demo. Radial bars should extend outward with frequency.

**Step 4: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Spiral/Radial visualization"
```

---

### Task 10: Visualization Function — Lavalamp / Blob

**Files:**
- Modify: `nol_motion_v2.html` — JS + new draw function

**Step 1: Implement lavalamp blob visualization**

Uses metaball-like rendering driven by audio frequency bands:

```javascript
function drawLavalampViz(t) {
  drawBackground();

  if (!analyser || !isAudioPlaying) {
    drawNoise();
    return;
  }

  analyser.getByteFrequencyData(frequencyData);
  const sensitivity = audioState.sensitivity / 50;
  const reactivity = audioState.reactivity / 100;

  // Create blob positions from frequency bands
  const blobCount = 6;
  const binsPerBlob = Math.floor(frequencyData.length / blobCount);
  const tc = hexToRgb(state.colors.barTopColor);
  const bc = hexToRgb(state.colors.barBottomColor);
  const alpha = state.barAlpha / 100;

  for (let i = 0; i < blobCount; i++) {
    // Average energy for this frequency band
    let energy = 0;
    for (let j = 0; j < binsPerBlob; j++) {
      energy += frequencyData[i * binsPerBlob + j];
    }
    energy = (energy / binsPerBlob / 255) * sensitivity;

    // Blob position: low freq = bottom/large, high freq = top/small
    const freqRatio = i / blobCount;
    const baseX = W * (0.2 + freqRatio * 0.6) + Math.sin(t * (1 + i * 0.3)) * W * 0.1;
    const baseY = H * (0.7 - freqRatio * 0.4) + Math.cos(t * (0.8 + i * 0.2)) * H * 0.08;
    const baseR = (1 - freqRatio * 0.6) * Math.min(W, H) * 0.08;
    const r = baseR + energy * baseR * 1.5;

    // Color: low freq = bar top color, high freq = bar bottom color
    const c = lerpColor(
      { r: tc.r, g: tc.g, b: tc.b },
      { r: bc.r, g: bc.g, b: bc.b },
      freqRatio
    );

    // Draw soft blob with radial gradient
    const grad = ctx.createRadialGradient(baseX, baseY, 0, baseX, baseY, r);
    grad.addColorStop(0, `rgba(${c.r},${c.g},${c.b},${alpha * 0.8})`);
    grad.addColorStop(0.6, `rgba(${c.r},${c.g},${c.b},${alpha * 0.3})`);
    grad.addColorStop(1, `rgba(${c.r},${c.g},${c.b},0)`);
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(baseX, baseY, r, 0, Math.PI * 2);
    ctx.fill();

    // Inner bright core
    const coreR = r * 0.3;
    const coreGrad = ctx.createRadialGradient(baseX, baseY, 0, baseX, baseY, coreR);
    coreGrad.addColorStop(0, `rgba(255,255,255,${alpha * 0.4})`);
    coreGrad.addColorStop(1, `rgba(${c.r},${c.g},${c.b},0)`);
    ctx.fillStyle = coreGrad;
    ctx.beginPath();
    ctx.arc(baseX, baseY, coreR, 0, Math.PI * 2);
    ctx.fill();
  }

  drawNoise();
}
```

**Step 2: Wire into render dispatch**

```javascript
if (audioState.vizFunction === 'lavalamp') {
  drawLavalampViz(time);
  return;
}
```

**Step 3: Verify organic blob movement with audio**

**Step 4: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Lavalamp/Blob visualization"
```

---

### Task 11: Visualization Function — Particle Burst

**Files:**
- Modify: `nol_motion_v2.html` — JS + particle system

**Step 1: Implement particle system**

```javascript
// Particle class
class Particle {
  constructor(x, y, color) {
    this.x = x;
    this.y = y;
    this.vx = (Math.random() - 0.5) * 8;
    this.vy = (Math.random() - 0.5) * 8 - 3; // slight upward bias
    this.life = 1.0;
    this.decay = 0.01 + Math.random() * 0.02;
    this.r = 2 + Math.random() * 4;
    this.color = color;
  }
  update() {
    this.x += this.vx;
    this.y += this.vy;
    this.vy += 0.1; // gravity
    this.life -= this.decay;
  }
  draw(ctx) {
    if (this.life <= 0) return;
    ctx.save();
    ctx.globalAlpha = this.life;
    ctx.fillStyle = this.color;
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.r * this.life, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
}

function drawParticleViz(t) {
  drawBackground();

  if (!analyser || !isAudioPlaying) {
    drawNoise();
    return;
  }

  analyser.getByteFrequencyData(frequencyData);
  const sensitivity = audioState.sensitivity / 50;

  // Beat detection for burst trigger
  let bassEnergy = 0;
  const bassRange = Math.floor(frequencyData.length * 0.15);
  for (let i = 0; i < bassRange; i++) bassEnergy += frequencyData[i];
  bassEnergy = bassEnergy / bassRange / 255 * sensitivity;

  // Spawn particles on beat
  if (bassEnergy > 0.6) {
    const tc = hexToRgb(state.colors.barTopColor);
    const bc = hexToRgb(state.colors.barBottomColor);
    const burstCount = Math.floor(bassEnergy * 15);
    for (let i = 0; i < burstCount; i++) {
      const colorT = Math.random();
      const c = lerpColor(tc, bc, colorT);
      const colorStr = `rgb(${c.r},${c.g},${c.b})`;
      audioState.particles.push(new Particle(
        W * (0.3 + Math.random() * 0.4),
        H * (0.4 + Math.random() * 0.2),
        colorStr
      ));
    }
  }

  // Mid/high frequency → ambient particles
  let midEnergy = 0;
  for (let i = bassRange; i < frequencyData.length; i++) {
    midEnergy += frequencyData[i];
  }
  midEnergy = midEnergy / (frequencyData.length - bassRange) / 255 * sensitivity;
  if (midEnergy > 0.3 && Math.random() < midEnergy) {
    const tc = hexToRgb(state.colors.barTopColor);
    const c = `rgba(${tc.r},${tc.g},${tc.b},0.6)`;
    audioState.particles.push(new Particle(
      Math.random() * W, Math.random() * H, c
    ));
  }

  // Update and draw particles
  audioState.particles = audioState.particles.filter(p => p.life > 0);
  // Cap particles
  if (audioState.particles.length > 500) {
    audioState.particles = audioState.particles.slice(-500);
  }
  for (const p of audioState.particles) {
    p.update();
    p.draw(ctx);
  }

  // Center energy ball
  const totalEnergy = bassEnergy * 0.6 + midEnergy * 0.4;
  const ballR = 20 + totalEnergy * 40;
  drawBall(W / 2, H / 2, ballR);

  drawNoise();
}
```

**Step 2: Wire into render dispatch**

```javascript
if (audioState.vizFunction === 'particles') {
  drawParticleViz(time);
  return;
}
```

**Step 3: Verify particle bursts on beats**

**Step 4: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: implement Particle Burst visualization"
```

---

### Task 12: Unified Render Dispatch — Combine All Viz Functions

**Files:**
- Modify: `nol_motion_v2.html` — render function

**Step 1: Create unified visualization dispatcher**

```javascript
function getVisualizationHeights(t) {
  switch (audioState.vizFunction) {
    case 'spectrum':   return processSpectrum();
    case 'waveform':   return processWaveform();
    case 'beatpulse':  return processBeatPulse();
    default:           return processSpectrum();
  }
}

function setVizFunction() {
  audioState.vizFunction = document.getElementById('vizFunction').value;
  // Reset particles when switching away
  if (audioState.vizFunction !== 'particles') {
    audioState.particles = [];
  }
}
```

**Step 2: Update main render function**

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
    document.getElementById('fps').textContent =
      Math.round(frameCount / fpsTime) + ' fps';
    frameCount = 0;
    fpsTime = 0;
  }

  if (state.mode === 'audio') {
    // Custom draw functions that bypass normal pattern
    const viz = audioState.vizFunction;
    if (viz === 'spiral') { drawSpiralViz(time); }
    else if (viz === 'lavalamp') { drawLavalampViz(time); }
    else if (viz === 'particles') { drawParticleViz(time); }
    else {
      // spectrum, waveform, beatpulse → use heights with current pattern
      const heights = getVisualizationHeights(time);
      switch (state.motion) {
        case 'nwave':      drawNWavePattern(time, heights); break;
        case 'vertical':   drawVerticalPattern(time, heights); break;
        case 'horizontal': drawHorizontalPattern(time, heights); break;
      }
    }
  } else {
    // Motion mode: math-driven
    switch (state.motion) {
      case 'nwave':      drawNWavePattern(time); break;
      case 'vertical':   drawVerticalPattern(time); break;
      case 'horizontal': drawHorizontalPattern(time); break;
    }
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

**Step 3: Update pattern draw functions to accept optional heights parameter**

Each `drawVerticalPattern(t, externalHeights)`, `drawHorizontalPattern(t, externalHeights)`, `drawNWavePattern(t, externalHeights)` should use `externalHeights` if provided, otherwise generate their own.

**Step 4: Verify all 6 viz functions × 3 patterns work**

Test matrix:
- Audio mode: Spectrum + Vertical ✓
- Audio mode: Waveform + N-Wave ✓
- Audio mode: Beat Pulse + Horizontal ✓
- Audio mode: Spiral (independent) ✓
- Audio mode: Lavalamp (independent) ✓
- Audio mode: Particles (independent) ✓
- Motion mode: all 3 patterns still work ✓

**Step 5: Commit**

```bash
git add nol_motion_v2.html
git commit -m "feat: unified render dispatch for all visualization modes"
```

---

### Task 13: Final Polish — Edge Cases & UX

**Files:**
- Modify: `nol_motion_v2.html`

**Step 1: Handle AudioContext resume on user gesture**

Chrome requires user interaction before AudioContext can start:

```javascript
// Add to setMode('audio'):
if (audioContext && audioContext.state === 'suspended') {
  audioContext.resume();
}
```

**Step 2: Add visual indicator for active audio source**

When audio is playing, show a small pulsing dot next to the Mode button:

```css
.audio-active-dot {
  width: 6px; height: 6px;
  background: #f59e0b;
  border-radius: 50%;
  display: inline-block;
  margin-left: 6px;
  animation: pulse 1s ease infinite;
}
```

**Step 3: Ensure GIF recording works in audio mode**

Verify recording captures audio-reactive visuals correctly.

**Step 4: Memory cleanup — disconnect audio nodes when switching modes**

**Step 5: Commit**

```bash
git add nol_motion_v2.html
git commit -m "polish: audio UX edge cases, context resume, cleanup"
```
