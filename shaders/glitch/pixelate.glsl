// Pixelation Shader
// Reduces resolution for retro/mosaic effect
// Use in GLSL TOP - Pixel Shader

uniform float uPixelSize;   // Size of pixels (1.0 to 100.0)
uniform vec2 uResolution;   // Input resolution
uniform int uShape;         // 0 = square, 1 = diamond, 2 = hexagonal
uniform float uSmooth;      // Edge smoothing (0.0 to 1.0)

out vec4 fragColor;

void main()
{
    vec2 uv = vUV.st;
    vec2 res = uResolution;
    float pixelSize = uPixelSize;

    vec2 pixelUV;

    if (uShape == 0)
    {
        // Square pixels
        vec2 gridSize = res / pixelSize;
        pixelUV = floor(uv * gridSize) / gridSize;
        pixelUV += 0.5 / gridSize;  // Center of pixel
    }
    else if (uShape == 1)
    {
        // Diamond pixels
        vec2 gridSize = res / pixelSize;
        vec2 cell = floor(uv * gridSize);

        // Offset every other row
        if (mod(cell.y, 2.0) > 0.5)
        {
            cell.x += 0.5;
        }

        pixelUV = floor(cell) / gridSize;
        pixelUV += 0.5 / gridSize;
    }
    else if (uShape == 2)
    {
        // Hexagonal pixels (approximation)
        vec2 gridSize = res / pixelSize;
        vec2 scaledUV = uv * gridSize;

        float rowOffset = mod(floor(scaledUV.y), 2.0) * 0.5;
        vec2 cell = vec2(floor(scaledUV.x + rowOffset), floor(scaledUV.y));

        pixelUV = cell / gridSize;
        pixelUV.x -= rowOffset / gridSize.x;
        pixelUV += 0.5 / gridSize;
    }

    // Sample color
    vec4 pixelColor = texture(sTD2DInputs[0], pixelUV);

    // Optional smoothing (blend with original)
    if (uSmooth > 0.0)
    {
        vec4 originalColor = texture(sTD2DInputs[0], uv);
        pixelColor = mix(pixelColor, originalColor, uSmooth);
    }

    fragColor = TDOutputSwizzle(pixelColor);
}
