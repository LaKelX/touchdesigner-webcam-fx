# Effect Controller for TouchDesigner
# Paste this into a Script DAT (text DAT with execute=on)
# Controls effect switching and parameter management

"""
SETUP INSTRUCTIONS:
1. Create a Text DAT named "effect_controller"
2. Paste this code into it
3. Set DAT Execute to "On"
4. Connect to the effect chain via parameter references
"""

# ============================================
# EFFECT DEFINITIONS
# ============================================

EFFECTS = {
    # Distortion Effects
    'pinch': {
        'glsl': 'pinch_glsl',
        'params': {
            'uAmount': {'default': 0.5, 'min': -1.0, 'max': 1.0},
            'uRadius': {'default': 0.5, 'min': 0.0, 'max': 1.0},
            'uCenter': {'default': [0.5, 0.5], 'type': 'vec2'}
        }
    },
    'wave': {
        'glsl': 'wave_glsl',
        'params': {
            'uAmplitude': {'default': 0.02, 'min': 0.0, 'max': 0.1},
            'uFrequency': {'default': 5.0, 'min': 1.0, 'max': 20.0},
            'uSpeed': {'default': 1.0, 'min': 0.0, 'max': 5.0},
            'uWaveType': {'default': 0, 'min': 0, 'max': 3, 'type': 'int'}
        }
    },
    'stretch': {
        'glsl': 'stretch_glsl',
        'params': {
            'uStretchX': {'default': 0.0, 'min': -1.0, 'max': 1.0},
            'uStretchY': {'default': 0.0, 'min': -1.0, 'max': 1.0},
            'uCenter': {'default': [0.5, 0.5], 'type': 'vec2'},
            'uFalloff': {'default': 1.0, 'min': 0.1, 'max': 2.0}
        }
    },
    'swirl': {
        'glsl': 'swirl_glsl',
        'params': {
            'uAngle': {'default': 1.0, 'min': -6.28, 'max': 6.28},
            'uRadius': {'default': 0.5, 'min': 0.0, 'max': 1.0},
            'uCenter': {'default': [0.5, 0.5], 'type': 'vec2'},
            'uAnimSpeed': {'default': 0.0, 'min': 0.0, 'max': 2.0}
        }
    },

    # Glitch Effects
    'rgb_split': {
        'glsl': 'rgb_split_glsl',
        'params': {
            'uAmount': {'default': 0.01, 'min': 0.0, 'max': 0.05},
            'uAngle': {'default': 0.0, 'min': -3.14, 'max': 3.14},
            'uMode': {'default': 0, 'min': 0, 'max': 2, 'type': 'int'}
        }
    },
    'pixelate': {
        'glsl': 'pixelate_glsl',
        'params': {
            'uPixelSize': {'default': 10.0, 'min': 1.0, 'max': 100.0},
            'uShape': {'default': 0, 'min': 0, 'max': 2, 'type': 'int'},
            'uSmooth': {'default': 0.0, 'min': 0.0, 'max': 1.0}
        }
    },
    'scanlines': {
        'glsl': 'scanlines_glsl',
        'params': {
            'uIntensity': {'default': 0.3, 'min': 0.0, 'max': 1.0},
            'uCount': {'default': 300.0, 'min': 100.0, 'max': 1000.0},
            'uSpeed': {'default': 0.0, 'min': -5.0, 'max': 5.0},
            'uStyle': {'default': 0, 'min': 0, 'max': 3, 'type': 'int'},
            'uFlicker': {'default': 0.05, 'min': 0.0, 'max': 0.2},
            'uVignette': {'default': 0.3, 'min': 0.0, 'max': 1.0}
        }
    },
    'noise_glitch': {
        'glsl': 'noise_glitch_glsl',
        'params': {
            'uNoiseAmount': {'default': 0.1, 'min': 0.0, 'max': 1.0},
            'uBlockGlitch': {'default': 0.3, 'min': 0.0, 'max': 1.0},
            'uLineGlitch': {'default': 0.2, 'min': 0.0, 'max': 1.0},
            'uColorGlitch': {'default': 0.2, 'min': 0.0, 'max': 1.0},
            'uGlitchSpeed': {'default': 10.0, 'min': 1.0, 'max': 60.0}
        }
    },

    # Artistic Effects
    'edge_detect': {
        'glsl': 'edge_detect_glsl',
        'params': {
            'uThreshold': {'default': 0.2, 'min': 0.0, 'max': 1.0},
            'uThickness': {'default': 1.0, 'min': 1.0, 'max': 5.0},
            'uMode': {'default': 0, 'min': 0, 'max': 3, 'type': 'int'},
            'uEdgeColor': {'default': [1.0, 1.0, 1.0], 'type': 'vec3'},
            'uMix': {'default': 0.0, 'min': 0.0, 'max': 1.0}
        }
    },
    'posterize': {
        'glsl': 'posterize_glsl',
        'params': {
            'uLevels': {'default': 6.0, 'min': 2.0, 'max': 32.0},
            'uMode': {'default': 0, 'min': 0, 'max': 2, 'type': 'int'},
            'uContrast': {'default': 1.2, 'min': 0.5, 'max': 2.0},
            'uSaturation': {'default': 1.2, 'min': 0.0, 'max': 2.0},
            'uTint': {'default': [1.0, 1.0, 1.0], 'type': 'vec3'}
        }
    },
    'color_shift': {
        'glsl': 'color_shift_glsl',
        'params': {
            'uHueShift': {'default': 0.0, 'min': -1.0, 'max': 1.0},
            'uSaturation': {'default': 1.0, 'min': 0.0, 'max': 3.0},
            'uVibrance': {'default': 0.0, 'min': 0.0, 'max': 2.0},
            'uBrightness': {'default': 0.0, 'min': -1.0, 'max': 1.0},
            'uContrast': {'default': 1.0, 'min': 0.5, 'max': 2.0},
            'uTemperature': {'default': 0.0, 'min': -1.0, 'max': 1.0},
            'uColorBlind': {'default': 0, 'min': 0, 'max': 3, 'type': 'int'}
        }
    },
    'thermal': {
        'glsl': 'thermal_glsl',
        'params': {
            'uPalette': {'default': 0, 'min': 0, 'max': 3, 'type': 'int'},
            'uContrast': {'default': 1.5, 'min': 0.5, 'max': 3.0},
            'uInvert': {'default': 0.0, 'min': 0.0, 'max': 1.0},
            'uNoise': {'default': 0.05, 'min': 0.0, 'max': 0.2},
            'uHotspots': {'default': 0.3, 'min': 0.0, 'max': 1.0}
        }
    }
}

