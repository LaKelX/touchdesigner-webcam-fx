// Touch Reactive Effect Shader
// Creates visual effects at fingertip touch points
// Use in GLSL TOP - Pixel Shader

// Touch point uniforms (set from hand tracking script)
uniform vec2 uTouchPoint1;      // First touch location (normalized 0-1)
uniform vec2 uTouchPoint2;      // Second touch location (can be same as 1)
uniform float uTouchActive;     // 1.0 when touch detected, 0.0 otherwise
uniform float uTouchIntensity;  // Effect intensity (0.0 to 1.0)
uniform float uTime;            // Animation time

// Effect type selection
uniform int uEffectType;        // 0=ripple, 1=glow, 2=distort, 3=color_burst, 4=energy_beam

// Effect parameters
uniform float uRadius;          // Effect radius (0.05 to 0.5)
uniform float uSpeed;           // Animation speed
uniform vec3 uColor1;           // Primary effect color
uniform vec3 uColor2;           // Secondary effect color

out vec4 fragColor;

// Constants
#define PI 3.14159265359

// Utility functions
float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453);
}

float noise(vec2 st) {
    vec2 i = floor(st);
    vec2 f = fract(st);
    float a = random(i);
    float b = random(i + vec2(1.0, 0.0));
    float c = random(i + vec2(0.0, 1.0));
    float d = random(i + vec2(1.0, 1.0));
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(a, b, u.x) + (c - a) * u.y * (1.0 - u.x) + (d - b) * u.x * u.y;
}

// Ripple effect at touch point
vec4 rippleEffect(vec2 uv, vec2 touchPoint, float intensity) {
    vec2 delta = uv - touchPoint;
    float dist = length(delta);

    // Create expanding ripples
    float ripple = sin((dist - uTime * uSpeed * 0.5) * 30.0 / uRadius);
    ripple *= exp(-dist * 5.0 / uRadius);  // Fade with distance
    ripple *= intensity;

    // Sample with distortion
    vec2 distortedUV = uv + normalize(delta + 0.001) * ripple * 0.02 * intensity;
    distortedUV = clamp(distortedUV, 0.0, 1.0);

    vec4 color = texture(sTD2DInputs[0], distortedUV);

    // Add color tint to ripple
    float rippleHighlight = max(0.0, ripple);
    color.rgb += uColor1 * rippleHighlight * 0.5;

    return color;
}

// Glow effect at touch point
vec4 glowEffect(vec2 uv, vec2 touchPoint, float intensity) {
    vec4 color = texture(sTD2DInputs[0], uv);

    float dist = length(uv - touchPoint);

    // Soft glow falloff
    float glow = exp(-dist * 8.0 / uRadius);
    glow *= intensity;

    // Pulsing animation
    glow *= 0.7 + 0.3 * sin(uTime * uSpeed * 3.0);

    // Add glow color
    vec3 glowColor = mix(uColor1, uColor2, sin(uTime * uSpeed) * 0.5 + 0.5);
    color.rgb += glowColor * glow;

    // Slight bloom
    color.rgb = mix(color.rgb, vec3(1.0), glow * 0.2);

    return color;
}

// Distortion vortex at touch point
vec4 distortEffect(vec2 uv, vec2 touchPoint, float intensity) {
    vec2 delta = uv - touchPoint;
    float dist = length(delta);

    // Swirl distortion
    float angle = atan(delta.y, delta.x);
    float swirl = (uRadius - dist) / uRadius;
    swirl = max(0.0, swirl);
    swirl = pow(swirl, 2.0);

    angle += swirl * intensity * 3.0 * sin(uTime * uSpeed);

    // Apply rotation
    vec2 rotated = vec2(cos(angle), sin(angle)) * dist;
    vec2 newUV = touchPoint + rotated;

    // Add some pull toward center
    newUV = mix(newUV, touchPoint, swirl * 0.3 * intensity);

    newUV = clamp(newUV, 0.0, 1.0);

    return texture(sTD2DInputs[0], newUV);
}

