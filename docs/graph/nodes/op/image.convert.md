# image.convert

Render Box operation · `op:image.convert`

Converts and resamples one image with libvips: format, a width and/or height box with fit contain (default, inside the box), cover (fills it, cropped to the most interesting part) or fill (stretched), quality, and blur_sigma, a Gaussian...

- Source: ops.py (OPS['image.convert'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: change image format, image conversion, image.convert, 图片格式转换

## Guidance

Converts and resamples one image with libvips: format, a width and/or height box with fit contain (default, inside the box), cover (fills it, cropped to the most interesting part) or fill (stretched), quality, and blur_sigma, a Gaussian blur in output pixels after the resample. One output, out/image.<format>; send many images as items, one image each. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [libvips](../tool/libvips.md) (`tool:libvips`): ops.py row image.convert: its guidance names libvips

## Linked from

- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [libvips vipsthumbnail sizing and attention crop](https://www.libvips.org/API/current/using-vipsthumbnail.html) · Reviewed 2026-12-12 · image.convert uses vipsthumbnail when sized. contain preserves aspect ratio, cover asks for an attention crop and fill forces the requested shape. blur_sigma applies after resizing, in output pixels.
  **Limit** · Unsized conversion uses vips copy. quality applies only to JPEG, WebP and AVIF, and an attention crop can still cut off the subject.
