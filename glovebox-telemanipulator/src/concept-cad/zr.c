// Minimal z-buffer triangle rasterizer. Input (stdin, little-endian float32):
// header: W H ss  eye[3] target[3] fov_deg  ntri
// then per tri: v0[3] v1[3] v2[3] rgb[3]
// Output: binary PPM (W x H) to stdout, supersampled ss x ss.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <float.h>
typedef struct { float x, y, z; } v3;
static v3 sub(v3 a, v3 b) { return (v3){a.x-b.x, a.y-b.y, a.z-b.z}; }
static v3 crs(v3 a, v3 b) { return (v3){a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }
static float dot(v3 a, v3 b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static v3 nrm(v3 a) { float l = sqrtf(dot(a,a)); if (l == 0) l = 1; return (v3){a.x/l, a.y/l, a.z/l}; }
int main(void) {
    float h[12];
    if (fread(h, 4, 12, stdin) != 12) return 1;
    int W = (int)h[0], H = (int)h[1], ss = (int)h[2];
    v3 eye = {h[3], h[4], h[5]}, tgt = {h[6], h[7], h[8]};
    float fov = h[9]; int n = (int)h[10];
    int w = W * ss, hh = H * ss;
    v3 f = nrm(sub(tgt, eye)), up = {0, 0, 1};
    v3 r = nrm(crs(f, up)), u = crs(r, f);
    float foc = (hh / 2.0f) / tanf(fov * 0.5f * 3.14159265f / 180.0f);
    float *zb = malloc(sizeof(float) * w * hh);
    float *cb = malloc(sizeof(float) * 3 * w * hh);
    for (int i = 0; i < w * hh; i++) { zb[i] = FLT_MAX; cb[3*i] = 1; cb[3*i+1] = 1; cb[3*i+2] = 1; }
    v3 L1 = nrm((v3){0.35f, -0.55f, 0.75f}), L2 = nrm((v3){-0.6f, 0.3f, 0.3f});
    float t[12];
    for (int k = 0; k < n; k++) {
        if (fread(t, 4, 12, stdin) != 12) break;
        v3 P[3] = {{t[0],t[1],t[2]}, {t[3],t[4],t[5]}, {t[6],t[7],t[8]}};
        v3 N = nrm(crs(sub(P[1], P[0]), sub(P[2], P[0])));
        if (dot(N, sub(eye, P[0])) < 0) N = (v3){-N.x, -N.y, -N.z};
        float sh = 0.32f + 0.55f * fmaxf(0, dot(N, L1)) + 0.18f * fmaxf(0, dot(N, L2));
        float sx[3], sy[3], sz[3]; int ok = 1;
        for (int j = 0; j < 3; j++) {
            v3 d = sub(P[j], eye);
            float zc = dot(d, f); if (zc < 1) { ok = 0; break; }
            sx[j] = w / 2.0f + foc * dot(d, r) / zc;
            sy[j] = hh / 2.0f - foc * dot(d, u) / zc;
            sz[j] = 1.0f / zc;
        }
        if (!ok) continue;
        int x0 = (int)fmaxf(0, floorf(fminf(sx[0], fminf(sx[1], sx[2]))));
        int x1 = (int)fminf(w - 1, ceilf(fmaxf(sx[0], fmaxf(sx[1], sx[2]))));
        int y0 = (int)fmaxf(0, floorf(fminf(sy[0], fminf(sy[1], sy[2]))));
        int y1 = (int)fminf(hh - 1, ceilf(fmaxf(sy[0], fmaxf(sy[1], sy[2]))));
        float area = (sx[1]-sx[0])*(sy[2]-sy[0]) - (sx[2]-sx[0])*(sy[1]-sy[0]);
        if (fabsf(area) < 1e-8f) continue;
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f, py = y + 0.5f;
            float w0 = ((sx[1]-px)*(sy[2]-py) - (sx[2]-px)*(sy[1]-py)) / area;
            float w1 = ((sx[2]-px)*(sy[0]-py) - (sx[0]-px)*(sy[2]-py)) / area;
            float w2 = 1 - w0 - w1;
            if (w0 < 0 || w1 < 0 || w2 < 0) continue;
            float iz = w0*sz[0] + w1*sz[1] + w2*sz[2];
            float z = 1.0f / iz;
            int id = y * w + x;
            if (z < zb[id]) {
                zb[id] = z;
                cb[3*id] = fminf(1, t[9]*sh); cb[3*id+1] = fminf(1, t[10]*sh); cb[3*id+2] = fminf(1, t[11]*sh);
            }
        }
    }
    printf("P6\n%d %d\n255\n", W, H);
    unsigned char *o = malloc(3 * W * H);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (int c = 0; c < 3; c++) {
        float s = 0;
        for (int j = 0; j < ss; j++) for (int i = 0; i < ss; i++) s += cb[3*((y*ss+j)*w + x*ss+i) + c];
        o[3*(y*W+x)+c] = (unsigned char)(255 * s / (ss*ss));
    }
    fwrite(o, 1, 3 * W * H, stdout);
    return 0;
}
