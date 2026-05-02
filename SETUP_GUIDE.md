# TouchDesigner Webcam Effects - Complete Setup Guide

This guide walks you through building the webcam effects network in TouchDesigner.

## Prerequisites

- TouchDesigner 2022.20000+ (free version works)
- Webcam connected
- GPU with OpenGL 4.1+ support

---

## Part 1: Basic Network Structure

### Step 1: Create the Webcam Input

1. Open TouchDesigner
2. Press **Tab** to open the OP Create Dialog
3. Create these operators:

```
Video Device In TOP (videodevicein1)
└── Your webcam source

Null TOP (webcam_out)
└── Clean output of webcam
```

4. In `videodevicein1` parameters:
   - **Device**: Select your webcam
   - **Resolution**: 1280x720 (or your preference)

5. Connect `videodevicein1` → `webcam_out`

### Step 2: Create the Effect Chain Container

1. Create a **Container COMP** named `effects_chain`
2. Double-click to enter it
3. Create:

```
In TOP (in1)
└── Input from webcam

Out TOP (out1)
└── Final output
```

---

## Part 2: Adding GLSL Effect TOPs

For each effect, follow this pattern:

### Creating a GLSL TOP

1. Press **Tab** → **GLSL** → **GLSL TOP**
2. Name it according to the effect (e.g., `pinch_glsl`)
3. In the GLSL TOP parameters:
   - **Pixel Format**: 16-bit float (RGBA)
   - **Input Extend Mode UV**: Clamp

### Setting Up Each Shader

#### Pinch/Bulge Effect

1. Create `pinch_glsl` GLSL TOP
2. Open the **Pixel** tab in parameters
3. Paste the contents of `shaders/distortion/pinch.glsl`
4. In the **Vectors 1** page, create uniforms:

| Name | Type | Default |
|------|------|---------|
| uAmount | float | 0.5 |
| uRadius | float | 0.5 |
| uCenter | vec2 | 0.5, 0.5 |

#### Wave Effect

1. Create `wave_glsl` GLSL TOP
2. Paste `shaders/distortion/wave.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uTime | float | (expression: `absTime.seconds`) |
| uAmplitude | float | 0.02 |
| uFrequency | float | 5.0 |
| uSpeed | float | 1.0 |
| uWaveType | int | 0 |

**Important**: For `uTime`, right-click → **Expression Mode** → type `absTime.seconds`

#### Swirl Effect

1. Create `swirl_glsl` GLSL TOP
2. Paste `shaders/distortion/swirl.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uAngle | float | 1.0 |
| uRadius | float | 0.5 |
| uCenter | vec2 | 0.5, 0.5 |
| uTime | float | absTime.seconds |
| uAnimSpeed | float | 0.0 |

#### Stretch Effect

1. Create `stretch_glsl` GLSL TOP
2. Paste `shaders/distortion/stretch.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uStretchX | float | 0.0 |
| uStretchY | float | 0.0 |
| uCenter | vec2 | 0.5, 0.5 |
| uFalloff | float | 1.0 |
| uMode | int | 0 |

#### RGB Split Effect

1. Create `rgb_split_glsl` GLSL TOP
2. Paste `shaders/glitch/rgb_split.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uAmount | float | 0.01 |
| uAngle | float | 0.0 |
| uMode | int | 0 |
| uTime | float | absTime.seconds |

#### Pixelate Effect

1. Create `pixelate_glsl` GLSL TOP
2. Paste `shaders/glitch/pixelate.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uPixelSize | float | 10.0 |
| uResolution | vec2 | (expression: `me.inputs[0].width`, `me.inputs[0].height`) |
| uShape | int | 0 |
| uSmooth | float | 0.0 |

#### Scanlines Effect

1. Create `scanlines_glsl` GLSL TOP
2. Paste `shaders/glitch/scanlines.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uIntensity | float | 0.3 |
| uCount | float | 300.0 |
| uSpeed | float | 0.0 |
| uTime | float | absTime.seconds |
| uStyle | int | 0 |
| uFlicker | float | 0.05 |
| uVignette | float | 0.3 |

#### Noise Glitch Effect

1. Create `noise_glitch_glsl` GLSL TOP
2. Paste `shaders/glitch/noise_glitch.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uNoiseAmount | float | 0.1 |
| uBlockGlitch | float | 0.3 |
| uLineGlitch | float | 0.2 |
| uColorGlitch | float | 0.2 |
| uTime | float | absTime.seconds |
| uGlitchSpeed | float | 10.0 |

#### Edge Detection Effect

1. Create `edge_detect_glsl` GLSL TOP
2. Paste `shaders/artistic/edge_detect.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uThreshold | float | 0.2 |
| uThickness | float | 1.0 |
| uMode | int | 0 |
| uEdgeColor | vec3 | 1.0, 1.0, 1.0 |
| uMix | float | 0.0 |

#### Posterize Effect

