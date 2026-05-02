# Hand Tracking with Fingertip Touch Detection for TouchDesigner
# Uses MediaPipe for hand landmark detection
# Triggers effects when two fingertips touch

"""
SETUP INSTRUCTIONS:
1. Install MediaPipe: pip install mediapipe opencv-python
2. Create a Script CHOP or use with a Python Script TOP
3. Create a Text DAT named "hand_tracking"
4. Paste this code and set Execute to "On"
5. Connect webcam input for processing

FINGERTIP INDICES (MediaPipe):
- Thumb tip: 4
- Index tip: 8
- Middle tip: 12
- Ring tip: 16
- Pinky tip: 20
"""

import numpy as np

# Try to import MediaPipe (may need installation)
try:
    import mediapipe as mp
    import cv2
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("MediaPipe not installed. Run: pip install mediapipe opencv-python")

# ============================================
# CONFIGURATION
# ============================================

# Fingertip landmark indices
FINGERTIPS = {
    'thumb': 4,
    'index': 8,
    'middle': 12,
    'ring': 16,
    'pinky': 20
}

# Touch detection threshold (normalized distance)
TOUCH_THRESHOLD = 0.05  # Adjust based on camera distance

# Which finger combinations trigger effects
TOUCH_MAPPINGS = {
    ('thumb', 'index'): {
        'action': 'toggle_effect',
        'effect': 'pinch',
        'description': 'Pinch gesture - toggle pinch effect'
    },
    ('thumb', 'middle'): {
        'action': 'toggle_effect',
        'effect': 'wave',
        'description': 'Toggle wave effect'
    },
    ('thumb', 'ring'): {
        'action': 'toggle_effect',
        'effect': 'rgb_split',
        'description': 'Toggle RGB split'
    },
    ('thumb', 'pinky'): {
        'action': 'toggle_effect',
        'effect': 'thermal',
        'description': 'Toggle thermal vision'
    },
    ('index', 'middle'): {
        'action': 'toggle_effect',
        'effect': 'swirl',
        'description': 'Peace sign - toggle swirl'
    },
    ('index', 'ring'): {
        'action': 'toggle_effect',
        'effect': 'posterize',
        'description': 'Toggle posterize'
    },
    ('middle', 'ring'): {
        'action': 'toggle_effect',
        'effect': 'edge_detect',
        'description': 'Toggle edge detection'
    },
    ('index', 'pinky'): {
        'action': 'randomize_all',
        'description': 'Rock sign - randomize effects'
    },
    ('ring', 'pinky'): {
        'action': 'disable_all',
        'description': 'Disable all effects'
    }
}

# Continuous gesture controls (based on finger positions)
GESTURE_CONTROLS = {
    'pinch_distance': {
        'fingers': ('thumb', 'index'),
        'effect': 'pinch',
        'param': 'uAmount',
        'min_val': -1.0,
        'max_val': 1.0,
        'description': 'Pinch distance controls pinch amount'
    },
    'spread_fingers': {
        'fingers': ('index', 'pinky'),
        'effect': 'pixelate',
        'param': 'uPixelSize',
        'min_val': 2.0,
        'max_val': 50.0,
        'description': 'Finger spread controls pixel size'
    }
}


# ============================================
# HAND TRACKER CLASS
# ============================================

