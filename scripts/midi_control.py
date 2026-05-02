# MIDI Controller Mapping for TouchDesigner
# Maps MIDI CC/Notes to effect parameters
# Paste into a Script DAT

"""
SETUP INSTRUCTIONS:
1. Add a MIDI In CHOP (midiin1) and select your controller
2. Create a Text DAT named "midi_control"
3. Paste this code and set Execute to "On"
4. Customize the MIDI_MAP below for your controller
"""

# ============================================
# MIDI MAPPING CONFIGURATION
# ============================================

# Edit this to match your MIDI controller layout
# Format: 'control_name': {'type': 'cc'/'note', 'channel': 1-16, 'number': 0-127}

MIDI_MAP = {
    # Knobs/Sliders (CC)
    'knob1': {'type': 'cc', 'channel': 1, 'number': 1},    # Mod wheel
    'knob2': {'type': 'cc', 'channel': 1, 'number': 2},    # Breath
    'knob3': {'type': 'cc', 'channel': 1, 'number': 7},    # Volume
    'knob4': {'type': 'cc', 'channel': 1, 'number': 10},   # Pan
    'knob5': {'type': 'cc', 'channel': 1, 'number': 11},   # Expression
    'knob6': {'type': 'cc', 'channel': 1, 'number': 74},   # Filter cutoff
    'knob7': {'type': 'cc', 'channel': 1, 'number': 71},   # Resonance
    'knob8': {'type': 'cc', 'channel': 1, 'number': 91},   # Reverb

    # Faders
    'fader1': {'type': 'cc', 'channel': 1, 'number': 20},
    'fader2': {'type': 'cc', 'channel': 1, 'number': 21},
    'fader3': {'type': 'cc', 'channel': 1, 'number': 22},
    'fader4': {'type': 'cc', 'channel': 1, 'number': 23},

    # Buttons/Pads (Notes)
    'pad1': {'type': 'note', 'channel': 10, 'number': 36},
    'pad2': {'type': 'note', 'channel': 10, 'number': 37},
    'pad3': {'type': 'note', 'channel': 10, 'number': 38},
    'pad4': {'type': 'note', 'channel': 10, 'number': 39},
    'pad5': {'type': 'note', 'channel': 10, 'number': 40},
    'pad6': {'type': 'note', 'channel': 10, 'number': 41},
    'pad7': {'type': 'note', 'channel': 10, 'number': 42},
    'pad8': {'type': 'note', 'channel': 10, 'number': 43},
}

# Map MIDI controls to effect parameters
# Format: 'control_name': ('effect_name', 'param_name', min_value, max_value)

EFFECT_MAPPINGS = {
    # Knobs control continuous parameters
    'knob1': ('pinch', 'uAmount', -1.0, 1.0),
    'knob2': ('pinch', 'uRadius', 0.0, 1.0),
    'knob3': ('wave', 'uAmplitude', 0.0, 0.1),
    'knob4': ('wave', 'uFrequency', 1.0, 20.0),
    'knob5': ('rgb_split', 'uAmount', 0.0, 0.05),
    'knob6': ('posterize', 'uLevels', 2.0, 32.0),
    'knob7': ('color_shift', 'uHueShift', -1.0, 1.0),
    'knob8': ('thermal', 'uContrast', 0.5, 3.0),

    # Faders
    'fader1': ('swirl', 'uAngle', -6.28, 6.28),
    'fader2': ('noise_glitch', 'uBlockGlitch', 0.0, 1.0),
    'fader3': ('scanlines', 'uIntensity', 0.0, 1.0),
    'fader4': ('color_shift', 'uSaturation', 0.0, 3.0),
}

# Map pads to effect toggles
TOGGLE_MAPPINGS = {
    'pad1': 'pinch',
    'pad2': 'wave',
    'pad3': 'swirl',
    'pad4': 'rgb_split',
    'pad5': 'pixelate',
    'pad6': 'noise_glitch',
    'pad7': 'posterize',
    'pad8': 'thermal',
}

# ============================================
# MIDI CONTROLLER CLASS
# ============================================

