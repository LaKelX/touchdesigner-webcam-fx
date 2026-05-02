# Fingertip Touch Detection - Script CHOP Version
# Outputs fingertip positions and touch states as CHOP channels
# For use in TouchDesigner Script CHOP

"""
SETUP:
1. Create a Script CHOP
2. Paste this code into the Script CHOP's callbacks
3. Set Num Channels based on outputs needed
4. Connect output to GLSL TOP uniforms

OUTPUT CHANNELS:
- thumb_x, thumb_y, thumb_z
- index_x, index_y, index_z
- middle_x, middle_y, middle_z
- ring_x, ring_y, ring_z
- pinky_x, pinky_y, pinky_z
- touch_thumb_index (0 or 1)
- touch_thumb_middle (0 or 1)
- touch_index_middle (0 or 1)
- touch_point1_x, touch_point1_y
- touch_point2_x, touch_point2_y
- touch_active (0 or 1)
"""

import numpy as np

try:
    import mediapipe as mp
    import cv2
    HAS_MEDIAPIPE = True
except:
    HAS_MEDIAPIPE = False

# Fingertip indices
TIPS = {'thumb': 4, 'index': 8, 'middle': 12, 'ring': 16, 'pinky': 20}

# Touch threshold
TOUCH_DIST = 0.05

# Global state
_hands = None
_last_landmarks = None

def onSetupParameters(scriptOp):
    """Setup custom parameters"""
    page = scriptOp.appendCustomPage('Hand Tracking')

    # Enable toggle
    page.appendToggle('Enable', label='Enable Tracking')[0].default = True

    # Threshold
    page.appendFloat('Threshold', label='Touch Threshold')[0].default = 0.05
    page.appendFloat('Threshold')[0].min = 0.01
    page.appendFloat('Threshold')[0].max = 0.2

    # Debug
    page.appendToggle('Debug', label='Debug Mode')[0].default = False

def onCook(scriptOp):
    """Main cook - process hand tracking"""
    global _hands, _last_landmarks

    if not HAS_MEDIAPIPE:
        scriptOp.clear()
        return

    # Initialize MediaPipe if needed
    if _hands is None:
        _hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )

    # Get input frame
    input_top = scriptOp.inputs[0] if len(scriptOp.inputs) > 0 else op('videodevicein1')

    if input_top is None:
        scriptOp.clear()
        return

    # Get frame as numpy array
    try:
        frame = input_top.numpyArray()
        if frame is None:
            scriptOp.clear()
            return

        # Convert to uint8 RGB
        if frame.dtype != np.uint8:
            frame = (frame * 255).astype(np.uint8)

        if len(frame.shape) == 3 and frame.shape[2] == 4:
            frame = frame[:, :, :3]  # Remove alpha

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    except Exception as e:
        scriptOp.clear()
        return

    # Process with MediaPipe
    results = _hands.process(frame_rgb)

    # Setup output channels
    scriptOp.clear()

    # Channel names
    channels = []
    for finger in TIPS.keys():
        channels.extend([f'{finger}_x', f'{finger}_y', f'{finger}_z'])

    # Touch channels
    touch_pairs = [
        ('thumb', 'index'),
        ('thumb', 'middle'),
        ('thumb', 'ring'),
        ('thumb', 'pinky'),
        ('index', 'middle'),
        ('index', 'ring'),
        ('middle', 'ring'),
    ]

    for f1, f2 in touch_pairs:
        channels.append(f'touch_{f1}_{f2}')

    channels.extend(['touch_point1_x', 'touch_point1_y'])
    channels.extend(['touch_point2_x', 'touch_point2_y'])
    channels.append('touch_active')
    channels.append('touch_intensity')

    # Create channels
    for ch_name in channels:
        scriptOp.appendChan(ch_name)

    # Default values
    for ch in scriptOp.chans():
        ch[0] = 0.0

    # Process hand landmarks
    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        _last_landmarks = hand

        # Extract fingertip positions
        positions = {}
        for finger, idx in TIPS.items():
            lm = hand.landmark[idx]
            positions[finger] = (lm.x, lm.y, lm.z)

            # Output to channels
            scriptOp[f'{finger}_x'][0] = lm.x
            scriptOp[f'{finger}_y'][0] = lm.y
            scriptOp[f'{finger}_z'][0] = lm.z

        # Check touches
        threshold = scriptOp.par.Threshold.eval() if hasattr(scriptOp.par, 'Threshold') else TOUCH_DIST
        active_touch = None
        touch_intensity = 0.0

        for f1, f2 in touch_pairs:
            if f1 in positions and f2 in positions:
                p1 = positions[f1]
                p2 = positions[f2]

                # 2D distance (more reliable than 3D)
                dist = np.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

                is_touching = dist < threshold

                scriptOp[f'touch_{f1}_{f2}'][0] = 1.0 if is_touching else 0.0

                if is_touching and active_touch is None:
                    active_touch = (f1, f2, p1, p2)
                    # Calculate intensity based on how close the touch is
                    touch_intensity = 1.0 - (dist / threshold)
                    touch_intensity = max(0.0, min(1.0, touch_intensity))

        # Output touch point for shader
        if active_touch:
            f1, f2, p1, p2 = active_touch

            # Touch point is midpoint between fingers
            scriptOp['touch_point1_x'][0] = (p1[0] + p2[0]) / 2.0
            scriptOp['touch_point1_y'][0] = (p1[1] + p2[1]) / 2.0
            scriptOp['touch_point2_x'][0] = p2[0]
            scriptOp['touch_point2_y'][0] = p2[1]
            scriptOp['touch_active'][0] = 1.0
            scriptOp['touch_intensity'][0] = touch_intensity
        else:
            scriptOp['touch_active'][0] = 0.0
            scriptOp['touch_intensity'][0] = 0.0

    return

def onPulse(par):
    """Handle parameter pulses"""
    pass