// Color burst explosion effect
vec4 colorBurstEffect(vec2 uv, vec2 touchPoint, float intensity) {
    vec4 color = texture(sTD2DInputs[0], uv);

    vec2 delta = uv - touchPoint;
    float dist = length(delta);
    float angle = atan(delta.y, delta.x);

    // Radial color burst
    float burst = exp(-dist * 6.0 / uRadius);
    burst *= intensity;

    // Angular variation
    float rays = sin(angle * 8.0 + uTime * uSpeed * 2.0) * 0.5 + 0.5;
    burst *= 0.5 + rays * 0.5;

    // Animate outward
    float wave = sin((dist * 20.0 / uRadius) - uTime * uSpeed * 5.0);
    wave = max(0.0, wave) * burst;

    // Rainbow color based on angle
    vec3 burstColor;
    burstColor.r = sin(angle * 2.0) * 0.5 + 0.5;
    burstColor.g = sin(angle * 2.0 + 2.094) * 0.5 + 0.5;
    burstColor.b = sin(angle * 2.0 + 4.188) * 0.5 + 0.5;

    // Mix with configured colors
    burstColor = mix(uColor1, uColor2, burstColor.r);

    color.rgb += burstColor * wave;

    return color;
}

// Energy beam between two touch points
vec4 energyBeamEffect(vec2 uv, vec2 point1, vec2 point2, float intensity) {
    vec4 color = texture(sTD2DInputs[0], uv);

    // Calculate distance to line segment
    vec2 line = point2 - point1;
    float lineLen = length(line);

    if (lineLen < 0.001) {
        // Points are same, just do glow
        return glowEffect(uv, point1, intensity);
    }

    vec2 lineDir = line / lineLen;
    vec2 toPoint = uv - point1;

    float projection = dot(toPoint, lineDir);
    projection = clamp(projection, 0.0, lineLen);

    vec2 closestPoint = point1 + lineDir * projection;
    float distToLine = length(uv - closestPoint);

    // Beam effect
    float beam = exp(-distToLine * 30.0 / uRadius);
    beam *= intensity;

    // Electrical animation
    float electrical = noise(vec2(projection * 50.0, uTime * uSpeed * 10.0));
    electrical = pow(electrical, 3.0);
    beam *= 0.5 + electrical * 0.5;

    // Core and glow
    float core = exp(-distToLine * 80.0 / uRadius);
    vec3 beamColor = mix(uColor1, uColor2, electrical);
    beamColor = mix(beamColor, vec3(1.0), core * 0.8);

    color.rgb += beamColor * beam;

    // Add glow at endpoints
    float glow1 = exp(-length(uv - point1) * 15.0 / uRadius);
    float glow2 = exp(-length(uv - point2) * 15.0 / uRadius);
    color.rgb += uColor1 * glow1 * intensity * 0.5;
    color.rgb += uColor2 * glow2 * intensity * 0.5;

    return color;
}

void main()
{
    vec2 uv = vUV.st;

    // If no touch active, pass through
    if (uTouchActive < 0.5) {
        fragColor = TDOutputSwizzle(texture(sTD2DInputs[0], uv));
        return;
    }

    vec4 color;

    // Apply selected effect
    if (uEffectType == 0) {
        color = rippleEffect(uv, uTouchPoint1, uTouchIntensity);
    }
    else if (uEffectType == 1) {
        color = glowEffect(uv, uTouchPoint1, uTouchIntensity);
    }
    else if (uEffectType == 2) {
        color = distortEffect(uv, uTouchPoint1, uTouchIntensity);
    }
    else if (uEffectType == 3) {
        color = colorBurstEffect(uv, uTouchPoint1, uTouchIntensity);
    }
    else if (uEffectType == 4) {
        color = energyBeamEffect(uv, uTouchPoint1, uTouchPoint2, uTouchIntensity);
    }
    else {
        color = texture(sTD2DInputs[0], uv);
    }

    fragColor = TDOutputSwizzle(color);
}