class MIDIController:
    def __init__(self, owner):
        self.owner = owner
        self.enabled = True
        self.last_values = {}
        self.controller = None  # Reference to effect controller

    def process_midi(self, channel, control, value, is_note=False):
        """Process incoming MIDI message"""
        if not self.enabled:
            return

        # Find matching control in map
        control_name = None
        for name, config in MIDI_MAP.items():
            if (config['channel'] == channel and
                config['number'] == control and
                config['type'] == ('note' if is_note else 'cc')):
                control_name = name
                break

        if not control_name:
            return

        # Normalize value to 0-1 range
        normalized = value / 127.0

        # Check for effect parameter mapping
        if control_name in EFFECT_MAPPINGS:
            effect, param, min_val, max_val = EFFECT_MAPPINGS[control_name]
            mapped_value = min_val + normalized * (max_val - min_val)

            self._set_effect_param(effect, param, mapped_value)
            print(f"MIDI: {control_name} -> {effect}.{param} = {mapped_value:.3f}")

        # Check for toggle mapping (only on note on)
        if is_note and value > 0 and control_name in TOGGLE_MAPPINGS:
            effect = TOGGLE_MAPPINGS[control_name]
            self._toggle_effect(effect)
            print(f"MIDI: {control_name} -> toggle {effect}")

    def _set_effect_param(self, effect_name, param_name, value):
        """Set effect parameter via controller or direct access"""
        try:
            if self.controller:
                self.controller.set_param(effect_name, param_name, value)
            else:
                # Direct operator access
                from effect_controller import EFFECTS
                if effect_name in EFFECTS:
                    glsl_name = EFFECTS[effect_name]['glsl']
                    glsl_op = op(glsl_name)
                    if glsl_op:
                        glsl_op.par[param_name] = value
        except Exception as e:
            print(f"Error setting param: {e}")

    def _toggle_effect(self, effect_name):
        """Toggle effect via controller"""
        try:
            if self.controller:
                self.controller.toggle_effect(effect_name)
            else:
                from effect_controller import EFFECTS
                if effect_name in EFFECTS:
                    glsl_name = EFFECTS[effect_name]['glsl']
                    glsl_op = op(glsl_name)
                    if glsl_op:
                        glsl_op.par.bypass = not glsl_op.par.bypass
        except Exception as e:
            print(f"Error toggling: {e}")

    def learn_control(self, control_name, effect_name, param_name, min_val=0.0, max_val=1.0):
        """Dynamically add a new MIDI->effect mapping"""
        EFFECT_MAPPINGS[control_name] = (effect_name, param_name, min_val, max_val)
        print(f"Mapped {control_name} to {effect_name}.{param_name}")

    def toggle(self):
        """Toggle MIDI control on/off"""
        self.enabled = not self.enabled
        status = "ON" if self.enabled else "OFF"
        print(f"MIDI Control: {status}")


# ============================================
# MIDI INPUT CALLBACKS
# ============================================

midi = MIDIController(me)

def onValueChange(channel, index, val, prev):
    """
    Called when MIDI In CHOP value changes
    This should be called from a CHOP Execute DAT monitoring midiin1
    """
    # Parse channel name to get MIDI info
    # Format depends on MIDI In CHOP settings
    # Example: "ch1cc1" or "ch1n36"

    try:
        chan_name = str(channel)

        if 'cc' in chan_name:
            # Control Change
            parts = chan_name.split('cc')
            midi_ch = int(parts[0].replace('ch', ''))
            cc_num = int(parts[1])
            midi.process_midi(midi_ch, cc_num, int(val * 127), is_note=False)

        elif 'n' in chan_name:
            # Note
            parts = chan_name.split('n')
            midi_ch = int(parts[0].replace('ch', ''))
            note_num = int(parts[1])
            midi.process_midi(midi_ch, note_num, int(val * 127), is_note=True)

    except Exception as e:
        pass  # Silently handle parsing errors


# Export helpers
def toggle(): midi.toggle()
def learn(ctrl, fx, param, min_v=0.0, max_v=1.0): midi.learn_control(ctrl, fx, param, min_v, max_v)

print("MIDI Control loaded. Edit MIDI_MAP to match your controller.")
