// CRT Scanlines Shader
// Creates retro monitor scanline effect
// Use in GLSL TOP - Pixel Shader

uniform float uIntensity;   // Scanline darkness (0.0 to 1.0)
uniform float uCount;       // Number of scanlines (100 to 1000)
uniform float uSpeed;       // Scroll speed (0 = static)
uniform float uTime;        // Animation time
uniform int uStyle;         // 0 = horizontal, 1 = vertical, 2 = grid, 3 = curved
uniform float uFlicker;     // Brightness flicker amount (0.0 to 0.2)
uniform float uVignette;    // Screen edge darkening (0.0 to 1.0)

out vec4 fragColor;

float random(float x) {
    return fract(sin(x * 12.9898) * 43758.5453);
}

void main()
{
    vec2 uv = vUV.st;

    // Sample original color
    vec4 color = texture(sTD2DInputs[0], uv);

    // Calculate scanline
    float scanline = 1.0;
    float pos;

    if (uStyle == 0)
    {
        // Horizontal scanlines
        pos = uv.y * uCount + uTime * uSpeed;
        scanline = sin(pos * 3.14159) * 0.5 + 0.5;
    }
    else if (uStyle == 1)
    {
        // Vertical scanlines
        pos = uv.x * uCount + uTime * uSpeed;
        scanline = sin(pos * 3.14159) * 0.5 + 0.5;
    }
    else if (uStyle == 2)
    {
        // Grid pattern
        float h = sin(uv.y * uCount * 3.14159) * 0.5 + 0.5;
        float v = sin(uv.x * uCount * 3.14159) * 0.5 + 0.5;
        scanline = h * v;
    }
    else if (uStyle == 3)
    {
        // Curved CRT style (barrel distortion effect on lines)
        vec2 center = uv - 0.5;
        float curve = 1.0 + length(center) * 0.1;
        pos = uv.y * uCount * curve + uTime * uSpeed;
        scanline = sin(pos * 3.14159) * 0.5 + 0.5;
    }

    // Apply scanline intensity
    scanline = 1.0 - (1.0 - scanline) * uIntensity;

    // Apply flicker
    float flicker = 1.0;
    if (uFlicker > 0.0)
    {
        flicker = 1.0 - random(floor(uTime * 30.0)) * uFlicker;
    }

    // Apply vignette (darken edges)
    float vignette = 1.0;
    if (uVignette > 0.0)
    {
        vec2 vignetteUV = uv * (1.0 - uv);
        vignette = pow(vignetteUV.x * vignetteUV.y * 15.0, uVignette * 0.5);
        vignette = clamp(vignette, 0.0, 1.0);
    }

    // Combine effects
    color.rgb *= scanline * flicker * vignette;

    // Slight green tint for CRT look (optional)
    // color.g *= 1.02;

    fragColor = TDOutputSwizzle(color);
}
