# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Build from measured dimensions and the real label art; compare a front-on still with the reference before any motion. Otherwise: modelling from memory, so proportions and label are subtly wrong. Source: https://www.youtube.com/watch?v=TITxXZoGW-4
- Bevel every edge and add faint surface wear; light with one large soft source and dark cards. Otherwise: sharp, perfect edges that make the render look fake. Source: https://www.youtube.com/watch?v=vRDcvU0scM4
- Keep copy, price and logo as an overlay in a page so it stays crisp and editable. Otherwise: putting text on the 3D model or in the render.
- Start liquid as a block inside the scene (`liquid: true`), or fake a pour with an animated curve. Otherwise: expecting a pour from a tap: liquid inflow is refused.
- Simulate at a higher sample rate and play back slower. Otherwise: interpolating frames for slow motion, which smears splashes.
- Frame for 9:16 and 16:9 from the same scene with two cameras. Otherwise: making one 16:9 film and cropping it for the feed. Source: https://videohive.net/category/after-effects-project-files/product-promo

## Common failures and their fixes

- Wrong label, colour or proportion. Fix: compare a front-on still with the reference before animating.
- Noisy glass and liquid. Fix: raise samples and light paths for those materials only, and denoise.
- Text built in 3D looks soft. Fix: overlay type from a page render.
- Cropped vertical version loses the product. Fix: reframe the camera per aspect ratio.
- Too many messages. Fix: one feature per shot and one line at the end.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From nutllwhy/code-brand-film, SKILL.md (MIT; the gates and floors read).**
- Write the assets note (with source addresses), the shot list and the copy before any timeline.
- A film can lint clean and still look like a template: one entrance move repeated, only crossfades between acts, a logo redrawn as a rough shape. Its own measure of an accepted film: about 105 moves, 9 to 12 distinct mechanics, 2 to 4 transitions that are not crossfades.
- Floors are minimums, not targets: adding motion to pass a count means the film lacks content.
- Placement rules checked in a real browser: text never covered, the logo never on text, everything inside title safe, no card parked half off screen.
- Never redraw a logo; show the product working in at least two acts.
- checked: ops ok (`web.capture`, `measure.layout`) · names: its audit scripts are not ours · licence read (MIT)

**From creatify-ai/video-ad-generator and ai-ad-prompt-guide (MIT; frameworks read).**
- Fill a brief before production: audience, the one promise, the proof, the call to action, the platforms.
- The first 3 seconds decide whether the ad is watched: open with a question, a point-of-view line or a number.
- Body beats of 2 to 4 seconds each: the main benefit, one or two supporting features, visible proof (before and after, a demonstration, a result).
- Make the vertical 9:16 master first, then other shapes; make a version with words on screen for platforms that play silent.
- When a generator makes a plate: at most 3 main subjects a scene, describe what is there rather than what is not, one person a scene.
- checked: ops ok (`measure.layout`) · names: the service's own calls not carried · licence read (MIT)
- Compare a reference-mastered mix with the mix before using it. Otherwise: a bright reference adds hiss to voice-over.
