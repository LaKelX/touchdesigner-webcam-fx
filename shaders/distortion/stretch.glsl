// Stretch Distortion Shader
// Creates directional stretching and squishing effects
// Use in GLSL TOP - Pixel Shader

uniform float uStretchX;    // Horizontal stretch (-1.0 to 1.0)
uniform float uStretchY;    // Vertical stretch (-1.0 to 1.0)
uniform vec2 uCenter;       // Stretch origin point
uniform float uFalloff;     // How quickly stretch fades (0.1 to 2.0)
uniform int uMode;          // 0 = linear, 1 = exponential, 2 = sinusoidal

out vec4 fragColor;

void main()
{
    vec2 uv = vUV.st;
    vec2 center = uCenter;

    // Calculate offset from center
    vec2 offset = uv - center;

    // Apply stretch based on mode
    vec2 stretch = vec2(uStretchX, uStretchY);

    if (uMode == 0)
    {
        // Linear stretch
        float distX = abs(offset.x);
        float distY = abs(offset.y);
        offset.x *= 1.0 + stretch.x * (1.0 - distX * uFalloff);
        offset.y *= 1.0 + stretch.y * (1.0 - distY * uFalloff);
    }
    else if (uMode == 1)
    {
        // Exponential stretch (more dramatic at center)
        float dist = length(offset);
        float factor = exp(-dist * uFalloff * 3.0);
        offset.x *= 1.0 + stretch.x * factor;
        offset.y *= 1.0 + stretch.y * factor;
    }
    else if (uMode == 2)
    {
        // Sinusoidal stretch (smooth wave-like)
        float dist = length(offset);
        float factor = cos(dist * uFalloff * 3.14159) * 0.5 + 0.5;
        offset.x *= 1.0 + stretch.x * factor;
        offset.y *= 1.0 + stretch.y * factor;
    }

    vec2 newUV = center + offset;

    // Handle out of bounds with mirror or clamp
    newUV = clamp(newUV, 0.0, 1.0);

    vec4 color = texture(sTD2DInputs[0], newUV);

    fragColor = TDOutputSwizzle(color);
}
