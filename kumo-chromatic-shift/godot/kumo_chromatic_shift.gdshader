// Kumo: Chromatic Shift no Godot 4 (porta do node group "KumoChromaticShift").
//
// Os materiais do Kumo no jogo são todos de emissão (base preta + cor na
// emissão), então o shader é unshaded: a cor da emissão vira a cor final.
// Dados por vértice, gravados no Blender (exportar_godot.py):
//   UV2   = (cs_dist, 1 - cs_facet_t)   o glTF inverte o V
//   COLOR = (cs_noise, cs_facet_rand, 0, 1)
// O script kumo_chromatic_shift.gd copia textura e cor de cada material
// importado para cá e anima progress / activation / afterglow.
shader_type spatial;
render_mode unshaded, cull_disabled;

// animação (0..1)
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float activation : hint_range(0.0, 1.0) = 0.0;
uniform float afterglow : hint_range(0.0, 1.0) = 0.0;

// forma da onda (mesmos padrões do Blender)
uniform float wave_width : hint_range(0.01, 1.0) = 0.18;
uniform float facet_mix : hint_range(0.0, 1.0) = 0.9;
uniform float facet_variation : hint_range(0.0, 2.0) = 0.5;
uniform float edge_noise : hint_range(0.0, 0.5) = 0.08;
uniform float energy : hint_range(0.0, 5.0) = 1.0;
uniform float glow_strength : hint_range(0.0, 8.0) = 4.0;
uniform float belly_shift : hint_range(0.0, 1.0) = 0.0; // 0: barriga fica bege
uniform float eye_mode : hint_range(0.0, 1.0) = 0.0;    // 1: laranja do olho também muda
uniform float eye_glow = 0.0;                            // íris: emissão sobe com a ativação

// paleta (cibernético por padrão)
uniform vec3 pal_dark : source_color = vec3(0.0, 0.35, 0.6);
uniform vec3 pal_mid : source_color = vec3(0.0, 0.81, 0.98);
uniform vec3 pal_accent : source_color = vec3(0.63, 0.98, 1.0);
uniform vec3 pal_belly : source_color = vec3(0.9, 0.98, 1.0);
uniform vec3 energy_color : source_color = vec3(0.42, 1.0, 1.0);
uniform vec3 transition_color : source_color = vec3(0.82, 0.58, 1.0);

// material original
uniform sampler2D emission_tex : source_color, hint_default_white, filter_linear_mipmap;
uniform vec3 emission_color : source_color = vec3(1.0);
uniform float emission_energy = 1.0;
uniform sampler2D alpha_tex : hint_default_white, filter_linear_mipmap;
uniform float alpha_scissor = 0.5;

// Map Range do Blender com clamp (aceita de/para invertidos)
float mr(float v, float a, float b) {
	return clamp((v - a) / (b - a), 0.0, 1.0);
}

float mrs(float v, float a, float b) {
	float t = mr(v, a, b);
	return t * t * (3.0 - 2.0 * t);
}

// Separate Color HSV do Blender
vec3 rgb2hsv(vec3 c) {
	vec4 k = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
	vec4 p = mix(vec4(c.bg, k.wz), vec4(c.gb, k.xy), step(c.b, c.g));
	vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
	float d = q.x - min(q.w, q.y);
	float e = 1.0e-10;
	return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

void fragment() {
	vec3 base = texture(emission_tex, UV).rgb * emission_color;
	vec3 hsv = rgb2hsv(base);
	float H = hsv.x;
	float S = hsv.y;
	float V = hsv.z;

	// paleta: remapeia a textura preservando o desenho das manchas
	float belly = mr(S, 0.42, 0.30) * mr(V, 0.55, 0.72);
	float spots = mrs(H, 0.265, 0.215);
	vec3 target = mix(pal_dark, pal_mid, mr(V, 0.30, 0.85));
	target = mix(target, pal_accent, spots);
	target = mix(target, pal_belly, belly);
	float eye = mr(H, 0.0, 0.03) * mr(H, 0.16, 0.12) * mr(S, 0.30, 0.45) * eye_mode;
	target = mix(target, mix(pal_mid, pal_accent, mr(V, 0.5, 1.0) * 0.6), eye);

	// onda
	float dist = UV2.x;
	float facet_t = 1.0 - UV2.y;
	float noise = COLOR.r;
	float rnd = COLOR.g;
	float W = wave_width;
	float front = progress * (W + 1.0);
	float d_f = facet_t + (rnd - 0.5) * facet_variation * W;
	float d_v = dist + (noise - 0.5) * edge_noise;
	float d = d_v * (1.0 - facet_mix) + d_f * facet_mix;
	float local = mrs(front - d, 0.0, W * (1.0 - facet_mix * 0.7));
	float bell = local * (1.0 - local) * 4.0;

	// só a pele muda (verde/amarelo); barriga só se pedir; olho no modo olho
	float skin = mr(H, 0.10, 0.13) * mr(H, 0.58, 0.52);
	skin *= 1.0 - belly;
	skin = max(skin, belly * belly_shift);
	skin = max(skin, eye);
	vec3 color = mix(base, target, clamp(local * skin, 0.0, 1.0));
	color = mix(color, transition_color, clamp(bell * 0.45 * skin, 0.0, 1.0));

	// brilho: faixa na frente da onda, pulso na virada, faíscas
	float started = mr(progress, 0.0, 0.03);
	float x = (front - d_v) / (W * 0.18);
	float band = exp(-x * x) * started * skin;
	vec3 pulse_col = mix(energy_color, target, 0.45);
	vec3 glow = (energy_color * band * 0.8 + pulse_col * bell * 0.9 * skin) * energy;
	float spark = mr(facet_t, 0.12, 0.0) * step(0.72, rnd) * activation;
	glow += energy_color * spark * 0.9;
	glow += pal_accent * step(0.93, rnd) * local * afterglow;

	ALBEDO = color * (emission_energy + activation * eye_glow) + glow * glow_strength;
	ALPHA = texture(alpha_tex, UV).a;
	ALPHA_SCISSOR_THRESHOLD = alpha_scissor;
}