# ============================================
# CONTROLLER CLASS
# ============================================

class EffectController:
    def __init__(self, owner):
        self.owner = owner
        self.active_effects = []
        self.current_preset = 'default'

    def enable_effect(self, effect_name, slot=0):
        """Enable an effect in a specific slot"""
        if effect_name not in EFFECTS:
            print(f"Effect '{effect_name}' not found")
            return

        effect = EFFECTS[effect_name]
        glsl_op = op(effect['glsl'])

        if glsl_op:
            glsl_op.par.bypass = False

            # Set default parameters
            for param, config in effect['params'].items():
                self.set_param(effect_name, param, config['default'])

            if effect_name not in self.active_effects:
                self.active_effects.append(effect_name)

            print(f"Enabled: {effect_name}")

    def disable_effect(self, effect_name):
        """Disable an effect"""
        if effect_name in EFFECTS:
            glsl_op = op(EFFECTS[effect_name]['glsl'])
            if glsl_op:
                glsl_op.par.bypass = True

            if effect_name in self.active_effects:
                self.active_effects.remove(effect_name)

            print(f"Disabled: {effect_name}")

    def toggle_effect(self, effect_name):
        """Toggle an effect on/off"""
        if effect_name in self.active_effects:
            self.disable_effect(effect_name)
        else:
            self.enable_effect(effect_name)

    def set_param(self, effect_name, param_name, value):
        """Set a parameter value for an effect"""
        if effect_name not in EFFECTS:
            return

        effect = EFFECTS[effect_name]
        if param_name not in effect['params']:
            return

        glsl_op = op(effect['glsl'])
        if glsl_op:
            # Handle different parameter types
            param_config = effect['params'][param_name]
            param_type = param_config.get('type', 'float')

            if param_type == 'vec2':
                glsl_op.par[param_name + '1'] = value[0]
                glsl_op.par[param_name + '2'] = value[1]
            elif param_type == 'vec3':
                glsl_op.par[param_name + '1'] = value[0]
                glsl_op.par[param_name + '2'] = value[1]
                glsl_op.par[param_name + '3'] = value[2]
            else:
                glsl_op.par[param_name] = value

    def get_param(self, effect_name, param_name):
        """Get current parameter value"""
        if effect_name not in EFFECTS:
            return None

        effect = EFFECTS[effect_name]
        glsl_op = op(effect['glsl'])

        if glsl_op:
            param_config = effect['params'].get(param_name, {})
            param_type = param_config.get('type', 'float')

            if param_type == 'vec2':
                return [glsl_op.par[param_name + '1'].eval(),
                        glsl_op.par[param_name + '2'].eval()]
            elif param_type == 'vec3':
                return [glsl_op.par[param_name + '1'].eval(),
                        glsl_op.par[param_name + '2'].eval(),
                        glsl_op.par[param_name + '3'].eval()]
            else:
                return glsl_op.par[param_name].eval()

        return None

    def randomize_effect(self, effect_name):
        """Randomize all parameters for an effect"""
        import random

        if effect_name not in EFFECTS:
            return

        effect = EFFECTS[effect_name]

        for param_name, config in effect['params'].items():
            param_type = config.get('type', 'float')

            if param_type in ['int', 'float']:
                min_val = config.get('min', 0)
                max_val = config.get('max', 1)

                if param_type == 'int':
                    value = random.randint(int(min_val), int(max_val))
                else:
                    value = random.uniform(min_val, max_val)

                self.set_param(effect_name, param_name, value)

    def reset_effect(self, effect_name):
        """Reset effect to default parameters"""
        if effect_name not in EFFECTS:
            return

        effect = EFFECTS[effect_name]

        for param_name, config in effect['params'].items():
            self.set_param(effect_name, param_name, config['default'])

    def disable_all(self):
        """Disable all effects"""
        for effect_name in list(self.active_effects):
            self.disable_effect(effect_name)

    def list_effects(self):
        """Print all available effects"""
        print("\n=== Available Effects ===")
        for category in ['Distortion', 'Glitch', 'Artistic']:
            print(f"\n{category}:")
            for name, effect in EFFECTS.items():
                status = "ON" if name in self.active_effects else "OFF"
                print(f"  - {name}: [{status}]")


# ============================================
# INITIALIZE
# ============================================

# Create global controller instance
controller = EffectController(me)

# Helper functions for keyboard/MIDI/OSC callbacks
def enable(name): controller.enable_effect(name)
def disable(name): controller.disable_effect(name)
def toggle(name): controller.toggle_effect(name)
def set_param(effect, param, value): controller.set_param(effect, param, value)
def randomize(name): controller.randomize_effect(name)
def reset(name): controller.reset_effect(name)
def disable_all(): controller.disable_all()
def list_effects(): controller.list_effects()

print("Effect Controller loaded. Use controller.enable_effect('name') to start.")
