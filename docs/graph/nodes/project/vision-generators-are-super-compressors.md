# Vision Generators Are Super Compressors (blog)

Project · `project:vision-generators-are-super-compressors`

Blog by Wenhao Chai: an unmodified open video model plus Turbo-DDCM acts as a decoder; a clip is stored as per-step noise-codebook indices plus its caption, about 5 KB for a 4.8 MB clip.

- Source: https://wenhaochai.com/blogs/ddcm-video.html
- Also called: ddcm video, generative compression, video model codec

## Links

- implements [Store a clip as diffusion noise-codebook indices (DDCM)](../method/compress-video-as-diffusion-noise-indices.md) (`method:compress-video-as-diffusion-noise-indices`): project:vision-generators-are-super-compressors summary names 'turbo ddcm'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): read in fuyi25/minimax-h3-tiny at 408d92a0e861: README.md names 'minimax h3'
