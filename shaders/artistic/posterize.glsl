// Posterization Shader
// Reduces color palette for pop art / retro effect
// Use in GLSL TOP - Pixel Shader

uniform float uLevels;          // Number of color levels (2 to 32)
uniform int uMode;              // 0 = RGB, 1 = HSV, 2 = luminance-based
uniform float uContrast;        // Pre-posterize contrast boost (0.5 to 2.0)
uniform float uSaturation;      // Post-posterize saturation (0.0 to 2.0)
uniform vec3 uTint;             // Color tint (1,1,1 = neutral)

out vec4 fragColor;

// Color space conversions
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

float posterize(float value, float levels) {
    return floor(value * levels) / (levels - 1.0);
}

void main()
{
    vec2 uv = vUV.st;
    vec4 color = texture(sTD2DInputs[0], uv);

    float levels = max(2.0, uLevels);

    // Apply contrast before posterizing
    color.rgb = (color.rgb - 0.5) * uContrast + 0.5;
    color.rgb = clamp(color.rgb, 0.0, 1.0);

    vec3 result;

    if (uMode == 0)
    {
        // RGB posterization
        result.r = posterize(color.r, levels);
        result.g = posterize(color.g, levels);
        result.b = posterize(color.b, levels);
    }
    else if (uMode == 1)
    {
        // HSV posterization (keeps colors more coherent)
        vec3 hsv = rgb2hsv(color.rgb);

        // Posterize hue with more levels to prevent color jumping
        hsv.x = posterize(hsv.x, levels * 2.0);
        // Posterize saturation
        hsv.y = posterize(hsv.y, max(2.0, levels / 2.0));
        // Posterize value
        hsv.z = posterize(hsv.z, levels);

        result = hsv2rgb(hsv);
    }
    else if (uMode == 2)
    {
        // Luminance-based (grayscale posterize, then colorize)
        float lum = dot(color.rgb, vec3(0.299, 0.587, 0.114));
        float posterLum = posterize(lum, levels);

        // Maintain relative color
        vec3 normalized = color.rgb / (lum + 0.001);
        result = normalized * posterLum;
        result = clamp(result, 0.0, 1.0);
    }

    // Apply saturation adjustment
    float gray = dot(result, vec3(0.299, 0.587, 0.114));
    result = mix(vec3(gray), result, uSaturation);

    // Apply tint
    result *= uTint;

    // Clamp final result
    result = clamp(result, 0.0, 1.0);

    fragColor = TDOutputSwizzle(vec4(result, color.a));
}
