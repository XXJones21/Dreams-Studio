"""Nano Banana 3 keyframes for the S24-26 HappyWan one-take test.

Each keyframe restyles a clean blockout frame (camera and layout) with the locked
set keys (look). Writes, per key, a Cloud API graph and a Comfy Router body into
takes/S24_26_hw/jobs/. Run them with scripts/comfy_cloud.py (run / router).

    python prompts/nb3_keys_s24_26.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JOBS = os.path.join(ROOT, "takes", "S24_26_hw", "jobs")
INPUTS = os.path.join(ROOT, "takes", "S24_26_hw", "inputs")

STYLE = (
    "Photorealistic early-1990s live-action film still, shot on 35mm film with a real wide lens, a practical set built "
    "from real physical materials, visible film grain, slight halation, natural textures and real-world scale. "
    "First-person point of view of a tired father; the only part of him that can appear is his own two bare hands "
    "and forearms at the bottom of the frame. No other people, no faces, no figures, no text, no logos."
)
SLIDE = (
    "The slide is a dull faded orange rotomolded plastic tube slide: matte chalky scuffed plastic, darker seam rings at "
    "the joints, plastic collars with fat round bolt caps, thin warm light glowing through the plastic walls. "
    "No metal, no rivets, no lamps inside the tube, no water."
)
PLAYWAYS = (
    "The Playways is a vast dim indoor space: a dense knot of grimy faded tube slides, torn sagging net catwalks, dark "
    "mesh-caged towers with endless small amber windows, dusty bubble pods, cold blue-grey haze, and far below a vast "
    "sea of dull red, yellow, blue and green plastic balls. No ceiling or roof is ever visible. There is no mascot, "
    "no statue and no giant figure anywhere: where the clay frame has an orange character, put more towers and tubes."
)
# v2 Playways look (Josh 2026-12-10): his source image (refs/playways-source-josh.webp) and the
# "Playways" broadcast short (youtube.com/shorts/TJGQ_x-f4FU), not the gloomy v3 set key.
PLAYWAYS_V2 = (
    "The Playways looks like the reference photos: a saturated early-1990s film photograph of an impossible indoor "
    "play place. Dense, endless, vertical: glossy worn tube slides in orange, red, yellow, green, blue and purple "
    "coiling around each other in every gap, rope cargo nets and sagging net bridges, green-framed mesh-caged towers "
    "stacked with countless small warm amber-lit windows, clear bubble pods, stairways and catwalks, deep blue haze "
    "lit by small spotlights and warm practical lamps, and far below a vast sea of plastic balls. The towers and tubes "
    "in the clay frame are placeholders for position and scale only: build them as these dense structures. The "
    "structure rises out of sight into blue haze; no ceiling or roof is visible. There is no mascot, no statue, no "
    "creature and no giant figure anywhere, and no people."
)
CLAY = (
    "Image 1 is a grey-and-brown clay 3D blockout frame. Keep its exact camera position, angle, lens and composition, "
    "the path and size of every shape, and where the frame is open or closed; replace the clay with the real materials "
    "below. The small grey blocks at the bottom corners of Image 1 are my hands."
)

KEYS = [
    ("K1_f2761", "S24 start", ["blockout_f2761.png", "slide_key.jpg"],
     "Image 2 shows the look of the slide. Sliding fast feet-first down the inside of the tube; the tube curves away "
     "to the right and down in a tight spiral; my hands skid on the plastic at the bottom corners."),
    ("K2_f2880", "S24 end / S25 start", ["blockout_f2880.png", "slide_key.jpg"],
     "Image 2 shows the look of the slide. Whipping out of the last right-hand turn of the spiral as the tube "
     "straightens and points steeply down a long straight shaft, the collars running away in rings; far below at the "
     "end of the shaft, a tiny pale disc of light."),
    ("K3_f2980", "S25", ["blockout_f2980.png", "slide_key.jpg"],
     "Image 2 shows the look of the slide. Dropping straight down the long shaft, the collars rushing past; the round "
     "mouth of the tube far below is a disc of cold blue-grey light, bigger now, in the middle of the frame."),
    ("K4_f3010", "S26 exit", ["blockout_f3010.png", "slide_key.jpg", "playways_key.jpg"],
     "Image 2 shows the look of the slide and Image 3 the look of the Playways. I shoot out of the round mouth of the "
     "orange tube into open air, high above the Playways: the lip of the tube mouth frames the bottom of the view, "
     "towers and tangled tube slides all around, the ball sea far below."),
    ("K5_f3045", "S26 fall", ["blockout_f3045.png", "playways_key.jpg"],
     "Image 2 shows the look of the Playways. Free fall, pitched forward and down: my hands fly up at the bottom "
     "corners grabbing at nothing, the vast ball sea swelling below, towers and slide tubes rising around its edges. "
     "Ignore the flat blue rectangle in Image 1."),
    ("K6_f3120", "S26 impact", ["blockout_f3120.png", "playways_key.jpg"],
     "Image 2 shows the look of the Playways. The instant I hit the ball sea: dull red, yellow, blue and green plastic "
     "balls fill the frame up close and burst outward, my forearm plunging down into them at the lower centre, the "
     "light already going dim."),
]


LOOK_V2 = "playways_source.jpg", "playways_short_look.jpg"
KEYS_V2 = [
    ("K4b_f3010", "S26 exit", ["blockout_f3010.png", "slide_key.jpg", *LOOK_V2],
     "Image 2 shows the look of the orange slide; Images 3 and 4 show the look of the Playways. I shoot out of the "
     "round mouth of the orange tube into open air, high above the Playways: the worn orange lip of the tube mouth "
     "frames the bottom of the view with my two hands gripping it, the dense structures all around and the ball sea "
     "far below."),
    ("K5b_f3045", "S26 fall", ["blockout_f3045.png", *LOOK_V2],
     "Images 2 and 3 show the look of the Playways. Free fall, pitched forward and down: my hands fly up at the bottom "
     "corners grabbing at nothing, the vast ball sea swelling below, the dense structures rising all around its edges. "
     "Ignore the flat blue rectangle in Image 1."),
    ("K6b_f3120", "S26 impact", ["blockout_f3120.png", *LOOK_V2],
     "Images 2 and 3 show the look of the Playways. The instant I hit the ball sea: glossy red, yellow, blue, green, "
     "orange and purple plastic balls fill the frame up close and burst outward, my forearm plunging down into them at "
     "the lower centre, the dense structures and blue haze just visible above, the light already going dim."),
]


def prompt(beat, refs):
    parts = [CLAY, beat, STYLE]
    if "slide_key.jpg" in refs:
        parts.append(SLIDE)
    if "playways_key.jpg" in refs:
        parts.append(PLAYWAYS)
    if "playways_source.jpg" in refs:
        parts.append(PLAYWAYS_V2)
    return "\n\n".join(parts)


def cloud_graph(name, refs, text, seed):
    g = {}
    for i, r in enumerate(refs, 1):
        g[str(i)] = {"class_type": "LoadImage", "inputs": {"image": r}}
    nb = {"prompt": text, "resolution": "2K", "resolution.aspect_ratio": "9:16", "background": "opaque",
          "thinking_level": "MEDIUM", "seed": seed, "response_modalities": "IMAGE"}
    for i in range(1, len(refs) + 1):
        nb[f"images.image_{i}"] = [str(i), 0]
    g["10"] = {"class_type": "GeminiNanoBanana3", "inputs": nb}
    g["20"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": f"ehih/S24_26_hw/{name}", "images": ["10", 0]}}
    return g


def router_body(refs, text):
    parts = [{"text": text}]
    for r in refs:
        mime = "image/png" if r.endswith(".png") else "image/jpeg"  # all inputs are png or jpg
        parts.append({"inlineData": {"mimeType": mime, "data": f"@b64:../inputs/{r}"}})
    return {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "9:16", "imageSize": "2K"}}}


def main():
    os.makedirs(JOBS, exist_ok=True)
    for n, (name, shot, refs, beat) in enumerate(KEYS + KEYS_V2, 1):
        text = prompt(beat, refs)
        with open(os.path.join(JOBS, f"{name}_graph.json"), "w", encoding="utf-8") as f:
            json.dump(cloud_graph(name, refs, text, 24260 + n), f, indent=1)
        with open(os.path.join(JOBS, f"{name}_router.json"), "w", encoding="utf-8") as f:
            json.dump(router_body(refs, text), f, indent=1)
        uploads = " ".join(f"--upload {i}.image={os.path.join(INPUTS, r)}" for i, r in enumerate(refs, 1))
        print(f"{name} ({shot}): {len(refs)} refs\n  {uploads}")


if __name__ == "__main__":
    main()
