# TouchDesigner Webcam Effects Project

A real-time webcam visual effects system with geometric distortion, glitch effects, and artistic filters.

## Project Structure

```
touchdesigner-webcam-fx/
├── README.md                    # This file
├── SETUP_GUIDE.md              # Step-by-step network building guide
├── shaders/
│   ├── distortion/
│   │   ├── pinch.glsl          # Pinch/bulge distortion
│   │   ├── wave.glsl           # Wave ripple effect
│   │   ├── stretch.glsl        # Stretch distortion
│   │   └── swirl.glsl          # Swirl/twist effect
│   ├── glitch/
│   │   ├── rgb_split.glsl      # Chromatic aberration
│   │   ├── pixelate.glsl       # Pixelation effect
│   │   ├── scanlines.glsl      # CRT scanlines
│   │   └── noise_glitch.glsl   # Digital noise glitch
│   └── artistic/
│       ├── edge_detect.glsl    # Edge detection (Sobel)
│       ├── posterize.glsl      # Posterization
│       ├── color_shift.glsl    # Hue/saturation shift
│       └── thermal.glsl        # Thermal camera look
├── scripts/
│   ├── effect_controller.py    # Main effect switching logic
│   ├── audio_reactive.py       # Optional audio reactivity
│   ├── midi_control.py         # MIDI controller mapping
│   ├── hand_tracking.py        # MediaPipe hand/fingertip tracking
│   └── fingertip_touch_chop.py # Script CHOP version for tracking
└── presets/
    └── effect_presets.json     # Saved effect combinations
```

## Quick Start

1. Open TouchDesigner
2. Follow `SETUP_GUIDE.md` to build the network
3. Copy shader code into GLSL TOPs
4. Copy Python scripts into Script DATs
5. Connect your webcam and enjoy!

## Effects Included

### Geometric Distortion
- **Pinch/Bulge**: Warps image toward or away from center
- **Wave/Ripple**: Animated wave distortion
- **Stretch**: Directional stretching
- **Swirl**: Spiral twist effect

### Glitch/Digital
- **RGB Split**: Chromatic aberration/color channel offset
- **Pixelate**: Variable resolution pixelation
- **Scanlines**: Retro CRT monitor effect
- **Noise Glitch**: Random digital artifacts

### Artistic Filters
- **Edge Detection**: Sobel edge finder
- **Posterize**: Reduced color palette
- **Color Shift**: Hue rotation and saturation
- **Thermal**: Heat camera simulation

## Hand Tracking (Fingertip Touch Detection)

Uses MediaPipe to track fingertips and trigger effects when two fingers touch:

### Touch Gestures
| Gesture | Fingers | Action |
|---------|---------|--------|
| Pinch | Thumb + Index | Toggle pinch effect |
| Three-finger | Thumb + Middle | Toggle wave effect |
| Peace Sign | Index + Middle | Toggle swirl |
| Rock Sign | Index + Pinky | Randomize all effects |
| Last Two | Ring + Pinky | Disable all effects |

### Touch-Reactive Visuals
When fingers touch, visual effects appear at the touch point:
- **Ripple**: Expanding waves
- **Glow**: Pulsing light
- **Distort**: Vortex swirl
- **Color Burst**: Rainbow explosion
- **Energy Beam**: Lightning between fingers

### Requirements for Hand Tracking
```bash
pip install mediapipe opencv-python
```

## Controls

- Use sliders to adjust effect intensity
- Chain multiple effects together
- Save and load presets
- Optional MIDI/audio reactivity
- Hand gestures to control effects

## Requirements

- TouchDesigner 2022+ (Free or Commercial)
- Webcam
- GPU with OpenGL 4.1+ support
