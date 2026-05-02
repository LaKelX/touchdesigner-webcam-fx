// Digital Noise Glitch Shader
// Creates random digital artifacts and noise
// Use in GLSL TOP - Pixel Shader

uniform float uNoiseAmount;     // Static noise intensity (0.0 to 1.0)
uniform float uBlockGlitch;     // Block displacement probability (0.0 to 1.0)
uniform float uLineGlitch;      // Horizontal line shift (0.0 to 1.0)
uniform float uColorGlitch;     // Color corruption amount (0.0 to 1.0)
uniform float uTime;            // Animation time
uniform float uGlitchSpeed;     // How often glitches occur

out vec4 fragColor;

// Random functions
float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

float random(float x) {
    return fract(sin(x * 78.233) * 43758.5453);
}

// Block noise
float blockNoise(vec2 uv, float blockSize) {
    vec2 block = floor(uv * blockSize);
    return random(block);
}

void main()
{
    vec2 uv = vUV.st;
    vec2 originalUV = uv;

    // Time-based randomization
    float glitchTime = floor(uTime * uGlitchSpeed);

    // Block glitch - displace rectangular sections
    if (uBlockGlitch > 0.0)
    {
        float blockSize = 8.0 + random(vec2(glitchTime, 0.0)) * 24.0;
        float blockRandom = blockNoise(uv, blockSize);

        if (blockRandom > 1.0 - uBlockGlitch * 0.3)
        {
            float offsetX = (random(vec2(glitchTime, blockRandom)) - 0.5) * 0.2;
            float offsetY = (random(vec2(blockRandom, glitchTime)) - 0.5) * 0.05;
            uv.x += offsetX;
            uv.y += offsetY;
        }
    }

    // Line glitch - horizontal line displacement
    if (uLineGlitch > 0.0)
    {
        float lineRandom = random(vec2(floor(uv.y * 100.0), glitchTime));

        if (lineRandom > 1.0 - uLineGlitch * 0.2)
        {
            uv.x += (random(vec2(floor(uv.y * 100.0), glitchTime + 1.0)) - 0.5) * 0.3;
        }
    }

    // Clamp UV
    uv = clamp(uv, 0.0, 1.0);

    // Sample color
    vec4 color = texture(sTD2DInputs[0], uv);

    // Color glitch - corrupt color channels
    if (uColorGlitch > 0.0)
    {
        float colorRandom = random(vec2(glitchTime, floor(originalUV.y * 50.0)));

        if (colorRandom > 1.0 - uColorGlitch * 0.15)
        {
            // Shift color channels
            int shift = int(mod(floor(random(vec2(colorRandom, glitchTime)) * 6.0), 6.0));

            if (shift == 0) color.rgb = color.rbg;
            else if (shift == 1) color.rgb = color.grb;
            else if (shift == 2) color.rgb = color.gbr;
            else if (shift == 3) color.rgb = color.brg;
            else if (shift == 4) color.rgb = color.bgr;
            // shift == 5 keeps original
        }
    }

    // Static noise overlay
    if (uNoiseAmount > 0.0)
    {
        float noise = random(originalUV + vec2(uTime * 100.0, 0.0));
        noise = (noise - 0.5) * uNoiseAmount;
        color.rgb += vec3(noise);
    }

    // Occasional full-screen flash
    float flashRandom = random(vec2(glitchTime, 999.0));
    if (flashRandom > 0.98 && uBlockGlitch > 0.5)
    {
        color.rgb = 1.0 - color.rgb;  // Invert
    }

    fragColor = TDOutputSwizzle(color);
}
