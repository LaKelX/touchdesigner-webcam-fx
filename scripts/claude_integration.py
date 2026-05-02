# Claude AI Integration for TouchDesigner
# Allows natural language control of effects and dynamic shader generation

"""
SETUP:
1. Install anthropic: pip install anthropic
2. Create a Text DAT named 'claude_integration'
3. Paste this code
4. Set your API key in the ANTHROPIC_API_KEY variable or environment
5. Create a Text DAT for input ('user_input') and output ('ai_response')

USAGE:
- Type commands like "make it more red" or "add a glitch effect"
- Claude will adjust parameters or suggest shader modifications
"""

import json

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False
    print("Install anthropic: pip install anthropic")

# ============================================
# CONFIGURATION
# ============================================

# Set your API key here or use environment variable
ANTHROPIC_API_KEY = ""  # Leave empty to use environment variable

# Effect mappings for natural language control
EFFECT_PARAMS = {
    'pinch': {
        'glsl': 'pinch_glsl',
        'params': {
            'amount': 'uAmount',
            'radius': 'uRadius',
            'intensity': 'uAmount'
        }
    },
    'wave': {
        'glsl': 'wave_glsl',
        'params': {
            'amplitude': 'uAmplitude',
            'frequency': 'uFrequency',
            'speed': 'uSpeed',
            'intensity': 'uAmplitude'
        }
    },
    'swirl': {
        'glsl': 'swirl_glsl',
        'params': {
            'angle': 'uAngle',
            'radius': 'uRadius',
            'intensity': 'uAngle',
            'speed': 'uAnimSpeed'
        }
    },
    'rgb_split': {
        'glsl': 'rgb_split_glsl',
        'params': {
            'amount': 'uAmount',
            'intensity': 'uAmount',
            'angle': 'uAngle'
        }
    },
    'pixelate': {
        'glsl': 'pixelate_glsl',
        'params': {
            'size': 'uPixelSize',
            'intensity': 'uPixelSize'
        }
    },
    'thermal': {
        'glsl': 'thermal_glsl',
        'params': {
            'contrast': 'uContrast',
            'intensity': 'uContrast'
        }
    },
    'edge': {
        'glsl': 'edge_detect_glsl',
        'params': {
            'threshold': 'uThreshold',
            'thickness': 'uThickness'
        }
    },
    'posterize': {
        'glsl': 'posterize_glsl',
        'params': {
            'levels': 'uLevels',
            'contrast': 'uContrast'
        }
    },
    'scanlines': {
        'glsl': 'scanlines_glsl',
        'params': {
            'intensity': 'uIntensity',
            'count': 'uCount',
            'speed': 'uSpeed'
        }
    },
    'color_shift': {
        'glsl': 'color_shift_glsl',
        'params': {
            'hue': 'uHueShift',
            'saturation': 'uSaturation',
            'brightness': 'uBrightness'
        }
    }
}


