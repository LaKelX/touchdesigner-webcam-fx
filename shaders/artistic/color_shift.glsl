// Color Shift / Manipulation Shader
// Hue rotation, saturation, vibrance adjustments
// Use in GLSL TOP - Pixel Shader

uniform float uHueShift;        // Hue rotation (-1.0 to 1.0 = -180 to 180 degrees)
uniform float uSaturation;      // Saturation multiplier (0.0 to 3.0)
uniform float uVibrance;        // Selective saturation (0.0 to 2.0)
uniform float uBrightness;      // Brightness offset (-1.0 to 1.0)
uniform float uContrast;        // Contrast multiplier (0.5 to 2.0)
uniform float uTemperature;     // Warm/cool shift (-1.0 to 1.0)
uniform int uColorBlind;        // Color blindness simulation (0=none, 1=protanopia, 2=deuteranopia, 3=tritanopia)

out vec4 fragColor;

vec3 rgb2hsv(vec3 c) {
    vec4 K = vec4(0.0, -1.0/3.0, 2.0/3.0, -1.0);
    vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
    vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
    float d = q.x - min(q.w, q.y);
    float e = 1.0e-10;
    return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

vec3 hsv2rgb(vec3 c) {
    vec4 K = vec4(1.0, 2.0/3.0, 1.0/3.0, 3.0);
    vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
    return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}

// Color blindness simulation matrices
vec3 simulateColorBlindness(vec3 color, int type) {
    mat3 m;

    if (type == 1) {
        // Protanopia (red-blind)
        m = mat3(
            0.567, 0.433, 0.0,
            0.558, 0.442, 0.0,
            0.0, 0.242, 0.758
        );
    } else if (type == 2) {
        // Deuteranopia (green-blind)
        m = mat3(
            0.625, 0.375, 0.0,
            0.7, 0.3, 0.0,
            0.0, 0.3, 0.7
        );
    } else if (type == 3) {
        // Tritanopia (blue-blind)
        m = mat3(
            0.95, 0.05, 0.0,
            0.0, 0.433, 0.567,
            0.0, 0.475, 0.525
        );
    } else {
        return color;
    }

    return m * color;
}

void main()
{
    vec2 uv = vUV.st;
    vec4 color = texture(sTD2DInputs[0], uv);

    vec3 rgb = color.rgb;

    // Apply brightness
    rgb += uBrightness;

    // Apply contrast
    rgb = (rgb - 0.5) * uContrast + 0.5;

    // Convert to HSV for hue/saturation adjustments
    vec3 hsv = rgb2hsv(clamp(rgb, 0.0, 1.0));

    // Hue shift
    hsv.x = fract(hsv.x + uHueShift * 0.5);

    // Saturation
    hsv.y *= uSaturation;

    // Convert back to RGB
    rgb = hsv2rgb(hsv);

    // Vibrance (selective saturation - affects less saturated colors more)
    float avgColor = (rgb.r + rgb.g + rgb.b) / 3.0;
    float maxColor = max(rgb.r, max(rgb.g, rgb.b));
    float satFactor = 1.0 - (maxColor - avgColor);
    rgb = mix(vec3(avgColor), rgb, 1.0 + uVibrance * satFactor);

    // Temperature (warm/cool)
    if (uTemperature != 0.0) {
        if (uTemperature > 0.0) {
            // Warm (add red/yellow, reduce blue)
            rgb.r += uTemperature * 0.1;
            rgb.b -= uTemperature * 0.1;
        } else {
            // Cool (add blue, reduce red/yellow)
            rgb.b -= uTemperature * 0.1;
            rgb.r += uTemperature * 0.1;
        }
    }

    // Color blindness simulation
    if (uColorBlind > 0) {
        rgb = simulateColorBlindness(rgb, uColorBlind);
    }

    // Clamp final result
    rgb = clamp(rgb, 0.0, 1.0);

    fragColor = TDOutputSwizzle(vec4(rgb, color.a));
}
