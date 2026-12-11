"""HappyWan simple-prompt test (Josh 2026-12-10): short prompt, one set-plate reference, no hands in frame.

    python prompts/happywan_simple.py   # writes takes/S24_26_hw/jobs/hws1_graph.json + hws1_prompt.txt
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.join(os.path.dirname(HERE), "takes", "S24_26_hw", "jobs")
REF = "P0_plate_a_1.png"  # the Playways set plate, no person in it
DURATION = 25

PROMPT = (
    "POV shot of a person going down an impossibly long, colorful tube slide for 10 seconds, before shooting out and "
    "landing in an impossible liminal space inspired by @Image1, where the camera lands with a big splash in an "
    "endless ball pit. After a beat under the balls, the camera breaks above the ball pit to see the impossible space, "
    "where distant laughter and eerie, out-of-tune, joyful music plays. They make their way through the balls to one "
    "of the large cargo net walls and start climbing it, out of the ball pit.\n\n"
    "One continuous take, no cuts. No hands or arms are ever visible."
)


def main():
    g = {
        "1": {"class_type": "LoadImage", "inputs": {"image": REF}},
        "50": {"class_type": "HappyWanReferenceToVideoApi", "inputs": {
            "model": "happywan", "model.prompt": PROMPT, "model.resolution": "720P", "model.ratio": "9:16",
            "model.duration": str(DURATION), "model.audio": True, "model.seed": 26201, "model.watermark": False,
            "model.reference_images.image1": ["1", 0]}},
        "60": {"class_type": "SaveVideo", "inputs": {"filename_prefix": "ehih/S24_26_hw/hws1", "format": "auto",
                                                     "codec": "auto", "video": ["50", 0]}},
    }
    os.makedirs(JOBS, exist_ok=True)
    json.dump(g, open(os.path.join(JOBS, "hws1_graph.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(JOBS, "hws1_prompt.txt"), "w", encoding="utf-8").write(PROMPT)
    print(PROMPT)




# v2 (Josh 2026-12-10): shorter slide, a real splash, a pause to look around, a vaster and more
# ominous megalophobia space that doesn't look man-made. Two new Nano Banana plates as references.
REFS_V2 = ["P0v_mega_a_1.png", "P0v_mega_b_1.png"]
PROMPT_V2 = (
    "POV shot of a person going down a long, colorful tube slide for 5 seconds, before shooting out of it and "
    "landing with a huge splash in an endless ball pit, balls exploding up all around the camera. After a beat under "
    "the balls, the camera breaks the surface and stays there, slowly looking around at an impossibly vast liminal "
    "space inspired by @Image1 and @Image2: play structures of inhuman size rising out of the balls and disappearing "
    "into darkness, far too big to have been built by people. It feels ancient, empty and ominous. Distant laughter "
    "echoes, and eerie, out-of-tune, joyful music plays from somewhere far away. Then they wade slowly through the "
    "balls to one of the giant cargo net walls and start climbing it.\n\n"
    "One continuous take, no cuts. No hands or arms are ever visible."
)


def main_v2():
    g = {str(i): {"class_type": "LoadImage", "inputs": {"image": r}} for i, r in enumerate(REFS_V2, 1)}
    hw = {"model": "happywan", "model.prompt": PROMPT_V2, "model.resolution": "720P", "model.ratio": "9:16",
          "model.duration": str(DURATION), "model.audio": True, "model.seed": 26202, "model.watermark": False}
    for i in range(1, len(REFS_V2) + 1):
        hw[f"model.reference_images.image{i}"] = [str(i), 0]
    g["50"] = {"class_type": "HappyWanReferenceToVideoApi", "inputs": hw}
    g["60"] = {"class_type": "SaveVideo", "inputs": {"filename_prefix": "ehih/S24_26_hw/hws2", "format": "auto",
                                                     "codec": "auto", "video": ["50", 0]}}
    json.dump(g, open(os.path.join(JOBS, "hws2_graph.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(JOBS, "hws2_prompt.txt"), "w", encoding="utf-8").write(PROMPT_V2)


if __name__ == "__main__":
    main()
    main_v2()


# v3 (Josh 2026-12-10): Escher x Piranesi x megalophobia plates, Josh picked 1 and 3 of the second sheet.
REFS_V3 = ["P0x_surface_txt_1.png", "P0y_escher_a_1.png"]
PROMPT_V3 = (
    "POV shot of a person going down a long, colorful tube slide for 5 seconds, before shooting out of it and "
    "landing with a huge splash in an endless ball pit, balls exploding up all around the camera. After a beat under "
    "the balls, the camera breaks the surface and stays there, slowly looking around at an impossibly vast liminal "
    "space inspired by @Image1 and @Image2: an endless, chaotic tangle of tube slides, stairways, cargo nets and "
    "climbing cages crossing at every angle, rising into darkness with no top and no end, far too big to have been "
    "built by people. It feels ancient, empty and ominous. Distant laughter echoes, and eerie, out-of-tune, joyful "
    "music plays from somewhere far away. Then they wade slowly through the balls to one of the giant cargo net walls "
    "and start climbing it.\n\n"
    "One continuous take, no cuts. No hands or arms are ever visible."
)


def main_v3():
    g = {str(i): {"class_type": "LoadImage", "inputs": {"image": r}} for i, r in enumerate(REFS_V3, 1)}
    hw = {"model": "happywan", "model.prompt": PROMPT_V3, "model.resolution": "720P", "model.ratio": "9:16",
          "model.duration": str(DURATION), "model.audio": True, "model.seed": 26203, "model.watermark": False}
    for i in range(1, len(REFS_V3) + 1):
        hw[f"model.reference_images.image{i}"] = [str(i), 0]
    g["50"] = {"class_type": "HappyWanReferenceToVideoApi", "inputs": hw}
    g["60"] = {"class_type": "SaveVideo", "inputs": {"filename_prefix": "ehih/S24_26_hw/hws3", "format": "auto",
                                                     "codec": "auto", "video": ["50", 0]}}
    json.dump(g, open(os.path.join(JOBS, "hws3_graph.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(JOBS, "hws3_prompt.txt"), "w", encoding="utf-8").write(PROMPT_V3)


# v4 (Josh 2026-12-10): v3 plus a clear dark moment under the balls and a slow tilt up into the darkness.
PROMPT_V4 = (
    "POV shot of a person going down a long, colorful tube slide for 5 seconds, before shooting out of it and "
    "landing with a huge splash in an endless ball pit, balls exploding up all around the camera. The camera sinks "
    "under the balls: for a moment it is dark and muffled, coloured balls pressed against the lens, thin light "
    "leaking from above. Then the camera breaks the surface and stays there, slowly looking around at an impossibly "
    "vast liminal space inspired by @Image1 and @Image2: an endless, chaotic tangle of tube slides, stairways, cargo "
    "nets and climbing cages crossing at every angle. The camera slowly tilts up and up, following the structures as "
    "they rise into darkness with no top and no end, far too big to have been built by people. It feels ancient, "
    "empty and ominous. Distant laughter echoes, and eerie, out-of-tune, joyful music plays from somewhere far away. "
    "Then the camera comes back down and they wade slowly through the balls to one of the giant cargo net walls and "
    "start climbing it.\n\n"
    "One continuous take, no cuts. No hands or arms are ever visible."
)


def main_v4():
    g = {str(i): {"class_type": "LoadImage", "inputs": {"image": r}} for i, r in enumerate(REFS_V3, 1)}
    hw = {"model": "happywan", "model.prompt": PROMPT_V4, "model.resolution": "720P", "model.ratio": "9:16",
          "model.duration": str(DURATION), "model.audio": True, "model.seed": 26204, "model.watermark": False}
    for i in range(1, len(REFS_V3) + 1):
        hw[f"model.reference_images.image{i}"] = [str(i), 0]
    g["50"] = {"class_type": "HappyWanReferenceToVideoApi", "inputs": hw}
    g["60"] = {"class_type": "SaveVideo", "inputs": {"filename_prefix": "ehih/S24_26_hw/hws4", "format": "auto",
                                                     "codec": "auto", "video": ["50", 0]}}
    json.dump(g, open(os.path.join(JOBS, "hws4_graph.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(JOBS, "hws4_prompt.txt"), "w", encoding="utf-8").write(PROMPT_V4)


if __name__ == "__main__":
    main_v3()
    main_v4()