class ClaudeEffectController:
    def __init__(self):
        self.client = None
        self.conversation_history = []
        self.active_effects = set()

        if HAS_ANTHROPIC:
            api_key = ANTHROPIC_API_KEY or None  # Will use env var if empty
            try:
                self.client = anthropic.Anthropic(api_key=api_key)
                print("Claude AI connected!")
            except Exception as e:
                print(f"Failed to connect to Claude: {e}")

    def process_command(self, user_input):
        """
        Process natural language command and control effects.
        Returns AI response and any actions taken.
        """
        if not self.client:
            return "Claude API not available. Set your API key."

        # Build system prompt with effect knowledge
        system_prompt = """You are an AI assistant integrated into TouchDesigner,
controlling real-time webcam visual effects. You can control these effects:

AVAILABLE EFFECTS:
- pinch: Warps image (params: amount -1 to 1, radius 0-1)
- wave: Ripple distortion (params: amplitude 0-0.1, frequency 1-20, speed 0-5)
- swirl: Spiral twist (params: angle -10 to 10, radius 0-1)
- rgb_split: Chromatic aberration (params: amount 0-0.05)
- pixelate: Pixel blocks (params: size 2-50)
- thermal: Heat vision (params: contrast 0.5-3)
- edge: Edge detection (params: threshold 0-1, thickness 0.5-3)
- posterize: Reduced colors (params: levels 2-16)
- scanlines: CRT effect (params: intensity 0-1, count 100-500)
- color_shift: Hue/saturation (params: hue 0-1, saturation 0-2)

RESPONSE FORMAT:
Always respond with a JSON object containing:
{
    "message": "Your friendly response to the user",
    "actions": [
        {"type": "enable", "effect": "effect_name"},
        {"type": "disable", "effect": "effect_name"},
        {"type": "set_param", "effect": "effect_name", "param": "param_name", "value": 0.5},
        {"type": "bypass_all"},
        {"type": "enable_all"}
    ]
}

Be creative and helpful! Suggest combinations. If user says "make it trippy",
enable swirl + rgb_split + wave with high values."""

        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_input
            })

            # Keep conversation history manageable
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]

            # Call Claude API
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=system_prompt,
                messages=self.conversation_history
            )

            # Parse response
            ai_text = response.content[0].text
            self.conversation_history.append({
                "role": "assistant",
                "content": ai_text
            })

            # Try to parse JSON response
            try:
                # Find JSON in response
                json_start = ai_text.find('{')
                json_end = ai_text.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = ai_text[json_start:json_end]
                    data = json.loads(json_str)

                    # Execute actions
                    actions_taken = self._execute_actions(data.get('actions', []))

                    return data.get('message', ai_text), actions_taken
            except json.JSONDecodeError:
                pass

            return ai_text, []

        except Exception as e:
            return f"Error: {e}", []

    def _execute_actions(self, actions):
        """Execute the actions from Claude's response."""
        results = []

        for action in actions:
            action_type = action.get('type')
            effect = action.get('effect')

            try:
                if action_type == 'enable':
                    self._enable_effect(effect)
                    self.active_effects.add(effect)
                    results.append(f"Enabled {effect}")

                elif action_type == 'disable':
                    self._disable_effect(effect)
                    self.active_effects.discard(effect)
                    results.append(f"Disabled {effect}")

                elif action_type == 'set_param':
                    param = action.get('param')
                    value = action.get('value')
                    self._set_param(effect, param, value)
                    results.append(f"Set {effect}.{param} = {value}")

                elif action_type == 'bypass_all':
                    self._bypass_all()
                    self.active_effects.clear()
                    results.append("Bypassed all effects")

                elif action_type == 'enable_all':
                    self._enable_all()
                    results.append("Enabled all effects")

            except Exception as e:
                results.append(f"Error with {action_type}: {e}")

        return results

    def _enable_effect(self, effect_name):
        """Enable an effect (un-bypass)."""
        if effect_name in EFFECT_PARAMS:
            glsl_name = EFFECT_PARAMS[effect_name]['glsl']
            glsl_op = op(glsl_name)
            if glsl_op:
                glsl_op.par.bypass = False

    def _disable_effect(self, effect_name):
        """Disable an effect (bypass)."""
        if effect_name in EFFECT_PARAMS:
            glsl_name = EFFECT_PARAMS[effect_name]['glsl']
            glsl_op = op(glsl_name)
            if glsl_op:
                glsl_op.par.bypass = True

    def _set_param(self, effect_name, param_name, value):
        """Set a parameter on an effect."""
        if effect_name in EFFECT_PARAMS:
            config = EFFECT_PARAMS[effect_name]
            glsl_name = config['glsl']

            # Map friendly param name to actual uniform name
            actual_param = config['params'].get(param_name, param_name)

            glsl_op = op(glsl_name)
            if glsl_op and hasattr(glsl_op.par, actual_param):
                setattr(glsl_op.par, actual_param, value)

    def _bypass_all(self):
        """Bypass all effects."""
        for effect_name, config in EFFECT_PARAMS.items():
            glsl_op = op(config['glsl'])
            if glsl_op:
                glsl_op.par.bypass = True

    def _enable_all(self):
        """Enable all effects."""
        for effect_name, config in EFFECT_PARAMS.items():
            glsl_op = op(config['glsl'])
            if glsl_op:
                glsl_op.par.bypass = False