1. Create `posterize_glsl` GLSL TOP
2. Paste `shaders/artistic/posterize.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uLevels | float | 6.0 |
| uMode | int | 0 |
| uContrast | float | 1.2 |
| uSaturation | float | 1.2 |
| uTint | vec3 | 1.0, 1.0, 1.0 |

#### Color Shift Effect

1. Create `color_shift_glsl` GLSL TOP
2. Paste `shaders/artistic/color_shift.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uHueShift | float | 0.0 |
| uSaturation | float | 1.0 |
| uVibrance | float | 0.0 |
| uBrightness | float | 0.0 |
| uContrast | float | 1.0 |
| uTemperature | float | 0.0 |
| uColorBlind | int | 0 |

#### Thermal Effect

1. Create `thermal_glsl` GLSL TOP
2. Paste `shaders/artistic/thermal.glsl`
3. Add uniforms:

| Name | Type | Default |
|------|------|---------|
| uPalette | int | 0 |
| uContrast | float | 1.5 |
| uInvert | float | 0.0 |
| uNoise | float | 0.05 |
| uTime | float | absTime.seconds |
| uHotspots | float | 0.3 |

---

## Part 3: Connecting the Effect Chain

### Serial Chain (Simple)

Connect effects in series for simple layering:

```
webcam_out → pinch_glsl → wave_glsl → rgb_split_glsl → out1
```

Each effect's output connects to the next effect's input.

### Parallel + Switch (Recommended)

For switching between effects:

1. Create a **Switch TOP** (`effect_switch`)
2. Connect all GLSL TOPs to the Switch inputs
3. Use the Index parameter to select active effect

```
webcam_out ─┬─> pinch_glsl ──────┐
            ├─> wave_glsl ───────┤
            ├─> swirl_glsl ──────┼──> effect_switch ──> out1
            ├─> rgb_split_glsl ──┤
            └─> thermal_glsl ────┘
```

### Modular Chain (Advanced)

Use multiple switches for categories:

```
webcam_out ──> distortion_switch ──> glitch_switch ──> artistic_switch ──> out1
```

---

## Part 4: Adding UI Controls

### Create Slider Controls

1. Create a **Container COMP** named `ui`
2. Inside, add **Slider COMP** operators for each parameter
3. Export the slider values to GLSL uniforms

Example for pinch amount:
1. Create `slider_pinch_amount` Slider COMP
2. In slider parameters: Range: -1 to 1
3. Right-click the GLSL `uAmount` parameter → **Export CHOP**
4. Select the slider's output channel

### Quick Control Panel

Create a **Parameter COMP** to expose key parameters:

1. Create `control_panel` Parameter COMP
2. Add custom parameters for frequently adjusted values
3. Reference these from GLSL TOPs

---

## Part 5: Adding Scripts

### Effect Controller Script

1. Create a **Text DAT** named `effect_controller`
2. Paste contents of `scripts/effect_controller.py`
3. Set **DAT Execute** parameter to `On`

### Audio Reactive (Optional)

1. Create **Audio Device In CHOP** (`audiodevicein1`)
2. Create **Audio Spectrum CHOP** (`audiospectrum1`)
3. Create **Analyze CHOP** (`analyze1`)
4. Create **Text DAT** named `audio_reactive`
5. Paste contents of `scripts/audio_reactive.py`

### MIDI Control (Optional)

1. Create **MIDI In CHOP** (`midiin1`)
2. Configure for your MIDI controller
3. Create **Text DAT** named `midi_control`
4. Paste contents of `scripts/midi_control.py`

---

## Part 6: Hand Tracking with Fingertip Touch Detection

This feature uses MediaPipe to track your hand and detect when fingertips touch, triggering visual effects.

### Prerequisites

Install MediaPipe in TouchDesigner's Python:

```bash
# In TouchDesigner's Textport (Alt+T), run:
import subprocess
subprocess.check_call(['pip', 'install', 'mediapipe', 'opencv-python'])
```

Or install via command line to TouchDesigner's Python location.

### Step 1: Create the Hand Tracking Script CHOP

1. Create a **Script CHOP** named `hand_tracking_chop`
2. Set **Number of Channels**: 30 (for all outputs)
3. In the Script CHOP's **Callbacks DAT**, paste contents of `scripts/fingertip_touch_chop.py`
4. Connect `videodevicein1` as input to the Script CHOP

### Step 2: Create the Touch Reactive Effect

1. Create a **GLSL TOP** named `touch_reactive_glsl`
2. Paste contents of `shaders/touch_reactive.glsl`
3. Add uniforms:

| Name | Type | Default/Expression |
|------|------|---------|
| uTouchPoint1 | vec2 | `op('hand_tracking_chop')['touch_point1_x']`, `op('hand_tracking_chop')['touch_point1_y']` |
| uTouchPoint2 | vec2 | `op('hand_tracking_chop')['touch_point2_x']`, `op('hand_tracking_chop')['touch_point2_y']` |
| uTouchActive | float | `op('hand_tracking_chop')['touch_active']` |
| uTouchIntensity | float | `op('hand_tracking_chop')['touch_intensity']` |
| uTime | float | `absTime.seconds` |
| uEffectType | int | 0 |
| uRadius | float | 0.15 |
| uSpeed | float | 2.0 |
| uColor1 | vec3 | 0.2, 0.6, 1.0 |
| uColor2 | vec3 | 1.0, 0.3, 0.5 |

