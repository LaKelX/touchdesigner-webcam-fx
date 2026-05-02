// Pinch/Bulge Distortion Shader
// Creates a warping effect that pulls or pushes pixels toward/away from center
// Use in GLSL TOP - Pixel Shader

uniform float uAmount;      // -1.0 to 1.0 (negative = bulge, positive = pinch)
uniform float uRadius;      // 0.0 to 1.0 (affected area size)
uniform vec2 uCenter;       // Center point (0.5, 0.5 = center)

out vec4 fragColor;

void main()
{
    vec2 uv = vUV.st;
    vec2 center = uCenter;

    // Calculate distance from center
    vec2 delta = uv - center;
    float dist = length(delta);
    float radius = uRadius;

    // Apply pinch/bulge within radius
    if (dist < radius && radius > 0.0)
    {
        float percent = dist / radius;
        float amount = uAmount;

        if (amount > 0.0)
        {
            // Pinch - pull toward center
            float pinch = pow(percent, 1.0 + amount * 2.0);
            delta *= pinch;
        }
        else
        {
            // Bulge - push away from center
            float bulge = pow(percent, 1.0 / (1.0 - amount * 2.0));
            delta *= bulge;
        }
    }

    vec2 newUV = center + delta;

    // Clamp to valid UV range
    newUV = clamp(newUV, 0.0, 1.0);

    // Sample the texture
    vec4 color = texture(sTD2DInputs[0], newUV);

    fragColor = TDOutputSwizzle(color);
}