# ============================================
# TOUCHDESIGNER INTEGRATION
# ============================================

# Global controller
claude_controller = ClaudeEffectController()


def process_input():
    """
    Call this from a Button or CHOP Execute.
    Reads from 'user_input' Text DAT and writes to 'ai_response' Text DAT.
    """
    input_dat = op('user_input')
    output_dat = op('ai_response')

    if not input_dat or not output_dat:
        print("Create 'user_input' and 'ai_response' Text DATs")
        return

    user_text = input_dat.text.strip()
    if not user_text:
        return

    response, actions = claude_controller.process_command(user_text)

    # Format output
    output_text = f"Claude: {response}\n\n"
    if actions:
        output_text += "Actions taken:\n"
        for action in actions:
            output_text += f"  - {action}\n"

    output_dat.text = output_text

    # Clear input
    input_dat.text = ""


def quick_command(cmd):
    """
    Quick command function - call directly with a string.
    Example: mod.claude_integration.quick_command("make it glitchy")
    """
    response, actions = claude_controller.process_command(cmd)
    print(f"Claude: {response}")
    for action in actions:
        print(f"  Action: {action}")
    return response


# ============================================
# SIMPLE LOCAL COMMANDS (no API needed)
# ============================================

def local_command(cmd):
    """
    Process simple commands locally without API.
    Supports: "enable X", "disable X", "set X param value", "reset", "trippy", "normal"
    """
    cmd = cmd.lower().strip()

    # Preset commands
    if cmd == "trippy" or cmd == "make it trippy":
        _enable_effect('swirl')
        _set_param('swirl', 'angle', 3.0)
        _enable_effect('rgb_split')
        _set_param('rgb_split', 'amount', 0.02)
        _enable_effect('wave')
        print("Trippy mode activated!")
        return

    if cmd == "normal" or cmd == "reset":
        _bypass_all()
        print("Reset to normal")
        return

    if cmd == "glitch" or cmd == "glitchy":
        _enable_effect('rgb_split')
        _enable_effect('scanlines')
        _enable_effect('pixelate')
        _set_param('pixelate', 'size', 8)
        print("Glitch mode!")
        return

    if cmd == "thermal" or cmd == "heat":
        _bypass_all()
        _enable_effect('thermal')
        print("Thermal vision!")
        return

    # Parse commands
    parts = cmd.split()

    if len(parts) >= 2:
        action = parts[0]
        effect = parts[1]

        if action == "enable" or action == "on":
            _enable_effect(effect)
            print(f"Enabled {effect}")
        elif action == "disable" or action == "off":
            _disable_effect(effect)
            print(f"Disabled {effect}")
        elif action == "set" and len(parts) >= 4:
            param = parts[2]
            value = float(parts[3])
            _set_param(effect, param, value)
            print(f"Set {effect}.{param} = {value}")


def _enable_effect(name):
    if name in EFFECT_PARAMS:
        glsl_op = op(EFFECT_PARAMS[name]['glsl'])
        if glsl_op:
            glsl_op.par.bypass = False

def _disable_effect(name):
    if name in EFFECT_PARAMS:
        glsl_op = op(EFFECT_PARAMS[name]['glsl'])
        if glsl_op:
            glsl_op.par.bypass = True

def _set_param(effect, param, value):
    if effect in EFFECT_PARAMS:
        config = EFFECT_PARAMS[effect]
        actual_param = config['params'].get(param, param)
        glsl_op = op(config['glsl'])
        if glsl_op and hasattr(glsl_op.par, actual_param):
            setattr(glsl_op.par, actual_param, value)

def _bypass_all():
    for config in EFFECT_PARAMS.values():
        glsl_op = op(config['glsl'])
        if glsl_op:
            glsl_op.par.bypass = True


print("Claude Integration loaded!")
print("Commands: quick_command('make it trippy') or local_command('enable swirl')")
