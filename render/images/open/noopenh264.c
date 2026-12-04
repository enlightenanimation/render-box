/* noopenh264.c: the image's libopenh264.so.8, a stub with no codec in it.
 *
 * Debian 13's chromium-headless-shell links libopenh264.so.8 as a shared library and imports exactly two symbols
 * from it, WelsCreateSVCEncoder and WelsDestroySVCEncoder. Debian's own
 * libopenh264 is a source build that Cisco's licence does not cover, so it is never copied into the image. This stub
 * takes its place: creating an encoder always fails, so H.264 encoding inside a page (WebRTC, MediaRecorder) reports
 * an error and nothing else changes. H.264 decoding is FFmpeg's, inside Chrome, and does not use this library.
 *
 * Fedora's noopenh264 package does the same thing.
 *
 * Built in the chromium stage of images/Dockerfile (images/open/chromium.sh):
 *   gcc -shared -fPIC -O2 -Wall -Werror -Wl,-soname,libopenh264.so.8 -o libopenh264.so.8 noopenh264.c
 */

/* OpenH264's ISVCEncoder is a pointer to a table of functions; the stub never makes one. */
typedef struct ISVCEncoderVtbl *ISVCEncoder;

/* codec_api.h: int WelsCreateSVCEncoder(ISVCEncoder** ppEncoder), 0 on success. */
int WelsCreateSVCEncoder(ISVCEncoder **ppEncoder) {
  if (ppEncoder) *ppEncoder = 0;
  return 1;
}

/* codec_api.h: void WelsDestroySVCEncoder(ISVCEncoder* pEncoder). Nothing was made, so nothing is freed. */
void WelsDestroySVCEncoder(ISVCEncoder *pEncoder) {
  (void)pEncoder;
}
