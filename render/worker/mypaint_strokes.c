/* image.mypaint's painter: libmypaint (ISC) replays strokes on a fixed tiled surface and writes straight RGBA.
 *
 * The CPU image compiles this file against the distribution's libmypaint-dev (render_cpu.sh). It reads commands on
 * stdin, one a line, from mypaint_paint.py:
 *   size W H                  the surface, transparent, once and first
 *   brush PATH|default        load a .myb brush (JSON) or the library's defaults
 *   set CNAME VALUE           one base value by the setting's cname (color_h, radius_logarithmic, opaque, ...)
 *   stroke X Y                start a stroke at X Y without painting
 *   p X Y PRESSURE DTIME      paint to X Y
 * and writes W*H*4 bytes of 8-bit straight RGBA to OUT, then one line of JSON on stdout. libmypaint's random numbers
 * are seeded when the brush is made, so the same commands paint the same pixels.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <mypaint-brush.h>
#include <mypaint-fixed-tiled-surface.h>

static char *slurp(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    rewind(f);
    char *text = malloc((size_t)n + 1);
    if (!text || fread(text, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(text); return NULL; }
    text[n] = 0;
    fclose(f);
    return text;
}

static int bad(const char *what, const char *line) {
    fprintf(stderr, "mypaint-strokes: %s: %s", what, line);
    return 3;
}

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: mypaint-strokes OUT.rgba < commands\n"); return 2; }
    int w = 0, h = 0;
    long strokes = 0, points = 0;
    char line[8192], cmd[32];
    MyPaintFixedTiledSurface *fixed = NULL;
    MyPaintSurface *surface = NULL;
    MyPaintBrush *brush = mypaint_brush_new();
    mypaint_brush_from_defaults(brush);
    while (fgets(line, sizeof line, stdin)) {
        if (sscanf(line, "%31s", cmd) != 1) continue;
        if (!strcmp(cmd, "size")) {
            if (surface || sscanf(line, "%*s %d %d", &w, &h) != 2 || w < 1 || h < 1 || w > 8192 || h > 8192)
                return bad("size is given once, 1 to 8192 a side", line);
            fixed = mypaint_fixed_tiled_surface_new(w, h);
            surface = mypaint_fixed_tiled_surface_interface(fixed);
            mypaint_surface_begin_atomic(surface);
        } else if (!surface) {
            return bad("size comes first", line);
        } else if (!strcmp(cmd, "brush")) {
            char path[4096];
            if (sscanf(line, "%*s %4095[^\n]", path) != 1) return bad("brush needs a path", line);
            mypaint_brush_from_defaults(brush);
            if (strcmp(path, "default")) {
                char *text = slurp(path);
                if (!text || !mypaint_brush_from_string(brush, text)) { free(text); return bad("cannot load the brush", line); }
                free(text);
            }
        } else if (!strcmp(cmd, "set")) {
            char name[128];
            float value;
            if (sscanf(line, "%*s %127s %f", name, &value) != 2) return bad("set needs a cname and a value", line);
            MyPaintBrushSetting id = mypaint_brush_setting_from_cname(name);
            if ((int)id < 0) return bad("no such brush setting", line);
            mypaint_brush_set_base_value(brush, id, value);
        } else if (!strcmp(cmd, "stroke")) {
            float x, y;
            if (sscanf(line, "%*s %f %f", &x, &y) != 2) return bad("stroke needs x and y", line);
            mypaint_brush_reset(brush);
            mypaint_brush_new_stroke(brush);
            mypaint_brush_stroke_to(brush, surface, x, y, 0.0f, 0.0f, 0.0f, 10.0);
            strokes++;
        } else if (!strcmp(cmd, "p")) {
            float x, y, pressure;
            double dtime;
            if (sscanf(line, "%*s %f %f %f %lf", &x, &y, &pressure, &dtime) != 4) return bad("p needs x y pressure dtime", line);
            mypaint_brush_stroke_to(brush, surface, x, y, pressure, 0.0f, 0.0f, dtime);
            points++;
        } else {
            return bad("unknown command", line);
        }
    }
    if (!surface) { fprintf(stderr, "mypaint-strokes: no size was given\n"); return 3; }
    MyPaintRectangle roi;
    mypaint_surface_end_atomic(surface, &roi);
    uint8_t *rgba = calloc((size_t)w * h, 4);
    MyPaintTiledSurface *tiled = (MyPaintTiledSurface *)fixed;
    const int T = MYPAINT_TILE_SIZE;
    long inked = 0;
    for (int ty = 0; ty * T < h; ty++) {
        for (int tx = 0; tx * T < w; tx++) {
            MyPaintTileRequest request;
            mypaint_tile_request_init(&request, 0, tx, ty, TRUE);
            mypaint_tiled_surface_tile_request_start(tiled, &request);
            const uint16_t *buffer = request.buffer;
            for (int yy = 0; yy < T && ty * T + yy < h; yy++) {
                for (int xx = 0; xx < T && tx * T + xx < w; xx++) {
                    const uint16_t *px = buffer + (yy * T + xx) * 4;
                    uint8_t *out = rgba + ((size_t)(ty * T + yy) * w + (tx * T + xx)) * 4;
                    uint32_t a = px[3];
                    if (!a) continue;
                    inked++;
                    for (int c = 0; c < 3; c++) {   /* premultiplied 1.15 fixed point to straight 8 bits */
                        uint32_t v = ((uint32_t)px[c] * 255u + a / 2) / a;
                        out[c] = (uint8_t)(v > 255 ? 255 : v);
                    }
                    out[3] = (uint8_t)((a * 255u + (1u << 14)) >> 15);
                }
            }
            mypaint_tiled_surface_tile_request_end(tiled, &request);
        }
    }
    FILE *f = fopen(argv[1], "wb");
    if (!f || fwrite(rgba, 4, (size_t)w * h, f) != (size_t)w * h) { fprintf(stderr, "mypaint-strokes: cannot write %s\n", argv[1]); return 4; }
    fclose(f);
    printf("{\"width\": %d, \"height\": %d, \"strokes\": %ld, \"points\": %ld, \"inked_pixels\": %ld}\n", w, h, strokes, points, inked);
    free(rgba);
    mypaint_brush_unref(brush);
    mypaint_surface_unref(surface);
    return 0;
}
