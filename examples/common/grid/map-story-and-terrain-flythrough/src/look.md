# Look

goal: A 5-second route drawing itself over shaded relief to three pinned places.
look: hillshade from 315 degrees with elevation tint, red route, white pins, scale bar
checks:
- The route ends on the last pin within 1 percent of the width
- Every pin appears only when the route reaches it
- First frame against last: changed, min_changed 0.01
