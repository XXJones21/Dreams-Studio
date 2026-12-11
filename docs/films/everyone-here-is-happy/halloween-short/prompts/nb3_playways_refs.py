"""Nano Banana 3 Playways references from scratch (no blockout frames), for the S24-26 HappyWan take.

Josh 2026-12-10: the entire floor is an endless sea of ball pit with tube slides twisting in and
out of it; generate from scratch with the look references only (refs/playways-source-josh.webp and
the "Playways" broadcast short youtube.com/shorts/TJGQ_x-f4FU). No mascot or giant figure.
Writes Comfy Router bodies to takes/S24_26_hw/jobs/; run them with scripts/comfy_cloud.py router.

    python prompts/nb3_playways_refs.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.join(os.path.dirname(HERE), "takes", "S24_26_hw", "jobs")
LOOK = ["playways_source.jpg", "playways_short_look.jpg"]

WORLD = (
    "The Playways: an impossible indoor play place with no end. The entire floor, to the horizon in every direction, "
    "is one endless sea of plastic ball-pit balls in red, yellow, blue, green, orange and purple. Glossy worn tube "
    "slides in orange, red, yellow, green, blue and purple twist in and out of the ball sea like sea serpents: diving "
    "under the balls, arching up and out again, coiling around each other. Out of the sea rise green-framed mesh-caged "
    "towers stacked with countless small warm amber-lit windows, rope cargo nets and sagging net bridges strung "
    "between them, clear bubble pods, stairways and catwalks, all climbing out of sight into deep blue haze lit by "
    "small spotlights and warm practical lamps. No ceiling or roof is ever visible."
)
STYLE = (
    "Saturated early-1990s 35mm film photograph of a real practical set built from real materials: scuffed glossy "
    "rotomolded plastic, rope net, steel mesh. Film grain, slight halation around the lights, natural real-world "
    "scale. Images 1 and 2 show the look to match. No mascot, no statue, no creature, no giant figure, no people, "
    "no faces, no text, no logos."
)
POV = "First-person point of view of a tired father; the only part of him that can appear is his own two bare hands and forearms at the bottom of the frame."

REFS = [
    ("P0_plate", "Set plate, no person: a wide view from high up looking out across the Playways, the endless ball "
     "sea filling the lower half of the frame to the horizon, tube slides diving in and out of it in the foreground "
     "and middle distance, towers and nets rising on both sides into the blue haze."),
    ("P1_exit", POV + " I shoot out of the round mouth of a worn dull-orange plastic tube slide high above the "
     "Playways: the scuffed orange lip of the tube mouth frames the bottom of the view, my two hands gripping it, "
     "and beyond it a long drop to the endless ball sea, tube slides twisting in and out of the balls far below, "
     "towers and net bridges all around."),
    ("P2_fall", POV + " Free fall, pitched forward and looking down: the endless ball sea rushes up to fill most of "
     "the frame, two tube slides arch out of the balls and dive back in just below me, my hands fly up at the bottom "
     "corners grabbing at nothing, towers rising at the edges of the frame."),
]


# Slide and S27-S28 refs, also from scratch (Josh: no blockout for the slide either).
SLIDE_LOOK = ["slide_key.jpg", "playways_short_look.jpg"]
SLIDE = (
    "The slide is a long enclosed tube slide of dull faded orange rotomolded plastic: matte, chalky and scuffed, darker "
    "seam rings at the joints, plastic collars with fat round bolt caps, thin warm light glowing through the plastic "
    "walls. No metal, no rivets, no lamps inside the tube, no water. Saturated early-1990s 35mm film photograph of a "
    "real practical set, film grain, slight halation. Image 1 shows the slide's material; Image 2 shows the colour and "
    "film look. No people other than my hands, no faces, no text, no logos."
)
BARE = "My hands and forearms are bare: no sleeves, no watch, no rings."
SLIDE_REFS = [
    ("SL1_mouth", POV + " " + BARE + " I climb into the round mouth of the orange tube slide from a dim brown padded "
     "crawl tube: my two hands on the scuffed orange rim, a short flat lip just inside, and beyond it the chute "
     "rolls over and drops away steeply into the dark, darker seam rings receding down the drop."),
    ("SL2_spiral", POV + " " + BARE + " Sliding fast feet first inside the orange tube slide: the tube curves away "
     "hard to the right and down in a tight spiral, the outside wall rising beside me, collars and bolt caps "
     "flicking past, brighter patches of orange glow strobing through the walls, my hands skidding on the plastic "
     "at the bottom corners. Slight motion blur."),
    ("SL3_drop", POV + " " + BARE + " The tube straightens and points almost straight down: a long straight shaft of "
     "orange plastic, the collars rushing past in rings, and far below at the end a round mouth full of cold "
     "blue-grey light, about a fifth of the frame wide, my hands braced on the walls at the bottom corners."),
]
UNDER_REFS = [
    ("UB1_under", POV + " " + BARE + " Under the surface of the ball sea: dim red, yellow, blue, green, orange and "
     "purple plastic balls pressed right up against the view, my hands clawing between them, thin cold blue light "
     "leaking down through gaps from above. Dark, muffled, close."),
    ("SF1_surface", POV + " " + BARE + " Just after surfacing: my head has broken through the top of the ball sea, eye "
     "level with the balls, balls still rolling off my arms; a level view across the endless ball sea toward the "
     "towers, tube slides twisting in and out of the balls, everything hazy, still and silent."),
]


def body(text, look=None):
    parts = [{"text": text}]
    for r in look or LOOK:
        parts.append({"inlineData": {"mimeType": "image/jpeg", "data": f"@b64:../inputs/{r}"}})
    return {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "9:16", "imageSize": "2K"}}}


def main():
    os.makedirs(JOBS, exist_ok=True)
    for name, shot in REFS:
        with open(os.path.join(JOBS, f"{name}_router.json"), "w", encoding="utf-8") as f:
            json.dump(body("\n\n".join([shot, WORLD, STYLE])), f, indent=1)
        print("wrote", name)
    for name, shot in SLIDE_REFS:
        with open(os.path.join(JOBS, f"{name}_router.json"), "w", encoding="utf-8") as f:
            json.dump(body("\n\n".join([shot, SLIDE]), SLIDE_LOOK), f, indent=1)
        print("wrote", name)
    for name, shot in UNDER_REFS:
        with open(os.path.join(JOBS, f"{name}_router.json"), "w", encoding="utf-8") as f:
            json.dump(body("\n\n".join([shot, WORLD, STYLE])), f, indent=1)
        print("wrote", name)


if __name__ == "__main__":
    main()
