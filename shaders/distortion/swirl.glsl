// Swirl/Twist Distortion Shader
// Creates a spiral twist effect around a center point
// Use in GLSL TOP - Pixel Shader

uniform float uAngle;       // Maximum rotation angle in radians (-6.28 to 6.28)
uniform float uRadius;      // Affected radius (0.0 to 1.0)
uniform vec2 uCenter;       // Center of swirl
uniform float uTime;        // For animation (optional)
uniform float uAnimSpeed;   // Animation speed (0 = static)

out vec4 fragColor;

void main()
{
    vec2 uv = vUV.st;
    vec2 center = uCenter;

    // Offset from center
    vec2 delta = uv - center;
    float dist = length(delta);
    float radius = uRadius;

    // Calculate angle with optional animation
    float angle = uAngle + uTime * uAnimSpeed;

    if (dist < radius && radius > 0.0)
    {
        // Calculate rotation amount based on distance
        float percent = (radius - dist) / radius;

        // Smooth falloff using sine
        percent = sin(percent * 1.5707963);  // PI/2

        // Apply twist
        float theta = percent * percent * angle;

        // Rotate the offset
        float s = sin(theta);
        float c = cos(theta);

        delta = vec2(
            delta.x * c - delta.y * s,
            delta.x * s + delta.y * c
        );
    }

    vec2 newUV = center + delta;

    // Clamp to valid range
    newUV = clamp(newUV, 0.0, 1.0);

    vec4 color = texture(sTD2DInputs[0], newUV);

    fragColor = TDOutputSwizzle(color);
}
