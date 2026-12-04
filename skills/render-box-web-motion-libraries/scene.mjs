// A paused Anime.js timeline seeked from time. Page contract: window.renderAt(canvas, t), t in seconds, no clock.
// Load as <script type="module" src="scene.mjs"></script> beside vendor/anime/anime.esm.min.js (sent as an input).
import { createTimeline } from "./vendor/anime/anime.esm.min.js";

const box = document.createElement("div");
box.style.cssText = "position:absolute;left:0;top:400px;width:200px;height:200px;background:#c9a24b";
document.body.appendChild(box);

// why: autoplay is off, so only renderAt moves the picture and any frame can be drawn first, twice or alone
const timeline = createTimeline({ autoplay: false }).add(box, { x: 1500, duration: 4000, ease: "linear" });

window.renderAt = (_canvas, t) => {
  timeline.seek(t * 1000); // Anime.js seeks in milliseconds
};
