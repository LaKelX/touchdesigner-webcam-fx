// Wave/Ripple Distortion Shader
// Creates animated wave distortions across the image
// Use in GLSL TOP - Pixel Shader

uniform float uTime;        // Animated time value (use absTime.seconds)
uniform float uAmplitude;   // Wave height (0.0 to 0.1)
uniform float uFrequency;   // Number of waves (1.0 to 20.0)
uniform float uSpeed;       // Animation speed (0.5 to 5.0)
uniform int uWaveType;      // 0 = horizontal, 1 = vertical, 2 = radial, 3 = diagonal

out vec4 fragColor;

void main()
{
    vec2 uv = vUV.st;
    vec2 distortedUV = uv;

    float time = uTime * uSpeed;
    float amp = uAmplitude;
    float freq = uFrequency;

    if (uWaveType == 0)
    {
        // Horizontal waves
        distortedUV.x += sin(uv.y * freq * 6.28318 + time) * amp;
    }
    else if (uWaveType == 1)
    {
        // Vertical waves
        distortedUV.y += sin(uv.x * freq * 6.28318 + time) * amp;
    }
    else if (uWaveType == 2)
    {
        // Radial ripples from center
        vec2 center = vec2(0.5, 0.5);
        float dist = length(uv - center);
        float wave = sin(dist * freq * 12.56637 - time) * amp;
        vec2 dir = normalize(uv - center + 0.0001);
        distortedUV += dir * wave;
    }
    else if (uWaveType == 3)
    {
        // Diagonal waves
        float diag = (uv.x + uv.y) * 0.5;
        float wave = sin(diag * freq * 6.28318 + time) * amp;
        distortedUV += vec2(wave, wave);
    }

    // Clamp UV
    distortedUV = clamp(distortedUV, 0.0, 1.0);

    vec4 color = texture(sTD2DInputs[0], distortedUV);

    fragColor = TDOutputSwizzle(color);
}
