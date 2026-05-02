// RGB Split / Chromatic Aberration Shader
// Separates color channels with offset for glitch effect
// Use in GLSL TOP - Pixel Shader

uniform float uAmount;      // Split amount (0.0 to 0.05)
uniform float uAngle;       // Direction angle in radians
uniform int uMode;          // 0 = directional, 1 = radial, 2 = random
uniform float uTime;        // For animated/random mode

out vec4 fragColor;

// Pseudo-random function
float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

void main()
{
    vec2 uv = vUV.st;

    vec2 redOffset;
    vec2 greenOffset;
    vec2 blueOffset;

    float amount = uAmount;

    if (uMode == 0)
    {
        // Directional split
        vec2 dir = vec2(cos(uAngle), sin(uAngle));
        redOffset = dir * amount;
        greenOffset = vec2(0.0);
        blueOffset = -dir * amount;
    }
    else if (uMode == 1)
    {
        // Radial split (from center)
        vec2 center = vec2(0.5, 0.5);
        vec2 dir = normalize(uv - center);
        float dist = length(uv - center);
        redOffset = dir * amount * dist * 2.0;
        greenOffset = vec2(0.0);
        blueOffset = -dir * amount * dist * 2.0;
    }
    else if (uMode == 2)
    {
        // Random/glitchy split
        float r1 = random(vec2(floor(uTime * 10.0), 0.0));
        float r2 = random(vec2(floor(uTime * 10.0), 1.0));
        float r3 = random(vec2(floor(uTime * 10.0), 2.0));

        redOffset = vec2(r1 - 0.5, r2 - 0.5) * amount * 2.0;
        greenOffset = vec2(0.0);
        blueOffset = vec2(r3 - 0.5, r1 - 0.5) * amount * 2.0;
    }

    // Sample each channel separately
    float r = texture(sTD2DInputs[0], uv + redOffset).r;
    float g = texture(sTD2DInputs[0], uv + greenOffset).g;
    float b = texture(sTD2DInputs[0], uv + blueOffset).b;
    float a = texture(sTD2DInputs[0], uv).a;

    vec4 color = vec4(r, g, b, a);

    fragColor = TDOutputSwizzle(color);
}