class HandTracker:
    def __init__(self, owner=None):
        self.owner = owner
        self.enabled = True
        self.debug_mode = True

        # MediaPipe setup
        if MEDIAPIPE_AVAILABLE:
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            )
            self.mp_draw = mp.solutions.drawing_utils
        else:
            self.hands = None

        # Tracking state
        self.fingertip_positions = {}  # {finger_name: (x, y, z)}
        self.touch_states = {}  # {(finger1, finger2): True/False}
        self.touch_cooldowns = {}  # Prevent rapid re-triggering
        self.cooldown_frames = 15  # Frames to wait before re-trigger

        # Effect controller reference
        self.controller = None

        # Callbacks
        self.on_touch_callbacks = []
        self.on_release_callbacks = []

    def process_frame(self, frame):
        """
        Process a video frame and detect hand landmarks.

        Args:
            frame: numpy array (BGR or RGB image)

        Returns:
            dict with fingertip positions and touch events
        """
        if not self.enabled or not MEDIAPIPE_AVAILABLE:
            return None

        # Convert BGR to RGB if needed
        if len(frame.shape) == 3 and frame.shape[2] == 3:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        else:
            rgb_frame = frame

        # Process with MediaPipe
        results = self.hands.process(rgb_frame)

        # Reset positions
        self.fingertip_positions = {}

        if results.multi_hand_landmarks:
            for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                hand_prefix = f"hand{hand_idx}_"

                # Extract fingertip positions
                for finger_name, landmark_idx in FINGERTIPS.items():
                    landmark = hand_landmarks.landmark[landmark_idx]
                    key = f"{hand_prefix}{finger_name}"
                    self.fingertip_positions[key] = (
                        landmark.x,  # 0-1 normalized
                        landmark.y,  # 0-1 normalized
                        landmark.z   # Depth (negative = toward camera)
                    )

                # For single hand, also store without prefix
                if hand_idx == 0:
                    for finger_name, landmark_idx in FINGERTIPS.items():
                        landmark = hand_landmarks.landmark[landmark_idx]
                        self.fingertip_positions[finger_name] = (
                            landmark.x,
                            landmark.y,
                            landmark.z
                        )

        # Check for touches
        touch_events = self._check_touches()

        # Update cooldowns
        self._update_cooldowns()

        return {
            'fingertips': self.fingertip_positions.copy(),
            'touches': touch_events,
            'hand_detected': len(self.fingertip_positions) > 0
        }

    def _check_touches(self):
        """Check if any fingertip pairs are touching."""
        touch_events = []

        for (finger1, finger2), mapping in TOUCH_MAPPINGS.items():
            # Check if both fingers are detected
            if finger1 not in self.fingertip_positions or finger2 not in self.fingertip_positions:
                # Check if touch was released
                if self.touch_states.get((finger1, finger2), False):
                    self.touch_states[(finger1, finger2)] = False
                    self._on_touch_release(finger1, finger2, mapping)
                continue

            # Calculate distance between fingertips
            pos1 = self.fingertip_positions[finger1]
            pos2 = self.fingertip_positions[finger2]

            distance = self._calculate_distance(pos1, pos2)

            # Check for touch
            is_touching = distance < TOUCH_THRESHOLD
            was_touching = self.touch_states.get((finger1, finger2), False)

            # Touch started
            if is_touching and not was_touching:
                cooldown_key = (finger1, finger2)
                if cooldown_key not in self.touch_cooldowns or self.touch_cooldowns[cooldown_key] <= 0:
                    self.touch_states[(finger1, finger2)] = True
                    self.touch_cooldowns[cooldown_key] = self.cooldown_frames

                    event = self._on_touch_start(finger1, finger2, mapping, distance)
                    if event:
                        touch_events.append(event)

            # Touch ended
            elif not is_touching and was_touching:
                self.touch_states[(finger1, finger2)] = False
                self._on_touch_release(finger1, finger2, mapping)

        # Update continuous gesture controls
        self._update_gesture_controls()

        return touch_events

    def _calculate_distance(self, pos1, pos2):
        """Calculate 2D distance between two positions (ignoring depth for reliability)."""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        return np.sqrt(dx*dx + dy*dy)

    def _calculate_distance_3d(self, pos1, pos2):
        """Calculate 3D distance between two positions."""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        dz = (pos1[2] - pos2[2]) * 0.5  # Reduce Z influence
        return np.sqrt(dx*dx + dy*dy + dz*dz)

    def _on_touch_start(self, finger1, finger2, mapping, distance):
        """Handle touch start event."""
        action = mapping.get('action', 'none')

        if self.debug_mode:
            print(f"TOUCH: {finger1} + {finger2} ({mapping.get('description', '')})")

        # Execute action
        if action == 'toggle_effect':
            effect = mapping.get('effect')
            if effect:
                self._toggle_effect(effect)

        elif action == 'randomize_all':
            self._randomize_all_effects()

        elif action == 'disable_all':
            self._disable_all_effects()

        elif action == 'custom':
            callback = mapping.get('callback')
            if callback and callable(callback):
                callback(finger1, finger2, distance)

        # Call registered callbacks
        for callback in self.on_touch_callbacks:
            callback(finger1, finger2, mapping)

        return {
            'type': 'touch_start',
            'fingers': (finger1, finger2),
            'action': action,
            'distance': distance
        }

    def _on_touch_release(self, finger1, finger2, mapping):
        """Handle touch release event."""
        if self.debug_mode:
            print(f"RELEASE: {finger1} + {finger2}")

        for callback in self.on_release_callbacks:
            callback(finger1, finger2, mapping)

    def _update_gesture_controls(self):
        """Update continuous parameter controls based on finger positions."""
        for gesture_name, config in GESTURE_CONTROLS.items():
            finger1, finger2 = config['fingers']

            if finger1 not in self.fingertip_positions or finger2 not in self.fingertip_positions:
                continue

            pos1 = self.fingertip_positions[finger1]
            pos2 = self.fingertip_positions[finger2]

            # Calculate distance and map to parameter range
            distance = self._calculate_distance(pos1, pos2)

            # Normalize distance (0.02 to 0.4 typical range)
            normalized = (distance - 0.02) / 0.38
            normalized = max(0.0, min(1.0, normalized))

            # Map to parameter range
            min_val = config['min_val']
            max_val = config['max_val']
            value = min_val + normalized * (max_val - min_val)

            # Apply to effect
            effect = config['effect']
            param = config['param']
            self._set_effect_param(effect, param, value)

    def _update_cooldowns(self):
        """Decrement touch cooldowns."""
        for key in list(self.touch_cooldowns.keys()):
            if self.touch_cooldowns[key] > 0:
                self.touch_cooldowns[key] -= 1

    # ============================================
    # EFFECT CONTROL METHODS
    # ============================================

    def _toggle_effect(self, effect_name):
        """Toggle an effect on/off."""
        try:
            if self.controller:
                self.controller.toggle_effect(effect_name)
            else:
                # Direct TouchDesigner access
                from effect_controller import EFFECTS
                if effect_name in EFFECTS:
                    glsl_name = EFFECTS[effect_name]['glsl']
                    glsl_op = op(glsl_name)
                    if glsl_op:
                        glsl_op.par.bypass = not glsl_op.par.bypass
                        status = "OFF" if glsl_op.par.bypass else "ON"
                        print(f"Effect {effect_name}: {status}")
        except Exception as e:
            print(f"Error toggling effect: {e}")

    def _set_effect_param(self, effect_name, param_name, value):
        """Set an effect parameter."""
        try:
            if self.controller:
                self.controller.set_param(effect_name, param_name, value)
            else:
                from effect_controller import EFFECTS
                if effect_name in EFFECTS:
                    glsl_name = EFFECTS[effect_name]['glsl']
                    glsl_op = op(glsl_name)
                    if glsl_op and hasattr(glsl_op.par, param_name):
                        setattr(glsl_op.par, param_name, value)
        except:
            pass

    def _randomize_all_effects(self):
        """Randomize parameters for all active effects."""
        try:
            if self.controller:
                for effect in self.controller.active_effects:
                    self.controller.randomize_effect(effect)
            print("Randomized all effects!")
        except Exception as e:
            print(f"Error randomizing: {e}")

    def _disable_all_effects(self):
        """Disable all effects."""
        try:
            if self.controller:
                self.controller.disable_all()
            else:
                from effect_controller import EFFECTS
                for effect_name, config in EFFECTS.items():
                    glsl_op = op(config['glsl'])
                    if glsl_op:
                        glsl_op.par.bypass = True
            print("All effects disabled!")
        except Exception as e:
            print(f"Error disabling: {e}")

    # ============================================
    # PUBLIC METHODS
    # ============================================

    def toggle(self):
        """Toggle hand tracking on/off."""
        self.enabled = not self.enabled
        status = "ON" if self.enabled else "OFF"
        print(f"Hand Tracking: {status}")

    def set_touch_threshold(self, threshold):
        """Set the touch detection threshold (0.01 to 0.2)."""
        global TOUCH_THRESHOLD
        TOUCH_THRESHOLD = max(0.01, min(0.2, threshold))
        print(f"Touch threshold: {TOUCH_THRESHOLD}")

    def add_touch_callback(self, callback):
        """Add a callback function for touch events."""
        self.on_touch_callbacks.append(callback)

    def add_release_callback(self, callback):
        """Add a callback function for release events."""
        self.on_release_callbacks.append(callback)

    def get_fingertip_positions(self):
        """Get current fingertip positions."""
        return self.fingertip_positions.copy()

    def is_touching(self, finger1, finger2):
        """Check if two fingers are currently touching."""
        return self.touch_states.get((finger1, finger2), False)

    def draw_debug(self, frame):
        """Draw debug visualization on frame."""
        if not MEDIAPIPE_AVAILABLE:
            return frame

        h, w = frame.shape[:2]

        # Draw fingertip positions
        for finger, pos in self.fingertip_positions.items():
            if '_' in finger:  # Skip prefixed (multi-hand) entries
                continue

            x = int(pos[0] * w)
            y = int(pos[1] * h)

            # Color based on touch state
            color = (0, 255, 0)  # Green default

            for (f1, f2), is_touching in self.touch_states.items():
                if is_touching and (finger == f1 or finger == f2):
                    color = (0, 0, 255)  # Red when touching
                    break

            cv2.circle(frame, (x, y), 10, color, -1)
            cv2.putText(frame, finger[:1].upper(), (x-5, y+5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        # Draw lines between touching fingers
        for (f1, f2), is_touching in self.touch_states.items():
            if is_touching and f1 in self.fingertip_positions and f2 in self.fingertip_positions:
                pos1 = self.fingertip_positions[f1]
                pos2 = self.fingertip_positions[f2]

                pt1 = (int(pos1[0] * w), int(pos1[1] * h))
                pt2 = (int(pos2[0] * w), int(pos2[1] * h))

                cv2.line(frame, pt1, pt2, (0, 0, 255), 3)

        return frame


# ============================================
# TOUCHDESIGNER INTEGRATION
# ============================================

# Global tracker instance
tracker = HandTracker(me if 'me' in dir() else None)

def onFrameStart(frame):
    """Called every frame - process hand tracking."""
    # Get webcam frame from TOP
    webcam_top = op('videodevicein1')
    if not webcam_top:
        return

    # Convert TOP to numpy array
    try:
        frame = webcam_top.numpyArray()
        if frame is not None:
            result = tracker.process_frame(frame)
    except:
        pass

def onCook(scriptOp):
    """Alternative: Called when Script TOP cooks."""
    pass


# ============================================
# EXPORT HELPERS
# ============================================

def toggle():
    tracker.toggle()

def set_threshold(t):
    tracker.set_touch_threshold(t)

def get_positions():
    return tracker.get_fingertip_positions()

def is_touching(f1, f2):
    return tracker.is_touching(f1, f2)

def set_debug(enabled):
    tracker.debug_mode = enabled

print("Hand Tracking loaded!")
print("Touch gestures:")
for (f1, f2), mapping in TOUCH_MAPPINGS.items():
    print(f"  {f1} + {f2}: {mapping.get('description', mapping.get('action'))}")
