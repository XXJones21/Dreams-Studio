"""HappyWan reference-to-video one-take tests, prompts and generated references only (no blockout).

Josh 2026-12-10: 15 s continuous take of S24-S26, and a 30 s take with the shots before and
after (S23-S28), using only the new Nano Banana 3 references. Prompt layout follows the HappyWan
guide (docs.comfy.org/tutorials/partner-nodes/wan/happywan): name every @ImageN and its job,
state scale, timed segments, then light and sound.

    python prompts/happywan_oner.py        # writes takes/S24_26_hw/jobs/hw_*_graph.json + upload flags
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TAKE = os.path.join(ROOT, "takes", "S24_26_hw")
JOBS = os.path.join(TAKE, "jobs")

REFS = {  # key -> (file under takes/S24_26_hw/keys, what it is)
    "mouth": ("SL1_mouth_1.png", "the round mouth of the orange tube slide, seen from the dim brown padded crawl tube, my hands on its rim"),
    "spiral": ("SL2_spiral_1.png", "the inside of the slide's tight right-hand spiral"),
    "drop": ("SL3_drop_1.png", "the long straight drop inside the slide toward a disc of cold blue-grey light"),
    "exit": ("P1_exit_a_1.png", "shooting out of the tube mouth high above the Playways, my hands on the orange lip"),
    "fall": ("P2_fall_a_1.png", "free fall over the ball sea, tube slides arching out of the balls below"),
    "impact": ("K6b_f3120_1.png", "the instant of hitting the ball sea, balls bursting up around my arm"),
    "under": ("UB1b_under_1.png", "buried under the balls, dark, thin blue light from above"),
    "surface": ("SF1_surface_1.png", "surfacing at eye level with the balls, looking out across the ball sea"),
    "plate": ("P0_plate_a_1.png", "the Playways itself: the endless ball-sea floor with tube slides twisting in and out of it and towers rising into blue haze"),
}

BEATS = {
    "S23": ("Climbing in and the drop",
            "I climb out of the dim brown padded crawl tube into the round mouth of the orange slide (as in {mouth}), my two "
            "hands on its scuffed rim, onto a short flat lip. The floor rolls over under me and drops away steeply; my hands "
            "grab at the walls and skid, nothing to hold. I plunge feet first down the steep chute, accelerating hard, the "
            "seam rings rushing up and past, until the chute bends into the start of a spiral."),
    "S24": ("The spiral",
            "Sliding fast inside the tight right-hand spiral (as in {spiral}): the tube always turning right and down, the "
            "outside wall rising beside me, collars and bolt caps flicking past one after another, brighter patches of "
            "orange glow strobing through the walls, my hands skidding on the plastic at the bottom corners. Faster and "
            "faster, thrown against the outside of the curve, the turn hiding whatever is ahead."),
    "S25": ("The straight drop",
            "The spiral lets go and the tube straightens and points almost straight down (as in {drop}); I drop down a long "
            "straight shaft, the collars rushing past in rings, a tiny pale disc of cold blue-grey light far below at the "
            "end, growing until it fills the middle of the frame."),
    "S26": ("Out into the Playways",
            "The round mouth rushes up and I shoot out of it into open air high above the Playways (as in {exit}, the world "
            "of {plate}); for a moment the whole endless ball sea and the towers spread out below. Free fall, pitching "
            "forward and down (as in {fall}): my hands fly up at the bottom corners grabbing at nothing, net bridges and fat "
            "tube slides rush past, slides arching out of the balls below, the ball sea swelling. I hit the surface (as in "
            "{impact}): balls burst up across the view and I punch down into them."),
    "S27": ("Under",
            "Under the balls (as in {under}): dim coloured balls pressed against the view, my hands clawing at them, thin "
            "cold blue light leaking from above and slowly growing as I rise."),
    "S28": ("Surfacing",
            "My hands push up through the balls, my view breaks the surface, balls spilling off my arms (as in {surface}); "
            "I look slowly around at the hazy Playways and hold on a level view across the ball sea toward the towers."),
}

SOUND = {
    "S23": "plastic squeal as I climb in, a sharp breath, a jolt as the floor drops, then the hiss of sliding rising to a roar",
    "S24": "the rattling, squeaking roar of a body on a plastic slide, palms hissing on the walls, a hollow thump at every joint",
    "S25": "the slide roar rising to a howl as the shaft drops straight down, a breath held",
    "S26": "a sudden hollow opening into a vast reverb, rushing wind, a gasp, then a huge clattering crash of plastic balls going instantly muffled",
    "S27": "muffled clatter, my heartbeat, pressure",
    "S28": "balls rolling off, a gasp, then near silence and a low hum where the party was",
}

TAKES = {
    "hw15_S24_S26": {"shots": ["S24", "S25", "S26"], "refs": ["spiral", "drop", "exit", "fall", "impact", "plate"],
                     "end": "plunging under the surface of the balls, dim coloured balls crushing in from every side, the light going dark"},
    "hw30_S23_S28": {"shots": ["S23", "S24", "S25", "S26", "S27", "S28"],
                     "refs": ["mouth", "spiral", "drop", "exit", "fall", "impact", "under", "surface", "plate"],
                     "end": "a level view across the endless ball sea toward the towers, hazy and still"},
}


def build_prompt(take):
    refs = TAKES[take]["refs"]
    tag = {k: f"@Image{i}" for i, k in enumerate(refs, 1)}
    shots = TAKES[take]["shots"]
    secs = 5 * len(shots)
    lines = [
        f"One single continuous first-person take, {secs} seconds, with no cuts. The camera is my own eyes: a tired father "
        "who has followed his daughter down a children's tube slide and falls into the Playways, an impossible, endless "
        "indoor play place. The only part of me ever visible is my own two bare hands and forearms at the bottom of the "
        "frame: exactly two hands, no sleeves, no watch. No other person appears anywhere.",
        "References, each with one job: " + "; ".join(f"{tag[k]} is {REFS[k][1]}" for k in refs) + ". Match their "
        "materials, colours and light exactly. The slide is an enclosed tube about 80 cm across, of dull faded orange "
        "rotomolded plastic with darker seam rings and fat round bolt caps, thin warm light glowing through its walls. "
        "The Playways floor is one endless sea of plastic balls in red, yellow, blue, green, orange and purple; glossy "
        "tube slides twist in and out of it like sea serpents; green-framed mesh towers with countless small amber-lit "
        "windows, rope net bridges and bubble pods rise out of it into deep blue haze. The drop from the tube mouth to "
        "the balls is about 15 metres; the towers are hundreds of metres tall.",
    ]
    for i, s in enumerate(shots):
        title, beat = BEATS[s]
        lines.append(f"[{5 * i}-{5 * i + 5}s] {title}. " + beat.format(**tag) + f" Sound: {SOUND[s]}.")
    lines += [
        f"The take ends on {TAKES[take]['end']}.",
        "Camera: handheld first-person body camera that moves like a real person's head and body, carried by the slide "
        "and by gravity; motion blur at speed; every change of direction flows out of the one before. Light: warm orange "
        "glow through the slide walls, then cold blue haze with small spotlights and warm amber windows in the Playways. "
        "Look: saturated early-1990s 35mm film, real practical sets and materials, film grain, slight halation.",
        "Audio: only the sound effects described, close and physical, no music, no dialogue.",
        "Avoid: a cut, a fade, a dissolve, a jump in time, third-person view, a mascot, a statue, any giant figure, "
        "other people, faces, text, logos, water, a water slide, a metal or sci-fi tube, lamps inside the tube, a "
        "ceiling over the Playways, cartoon or CGI look.",
    ]
    return "\n\n".join(lines)


def graph(take, seed):
    refs = TAKES[take]["refs"]
    g = {str(i): {"class_type": "LoadImage", "inputs": {"image": REFS[k][0]}} for i, k in enumerate(refs, 1)}
    hw = {"model": "happywan", "model.prompt": build_prompt(take), "model.resolution": "720P", "model.ratio": "9:16",
          "model.duration": str(5 * len(TAKES[take]["shots"])), "model.audio": True, "model.seed": seed,
          "model.watermark": False}
    for i in range(1, len(refs) + 1):
        hw[f"model.reference_images.image{i}"] = [str(i), 0]
    g["50"] = {"class_type": "HappyWanReferenceToVideoApi", "inputs": hw}
    g["60"] = {"class_type": "SaveVideo", "inputs": {"filename_prefix": f"ehih/S24_26_hw/{take}", "format": "auto",
                                                     "codec": "auto", "video": ["50", 0]}}
    g["61"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": f"ehih/S24_26_hw/{take}_last", "images": ["50", 1]}}
    return g


def main():
    os.makedirs(JOBS, exist_ok=True)
    for n, take in enumerate(TAKES, 1):
        path = os.path.join(JOBS, f"{take}_graph.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(graph(take, 26101 + n), f, indent=1)
        with open(os.path.join(JOBS, f"{take}_prompt.txt"), "w", encoding="utf-8") as f:
            f.write(build_prompt(take))
        ups = " ".join(f"--upload {i}.image=keys/{REFS[k][0]}" for i, k in enumerate(TAKES[take]["refs"], 1))
        print(f"{take}: {ups}")


if __name__ == "__main__":
    main()
