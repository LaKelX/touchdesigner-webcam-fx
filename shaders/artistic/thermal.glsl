// Thermal Camera Shader
// Simulates infrared/heat vision camera look
// Use in GLSL TOP - Pixel Shader

uniform int uPalette;           // 0 = classic thermal, 1 = hot iron, 2 = rainbow, 3 = arctic
uniform float uContrast;        // Heat contrast (0.5 to 3.0)
uniform float uInvert;          // Invert heat (0 or 1)
uniform float uNoise;           // Thermal noise amount (0.0 to 0.2)
uniform float uTime;            // For noise animation
uniform float uHotspots;        // Emphasize hot areas (0.0 to 1.0)

out vec4 fragColor;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

// Classic thermal palette (black -> blue -> purple -> red -> orange -> yellow -> white)
vec3 classicThermal(float t) {
    vec3 c;
    if (t < 0.2) {
        c = mix(vec3(0.0, 0.0, 0.2), vec3(0.0, 0.0, 0.8), t * 5.0);
    } else if (t < 0.4) {
        c = mix(vec3(0.0, 0.0, 0.8), vec3(0.5, 0.0, 0.5), (t - 0.2) * 5.0);
    } else if (t < 0.6) {
        c = mix(vec3(0.5, 0.0, 0.5), vec3(1.0, 0.0, 0.0), (t - 0.4) * 5.0);
    } else if (t < 0.8) {
        c = mix(vec3(1.0, 0.0, 0.0), vec3(1.0, 0.5, 0.0), (t - 0.6) * 5.0);
    } else {
        c = mix(vec3(1.0, 0.5, 0.0), vec3(1.0, 1.0, 1.0), (t - 0.8) * 5.0);
    }
    return c;
}

// Hot iron palette (black -> red -> orange -> yellow -> white)
vec3 hotIron(float t) {
    vec3 c;
    if (t < 0.33) {
        c = mix(vec3(0.0), vec3(0.8, 0.0, 0.0), t * 3.0);
    } else if (t < 0.66) {
        c = mix(vec3(0.8, 0.0, 0.0), vec3(1.0, 0.7, 0.0), (t - 0.33) * 3.0);
    } else {
        c = mix(vec3(1.0, 0.7, 0.0), vec3(1.0, 1.0, 1.0), (t - 0.66) * 3.0);
    }
    return c;
}

// Rainbow palette
vec3 rainbow(float t) {
    vec3 c;
    if (t < 0.17) {
        c = mix(vec3(0.5, 0.0, 0.5), vec3(0.0, 0.0, 1.0), t * 6.0);
    } else if (t < 0.33) {
        c = mix(vec3(0.0, 0.0, 1.0), vec3(0.0, 1.0, 1.0), (t - 0.17) * 6.0);
    } else if (t < 0.5) {
        c = mix(vec3(0.0, 1.0, 1.0), vec3(0.0, 1.0, 0.0), (t - 0.33) * 6.0);
    } else if (t < 0.67) {
        c = mix(vec3(0.0, 1.0, 0.0), vec3(1.0, 1.0, 0.0), (t - 0.5) * 6.0);
    } else if (t < 0.83) {
        c = mix(vec3(1.0, 1.0, 0.0), vec3(1.0, 0.5, 0.0), (t - 0.67) * 6.0);
    } else {
        c = mix(vec3(1.0, 0.5, 0.0), vec3(1.0, 0.0, 0.0), (t - 0.83) * 6.0);
    }
    return c;
}

// Arctic palette (cold look - blue -> cyan -> white)
vec3 arctic(float t) {
    vec3 c;
    if (t < 0.33) {
        c = mix(vec3(0.0, 0.0, 0.2), vec3(0.0, 0.3, 0.6), t * 3.0);
    } else if (t < 0.66) {
        c = mix(vec3(0.0, 0.3, 0.6), vec3(0.4, 0.8, 1.0), (t - 0.33) * 3.0);
    } else {
        c = mix(vec3(0.4, 0.8, 1.0), vec3(1.0, 1.0, 1.0), (t - 0.66) * 3.0);
    }
    return c;
}

void main()
{
    vec2 uv = vUV.st;
    vec4 color = texture(sTD2DInputs[0], uv);

    // Calculate luminance (heat value)
    float heat = dot(color.rgb, vec3(0.299, 0.587, 0.114));

    // Apply contrast
    heat = (heat - 0.5) * uContrast + 0.5;
    heat = clamp(heat, 0.0, 1.0);

    // Invert if needed
    if (uInvert > 0.5) {
        heat = 1.0 - heat;
    }

    // Emphasize hotspots
    if (uHotspots > 0.0) {
        heat = pow(heat, 1.0 - uHotspots * 0.5);
    }

    // Add thermal noise
    if (uNoise > 0.0) {
        float noise = (random(uv + uTime) - 0.5) * uNoise;
        heat += noise;
        heat = clamp(heat, 0.0, 1.0);
    }

    // Apply palette
    vec3 thermalColor;
    if (uPalette == 0) {
        thermalColor = classicThermal(heat);
    } else if (uPalette == 1) {
        thermalColor = hotIron(heat);
    } else if (uPalette == 2) {
        thermalColor = rainbow(heat);
    } else {
        thermalColor = arctic(heat);
    }

    fragColor = TDOutputSwizzle(vec4(thermalColor, color.a));
}
