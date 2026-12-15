# Archviz stage 4: cameras

The kind owns the camera rules; the general layout method is in the studio's layout stage skill when present.

**For.** The views the client approves before any expensive render. **Takes.** The clay or shaded scene and the
view list from intake. **Makes.** One camera per still and the route: a curve at eye height, a camera following it,
a target for the look direction, seconds per leg.

**Operations.** `blender.preview` in clay at every 24th frame of the route and once per still; `image.perspective`
on each still to read the horizon and the vertical lines. A plain clay room gives it too few edges (the proof found 2):
project the model's own wall corners, jambs and floor and ceiling lines through the shot camera at that frame
(`world_to_camera_view` in the scene script) into a `render.perspective_lines.v1` file and pass it as `lines`. Add furniture
verticals when one wall corner is in shot (a group needs two lines), and judge verticals by the vertical lines'
own tilt: lens shift moves the horizon, so `pitch_deg` reads the shift (5.7 degrees at shift 0.05 on 18 mm), not a tilt.

**Settings.**
- Eye height 1.5 to 1.65 m; a lens near 50 mm reads as the eye, interiors start at 16 to 20 mm and go no wider than
  the room needs, since distortion grows with width. An open archviz skill keeps 24 to 35 mm as the usual interior
  range and calls anything wider a deliberate choice: use 24 mm when the room fits, 16 to 20 mm only when it does not.
- Keep verticals parallel with lens shift, never by tilting the camera.
- About 6 seconds a move, at most 1 m a second, eased start and stop; hold on the hero view.
- Lock the camera and composition before blocking furniture.

**Check that ends it.** Verticals within 0.5 degrees in every still; camera height and lens equal the view list; the
route clips no wall and no door frame; the client's yes on the clay views.

**World holds.** The cameras file beside the scene scripts.

**Usual failures.** A lens so wide the room inflates. Tilted verticals. Furniture placed before the view is decided,
then moved for every camera.

**Hosted.** Code first: views are geometry.

**Ask the index.** How do I keep verticals straight in an interior still? What lens suits a small bathroom?