### Step 3: Connect to Effect Chain

```
webcam_out ──> [other effects] ──> touch_reactive_glsl ──> out1
                                          ↑
                         hand_tracking_chop (uniforms)
```

### Fingertip Touch Gestures

When two fingertips touch, effects are triggered:

| Gesture | Fingers | Action |
|---------|---------|--------|
| Pinch | Thumb + Index | Toggle pinch effect |
| Three-finger | Thumb + Middle | Toggle wave effect |
| Four-finger | Thumb + Ring | Toggle RGB split |
| Five-finger | Thumb + Pinky | Toggle thermal |
| Peace Sign | Index + Middle | Toggle swirl |
| Rock Sign | Index + Pinky | Randomize effects |
| Last Two | Ring + Pinky | Disable all |

### Touch Reactive Effect Types

Change `uEffectType` uniform:
- **0** = Ripple (expanding waves from touch point)
- **1** = Glow (soft pulsing light)
- **2** = Distort (vortex swirl)
- **3** = Color Burst (rainbow explosion)
- **4** = Energy Beam (lightning between two fingers)

### Alternative: Full Python Script Version

For more control, use the full hand tracking script:

1. Create **Text DAT** named `hand_tracking`
2. Paste contents of `scripts/hand_tracking.py`
3. Set **DAT Execute** to `On`
4. Create a **CHOP Execute DAT** to call `onFrameStart()` each frame

### Network Layout with Hand Tracking

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                     │
│  ┌─────────────┐      ┌──────────────────┐                         │
│  │videodevicein│ ───> │ hand_tracking_   │ ──> (CHOP channels)     │
│  └─────────────┘      │ chop             │          │              │
│         │             └──────────────────┘          │              │
│         │                                           ▼              │
│         │             ┌──────────────────┐   ┌─────────────┐       │
│         └──────────>  │ effects_chain    │ ──│touch_reactive│       │
│                       │ (other effects)  │   │    _glsl    │       │
│                       └──────────────────┘   └─────────────┘       │
│                                                     │              │
│                                                     ▼              │
│                                              ┌─────────────┐       │
│                                              │  window_out │       │
│                                              └─────────────┘       │
└────────────────────────────────────────────────────────────────────┘
```

### Adjusting Touch Sensitivity

In the Script CHOP or hand_tracking.py:
- **TOUCH_THRESHOLD**: Distance for touch detection (default 0.05)
  - Lower = fingers must be closer
  - Higher = easier to trigger but may false-positive
- **cooldown_frames**: Frames between re-triggers (default 15)

---

## Part 8: Output Options

### Window Output

1. Create **Window COMP**
2. Connect final output to Window's input
3. Set resolution and display

### NDI Output (Streaming)

1. Create **NDI Out TOP**
2. Connect final output
3. Use in OBS or other NDI-compatible software

### Recording

1. Create **Movie File Out TOP**
2. Connect final output
3. Configure codec and save location

---

## Quick Reference: Network Layout

```
┌─────────────────────────────────────────────────────────────────┐
│                         PROJECT ROOT                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐      ┌──────────────────────────────────────┐  │
│  │videodevicein│ ───> │          effects_chain               │  │
│  └─────────────┘      │                                      │  │
│                       │  in1 → [GLSL effects] → out1         │  │
│                       └──────────────────────────────────────┘  │
│                                      │                          │
│                                      ▼                          │
│  ┌─────────────┐      ┌─────────────────────┐                   │
│  │   Scripts   │      │    window_out       │                   │
│  │ (Text DATs) │      └─────────────────────┘                   │
│  └─────────────┘                                                │
│                                                                  │
│  ┌─────────────┐      ┌─────────────────────┐                   │
│  │  UI Panel   │      │   Optional:         │                   │
│  │ (Sliders)   │      │   - NDI Out         │                   │
│  └─────────────┘      │   - Movie File Out  │                   │
│                       └─────────────────────┘                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Troubleshooting

### Black Output
- Check webcam is connected and selected
- Verify GLSL TOP has no compile errors (check Info DAT)
- Ensure connections are correct

### Shader Errors
- Check uniform names match exactly
- Verify vec2/vec3 parameters have correct component count
- Check for missing semicolons in GLSL code

### Performance Issues
- Lower webcam resolution
- Reduce number of active effects
- Check GPU usage in Performance Monitor

### MIDI Not Working
- Verify MIDI In CHOP shows activity
- Check channel/CC numbers match your controller
- Run `midi.toggle()` to enable

---

## Tips & Tricks

1. **Quick Bypass**: Each GLSL TOP has a Bypass toggle - useful for A/B comparison

2. **Save Presets**: Store parameter combinations in the presets JSON file

3. **Feedback Loops**: Try connecting output back to input with a low opacity for trails

4. **Chaining Order**: Generally: distortion → glitch → color effects

5. **Performance**: Use Bypass mode on unused effects rather than removing connections

---

Happy creating!
