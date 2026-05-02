// Edge Detection Shader (Sobel Operator)
// Detects edges for artistic outline effect
// Use in GLSL TOP - Pixel Shader

uniform float uThreshold;       // Edge threshold (0.0 to 1.0)
uniform float uThickness;       // Line thickness (1.0 to 5.0)
uniform int uMode;              // 0 = white on black, 1 = black on white, 2 = colored edges, 3 = overlay
uniform vec3 uEdgeColor;        // Edge color for mode 2
uniform float uMix;             // Blend with original (0.0 to 1.0)

out vec4 fragColor;

vec3 rgb2gray(vec3 c) {
    return vec3(dot(c, vec3(0.299, 0.587, 0.114)));
}

void main()
{
    vec2 uv = vUV.st;
    vec2 texelSize = 1.0 / uTD2DInfos[0].res.zw;

    float thickness = uThickness;

    // Sample 3x3 neighborhood
    vec3 samples[9];

    samples[0] = texture(sTD2DInputs[0], uv + vec2(-texelSize.x, -texelSize.y) * thickness).rgb;
    samples[1] = texture(sTD2DInputs[0], uv + vec2(0.0, -texelSize.y) * thickness).rgb;
    samples[2] = texture(sTD2DInputs[0], uv + vec2(texelSize.x, -texelSize.y) * thickness).rgb;
    samples[3] = texture(sTD2DInputs[0], uv + vec2(-texelSize.x, 0.0) * thickness).rgb;
    samples[4] = texture(sTD2DInputs[0], uv).rgb;
    samples[5] = texture(sTD2DInputs[0], uv + vec2(texelSize.x, 0.0) * thickness).rgb;
    samples[6] = texture(sTD2DInputs[0], uv + vec2(-texelSize.x, texelSize.y) * thickness).rgb;
    samples[7] = texture(sTD2DInputs[0], uv + vec2(0.0, texelSize.y) * thickness).rgb;
    samples[8] = texture(sTD2DInputs[0], uv + vec2(texelSize.x, texelSize.y) * thickness).rgb;

    // Convert to grayscale for edge detection
    float gray[9];
    for (int i = 0; i < 9; i++) {
        gray[i] = rgb2gray(samples[i]).r;
    }

    // Sobel kernels
    // Gx = [-1 0 1]    Gy = [-1 -2 -1]
    //      [-2 0 2]         [ 0  0  0]
    //      [-1 0 1]         [ 1  2  1]

    float gx = gray[0] * -1.0 + gray[2] * 1.0 +
               gray[3] * -2.0 + gray[5] * 2.0 +
               gray[6] * -1.0 + gray[8] * 1.0;

    float gy = gray[0] * -1.0 + gray[1] * -2.0 + gray[2] * -1.0 +
               gray[6] *  1.0 + gray[7] *  2.0 + gray[8] *  1.0;

    // Calculate edge magnitude
    float edge = sqrt(gx * gx + gy * gy);

    // Apply threshold
    edge = smoothstep(uThreshold * 0.5, uThreshold, edge);

    // Output based on mode
    vec4 color;
    vec4 original = texture(sTD2DInputs[0], uv);

    if (uMode == 0)
    {
        // White edges on black
        color = vec4(vec3(edge), 1.0);
    }
    else if (uMode == 1)
    {
        // Black edges on white
        color = vec4(vec3(1.0 - edge), 1.0);
    }
    else if (uMode == 2)
    {
        // Colored edges on black
        color = vec4(uEdgeColor * edge, 1.0);
    }
    else if (uMode == 3)
    {
        // Overlay edges on original
        color = original;
        color.rgb = mix(color.rgb, vec3(1.0), edge * 0.8);
    }

    // Mix with original
    color = mix(color, original, uMix);

    fragColor = TDOutputSwizzle(color);
}
