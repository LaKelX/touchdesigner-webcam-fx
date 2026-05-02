# Audio Reactive Controller for TouchDesigner
# Links audio analysis to effect parameters
# Paste into a Script DAT

"""
SETUP INSTRUCTIONS:
1. Add an Audio Device In CHOP (audiodevicein1)
2. Add an Audio Spectrum CHOP (audiospectrum1)
3. Add an Analyze CHOP (analyze1) for RMS/peak
4. Create a Text DAT named "audio_reactive"
5. Paste this code and set Execute to "On"
"""

# ============================================
# AUDIO REACTIVE MAPPINGS
# ============================================

# Define which effects respond to audio
AUDIO_MAPPINGS = {
    # Bass (20-200 Hz) drives these parameters
    'bass': {
        'pinch': {'param': 'uAmount', 'scale': 0.5, 'offset': 0.0},
        'wave': {'param': 'uAmplitude', 'scale': 0.05, 'offset': 0.0},
        'rgb_split': {'param': 'uAmount', 'scale': 0.02, 'offset': 0.0}
    },

    # Mids (200-2000 Hz) drive these
    'mids': {
        'swirl': {'param': 'uAngle', 'scale': 3.0, 'offset': 0.0},
        'stretch': {'param': 'uStretchY', 'scale': 0.5, 'offset': 0.0},
        'posterize': {'param': 'uLevels', 'scale': 10.0, 'offset': 4.0}
    },

    # Highs (2000-20000 Hz) drive these
    'highs': {
        'noise_glitch': {'param': 'uNoiseAmount', 'scale': 0.3, 'offset': 0.0},
        'scanlines': {'param': 'uFlicker', 'scale': 0.15, 'offset': 0.0},
        'pixelate': {'param': 'uPixelSize', 'scale': 20.0, 'offset': 2.0}
    },

    # Overall volume (RMS) drives these
    'volume': {
        'color_shift': {'param': 'uSaturation', 'scale': 1.5, 'offset': 0.5},
        'thermal': {'param': 'uContrast', 'scale': 1.5, 'offset': 1.0}
    }
}

class AudioReactive:
    def __init__(self, owner):
        self.owner = owner
        self.enabled = True
        self.sensitivity = 1.0
        self.smoothing = 0.8  # Higher = smoother (0-1)

        # Smoothed values
        self.bass = 0.0
        self.mids = 0.0
        self.highs = 0.0
        self.volume = 0.0

        # Reference to effect controller
        self.controller = None

    def update(self):
        """Called every frame to update audio-driven parameters"""
        if not self.enabled:
            return

        # Get audio analysis operators
        spectrum_op = op('audiospectrum1')
        analyze_op = op('analyze1')

        if not spectrum_op or not analyze_op:
            return

        # Get frequency band levels
        try:
            # Assuming spectrum has 512 samples
            num_samples = spectrum_op.numSamples

            # Calculate band averages
            bass_end = int(num_samples * 0.1)  # 0-10% = bass
            mids_end = int(num_samples * 0.4)  # 10-40% = mids

            raw_bass = sum(spectrum_op[i] for i in range(bass_end)) / bass_end
            raw_mids = sum(spectrum_op[i] for i in range(bass_end, mids_end)) / (mids_end - bass_end)
            raw_highs = sum(spectrum_op[i] for i in range(mids_end, num_samples)) / (num_samples - mids_end)

            # Get overall volume from analyze
            raw_volume = analyze_op['chan1'].eval() if analyze_op['chan1'] else 0.0

        except:
            raw_bass = raw_mids = raw_highs = raw_volume = 0.0

        # Apply sensitivity
        raw_bass *= self.sensitivity
        raw_mids *= self.sensitivity
        raw_highs *= self.sensitivity
        raw_volume *= self.sensitivity

        # Smooth the values
        self.bass = self.bass * self.smoothing + raw_bass * (1 - self.smoothing)
        self.mids = self.mids * self.smoothing + raw_mids * (1 - self.smoothing)
        self.highs = self.highs * self.smoothing + raw_highs * (1 - self.smoothing)
        self.volume = self.volume * self.smoothing + raw_volume * (1 - self.smoothing)

        # Apply to effect parameters
        self._apply_mappings()

    def _apply_mappings(self):
        """Apply audio values to effect parameters"""
        bands = {
            'bass': self.bass,
            'mids': self.mids,
            'highs': self.highs,
            'volume': self.volume
        }

        for band_name, effects in AUDIO_MAPPINGS.items():
            band_value = bands.get(band_name, 0.0)

            for effect_name, mapping in effects.items():
                param = mapping['param']
                scale = mapping['scale']
                offset = mapping['offset']

                # Calculate final value
                value = band_value * scale + offset

                # Apply to effect (if controller is set)
                try:
                    if self.controller:
                        self.controller.set_param(effect_name, param, value)
                    else:
                        # Direct operator access
                        from effect_controller import EFFECTS
                        if effect_name in EFFECTS:
                            glsl_name = EFFECTS[effect_name]['glsl']
                            glsl_op = op(glsl_name)
                            if glsl_op:
                                glsl_op.par[param] = value
                except:
                    pass

    def set_sensitivity(self, value):
        """Set overall audio sensitivity (0.1 to 5.0)"""
        self.sensitivity = max(0.1, min(5.0, value))

    def set_smoothing(self, value):
        """Set smoothing amount (0.0 = no smoothing, 0.99 = very smooth)"""
        self.smoothing = max(0.0, min(0.99, value))

    def toggle(self):
        """Toggle audio reactivity on/off"""
        self.enabled = not self.enabled
        status = "ON" if self.enabled else "OFF"
        print(f"Audio Reactive: {status}")

    def get_levels(self):
        """Return current audio levels as dict"""
        return {
            'bass': self.bass,
            'mids': self.mids,
            'highs': self.highs,
            'volume': self.volume
        }


# ============================================
# INITIALIZE
# ============================================

audio = AudioReactive(me)

def onFrameStart(frame):
    """Called every frame - update audio reactive parameters"""
    audio.update()

# Export helpers
def toggle(): audio.toggle()
def set_sensitivity(v): audio.set_sensitivity(v)
def set_smoothing(v): audio.set_smoothing(v)
def levels(): return audio.get_levels()

print("Audio Reactive loaded. Toggle with audio.toggle()")
