"""
v3 Step 3: Build Speech-Locked Visual Schedule, Remotion Definition Jobs & Zero-Repeat B-Roll Plan.

Reads `.cache/v3_beats_aroll/aroll_manifest.json` (`clips_timeline` from the actual
rendered MKVs) and binds every B-roll image (23 unique 4K upscaled assets, used
strictly once), every multi-color Brand Kit Definition Slide (20 total including
Eurocentrism & Afrocentrism split), the Lecture Overview Opener, and the B21
Split-Screen "YOU LEARNED ABOUT" Sidebar directly to exact spoken clause spans.
"""

import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

AROLL_MANIFEST = PROJECT_ROOT / ".cache" / "v3_beats_aroll" / "aroll_manifest.json"
OUT_PLAN = PROJECT_ROOT / ".cache" / "v3_cues_synced.json"

VEC_DIR = PROJECT_ROOT / "Raw photages" / "vector animatons"
V3_SLIDES_DIR = PROJECT_ROOT / "Raw photages" / "vector animatons" / "v3_slides"
V3_BROLL_DIR = PROJECT_ROOT / "Raw photages" / "Video" / "v3_broll"
OVR_DIR = PROJECT_ROOT / ".cache" / "overlays"


def span_for(beat: dict, target_indices: list[int]) -> tuple[float, float]:
    """Return exact [min_start, max_end] inside the rendered MKV for the given clip indices."""
    tset = set(target_indices)
    hits = [c for c in beat["clips_timeline"] if any(i in tset for i in c["indices"])]
    if not hits:
        raise ValueError(f"Indices {target_indices} not found in {beat['beat_id']}")
    st = min(c["start"] for c in hits)
    en = min(max(c["end"] for c in hits), max(0.5, beat["speech_dur"] - 0.08))
    return round(st, 4), round(max(st + 0.4, en), 4)


def p_parts(*tuples):
    return [{"text": txt, "accent": acc} for txt, acc in tuples]


def main() -> None:
    manifest = json.loads(AROLL_MANIFEST.read_text(encoding="utf-8"))
    by_id = {b["beat_id"]: b for b in manifest}

    remotion_jobs = []
    broll_jobs = []
    beat_cues: dict[str, list[dict]] = {b["beat_id"]: [] for b in manifest}

    def add_broll(bid: str, idxs: list[int], stem: str, motion_idx: int) -> None:
        st, en = span_for(by_id[bid], idxs)
        dur = round(en - st, 4)
        out_mp4 = V3_BROLL_DIR / f"broll_{stem}.mp4"
        broll_jobs.append(
            {
                "stem": stem,
                "dur_sec": dur,
                "motion_idx": motion_idx,
                "output_mp4": str(out_mp4.relative_to(PROJECT_ROOT)),
            }
        )
        beat_cues[bid].append(
            {
                "start": st,
                "end": en,
                "dur": dur,
                "kind": "full",
                "path": str(out_mp4.relative_to(PROJECT_ROOT)),
                "sfx": "slide",
                "desc": f"B-roll {stem}",
            }
        )

    def add_def_slide(
        bid: str,
        idxs: list[int],
        slide_id: str,
        eyebrow: str,
        lines: list[list[dict]],
        theme: str,
        subnote: str = "",
    ) -> None:
        st, en = span_for(by_id[bid], idxs)
        dur = round(en - st, 4)
        frames = max(36, int(round(dur * 30)))
        out_mp4 = V3_SLIDES_DIR / f"{slide_id}.mp4"
        remotion_jobs.append(
            {
                "id": slide_id,
                "compositionId": "KineticDefinitionSlide",
                "durationInFrames": frames,
                "codec": "h264",
                "outputFile": str(out_mp4),
                "inputProps": {
                    "eyebrow": eyebrow,
                    "lines": lines,
                    "theme": theme,
                    "subnote": subnote,
                },
            }
        )
        beat_cues[bid].append(
            {
                "start": st,
                "end": en,
                "dur": dur,
                "kind": "full",
                "path": str(out_mp4.relative_to(PROJECT_ROOT)),
                "sfx": "slide",
                "desc": f"Definition {slide_id} ({theme})",
            }
        )

    def add_existing_overlay(bid: str, idxs: list[int], kind: str, path: Path, sfx: str, desc: str) -> None:
        st, en = span_for(by_id[bid], idxs)
        dur = round(en - st, 4)
        beat_cues[bid].append(
            {
                "start": st,
                "end": en,
                "dur": dur,
                "kind": kind,
                "path": str(path.relative_to(PROJECT_ROOT)),
                "sfx": sfx,
                "desc": desc,
            }
        )

    # === B01: Hook ===
    add_existing_overlay("B01", [2, 4], "alpha", VEC_DIR / "V09_Popup_WorldOfCultures.mov", "pop", "World of Cultures popup")
    add_broll("B01", [5], "11_culture_norms_greetings", 0)
    add_broll("B01", [8, 10], "01_intro_diverse_people", 1)
    add_existing_overlay("B01", [11, 12, 13, 14], "full", VEC_DIR / "V02_CultureA_vs_B.mp4", "slide", "Culture A vs Culture B")

    # === B02: Lecture Overview Opener + Culture Rules ===
    st_ov, en_ov = span_for(by_id["B02"], [15, 16])
    dur_ov = round(en_ov - st_ov, 4)
    ov1_mp4 = V3_SLIDES_DIR / "OV01_LectureRoadmap.mp4"
    remotion_jobs.append(
        {
            "id": "OV01_LectureRoadmap",
            "compositionId": "LectureOverviewOpener",
            "durationInFrames": max(45, int(round(dur_ov * 30))),
            "codec": "h264",
            "outputFile": str(ov1_mp4),
            "inputProps": {
                "title": "CULTURES & SUBCULTURES",
                "subtitle": "LECTURE OUTLINE",
                "items": [
                    {"num": "01", "label": "High vs. Popular Culture & Social Class"},
                    {"num": "02", "label": "Mainstream, Subcultures & Power"},
                    {"num": "03", "label": "Ethnocentrism vs. Multiculturalism"},
                    {"num": "04", "label": "Countercultures, Lag & Drivers of Change"},
                ],
            },
        }
    )
    beat_cues["B02"].append(
        {
            "start": st_ov,
            "end": en_ov,
            "dur": dur_ov,
            "kind": "full",
            "path": str(ov1_mp4.relative_to(PROJECT_ROOT)),
            "sfx": "slide",
            "desc": "Lecture Overview Opener",
        }
    )
    add_def_slide(
        "B02", [17, 18], "D01_CultureRule", "KEY DEFINITION · CULTURE",
        [
            p_parts(("CULTURE IS MORE THAN ", False), ("NATIONALITY", True)),
            p_parts(("OR THE ", False), ("LANGUAGE", True), (" YOU SPEAK.", False)),
        ],
        "teal",
    )
    add_broll("B02", [19], "12_multilingual_friends_pakistan", 2)
    add_existing_overlay("B02", [30, 31, 32], "full", VEC_DIR / "V05_Society_Isometric_Grid.mp4", "slide", "Society Isometric Grid")

    # === B03: Everyday Pakistani Cultural Contrasts ===
    add_broll("B03", [34], "02_cricket_stadium_crowd", 3)
    add_broll("B03", [35], "03_art_gallery_exhibition", 0)
    add_broll("B03", [43, 45], "04_anarkali_bazaar_vs_boutique", 1)
    add_existing_overlay("B03", [46, 47], "alpha", OVR_DIR / "B03_sponsor.mov", "pop", "Sponsor joke popup")

    # === B04: Social Class Bridge ===
    add_existing_overlay("B04", [53, 54], "alpha", VEC_DIR / "V12_Badge_SocialClass.mov", "pop", "Social Class corner badge")
    add_def_slide(
        "B04", [57, 58, 59], "D02_SocialClass", "KEY CONCEPT · SOCIAL CLASS",
        [
            p_parts(("SOCIAL CLASS", True), (" IS A PRIMARY WAY WE", False)),
            p_parts(("DISTINGUISH ", False), ("CULTURAL PATTERNS", True), (".", False)),
        ],
        "charcoal",
    )

    # === B05: High Culture vs Low / Popular Culture ===
    add_existing_overlay("B05", [1], "alpha", OVR_DIR / "B05_highlow.mov", "pop", "High vs Low card")
    add_def_slide(
        "B05", [4, 5, 6, 7, 8], "D03_HighCulture", "DEFINITION · HIGH CULTURE",
        [
            p_parts(("HIGH CULTURE", True), (": PATTERNS THAT", False)),
            p_parts(("DISTINGUISH A SOCIETY'S ", False), ("ELITE", True), (".", False)),
        ],
        "crimson",
        subnote="(Not 'better' culture — simply elite-associated patterns)",
    )
    add_def_slide(
        "B05", [9, 10, 11, 12], "D04_PopularCulture", "DEFINITION · POPULAR (LOW) CULTURE",
        [
            p_parts(("POPULAR CULTURE", True), (": BEHAVIORS & IDEAS", False)),
            p_parts(("POPULAR WITH ", False), ("MOST PEOPLE", True), (" IN SOCIETY.", False)),
        ],
        "electric",
    )
    add_existing_overlay("B05", [18], "full", VEC_DIR / "V03_HighVsLowCulture_Slide.mp4", "slide", "High vs Low Culture slide")

    # === B06: Lux Style Awards vs Lit Fest / Maula Jatt vs Joyland ===
    add_broll("B06", [21], "17_awards_show_stage_glam", 2)
    add_broll("B06", [23, 24, 25], "18_literature_festival_auditorium", 3)
    add_broll("B06", [29, 30, 31, 32], "07_cinema_blockbuster_crowd", 0)
    add_existing_overlay("B06", [39, 40], "alpha", OVR_DIR / "B06_cinema.mov", "pop", "Maula Jatt vs Joyland card")

    # === B07: Mainstream vs Subcultures ===
    add_def_slide(
        "B07", [43, 45, 46, 47], "D05_MainstreamCulture", "DEFINITION · MAINSTREAM CULTURE",
        [
            p_parts(("MAINSTREAM CULTURE", True), (": PATTERNS ALIGNED", False)),
            p_parts(("WITH SOCIETY'S ", False), ("BROAD IDEAS", True), (".", False)),
        ],
        "orange",
    )
    add_def_slide(
        "B07", [48, 49, 51, 52], "D06_Subculture", "DEFINITION · SUBCULTURE",
        [
            p_parts(("SUBCULTURE", True), (": CULTURAL PATTERNS THAT", False)),
            p_parts(("SET APART A SEGMENT", True), (" OF POPULATION.", False)),
        ],
        "teal",
    )
    add_broll("B07", [54, 55, 56], "05_burger_cafe_lifestyle", 1)
    add_existing_overlay("B07", [58, 59], "full", VEC_DIR / "V04_Subculture_Burger_Icons.mp4", "slide", "Burger Subculture vector icons")
    add_existing_overlay("B07", [60, 62, 63, 65], "alpha", OVR_DIR / "B07_burgers.mov", "pop", "Material culture card")

    # === B08: Power & Norms ===
    add_def_slide(
        "B08", [73, 74], "D07_PowerNorms", "DEFINITION · NORM & SUBGROUP",
        [
            p_parts(("NORM OR STANDARD", True), (": DEFINED BY GROUPS", False)),
            p_parts(("WITH THE ", False), ("MOST POWER & DECISIONS", True), (".", False)),
        ],
        "charcoal",
    )
    add_existing_overlay("B08", [75, 76, 77, 78, 79, 80], "alpha", OVR_DIR / "B08_norm.mov", "pop", "Norm vs Subgroup card")

    # === B09: Is Pakistan a Melting Pot? ===
    add_broll("B09", [85, 86, 87], "22_pakistan_provinces_map_collage", 2)
    add_def_slide(
        "B09", [89], "D08_MeltingPot", "DEFINITION · MELTING POT",
        [
            p_parts(("MELTING POT", True), (": WHERE MANY CULTURES", False)),
            p_parts(("BLEND INTO ", False), ("ONE COMBINED CULTURE", True), (".", False)),
        ],
        "indigo",
    )
    add_broll("B09", [91, 92], "06_pakistan_cultural_tapestry", 3)

    # === B10: Privileged Culture & Minorities ===
    add_broll("B10", [100], "23_eid_moon_lantern_celebration", 0)
    add_existing_overlay("B10", [103, 104, 105, 106], "alpha", OVR_DIR / "B10_privileged.mov", "pop", "Privileged culture card")
    add_broll("B10", [109, 110, 111], "24_minority_festivals_coexistence", 1)

    # === B11: Judging Cultures: Ethnocentrism ===
    add_existing_overlay("B11", [124, 125], "alpha", OVR_DIR / "B11_ethno.mov", "pop", "Judgmental moment card")
    add_def_slide(
        "B11", [131, 132, 134], "D09_Ethnocentrism", "DEFINITION · ETHNOCENTRISM",
        [
            p_parts(("ETHNOCENTRISM", True), (": JUDGING ANOTHER CULTURE", False)),
            p_parts(("BY THE ", False), ("STANDARDS OF ONE'S OWN", True), (".", False)),
        ],
        "crimson",
    )

    # === B12: Eurocentrism & Afrocentrism ===
    add_def_slide(
        "B12", [135, 136, 137, 138], "D10a_Eurocentrism", "DEFINITION · EUROCENTRISM",
        [
            p_parts(("EUROCENTRISM", True), (": PRIVILEGING ", False), ("EUROPEAN", True)),
            p_parts(("CULTURE WHEN RECORDING ", False), ("HISTORY", True), (".", False)),
        ],
        "electric",
    )
    add_def_slide(
        "B12", [147, 148, 149, 150], "D10b_Afrocentrism", "DEFINITION · AFROCENTRISM",
        [
            p_parts(("AFROCENTRISM", True), (": CENTERING HISTORY &", False)),
            p_parts(("SOCIOLOGY ON ", False), ("AFRICAN CONTRIBUTIONS", True), (".", False)),
        ],
        "indigo",
    )

    # === B13: Multiculturalism & Cultural Relativism ===
    add_def_slide(
        "B13", [4, 5, 9, 11, 12, 13], "D11_Multiculturalism", "DEFINITION · MULTICULTURALISM",
        [
            p_parts(("MULTICULTURALISM", True), (": RECOGNIZING ", False), ("DIVERSITY", True)),
            p_parts(("& ", False), ("EQUAL STANDING", True), (" FOR ALL TRADITIONS.", False)),
        ],
        "teal",
        subnote="(Cultural Relativism: judging a culture by its own standards)",
    )
    add_existing_overlay("B13", [22, 23, 24], "alpha", VEC_DIR / "V11_Popup_Multiculturalism.mov", "pop", "Multiculturalism popup")

    # === B14: Structural Functionalism vs Conflict Theory ===
    add_def_slide(
        "B14", [34, 35], "D12_Functionalism", "THEORY · STRUCTURAL FUNCTIONALISM",
        [
            p_parts(("FUNCTIONALISM", True), (": CULTURES CREATE", False)),
            p_parts(("SOCIAL COHESIVENESS", True), (" & ", False), ("ORDER", True), (".", False)),
        ],
        "orange",
    )
    add_broll("B14", [38], "29_functionalism_gears_community", 2)
    add_def_slide(
        "B14", [41, 42, 43], "D13_ConflictTheory", "THEORY · CONFLICT THEORY",
        [
            p_parts(("CONFLICT THEORY", True), (": FAVORING ONE CULTURE", False)),
            p_parts(("CAN ", False), ("DISENFRANCHISE", True), (" SUBGROUPS.", False)),
        ],
        "crimson",
    )
    add_broll("B14", [44, 46, 47], "30_conflict_divide_wall", 3)

    # === B15: Countercultures & Aurat March ===
    add_def_slide(
        "B15", [58, 59, 61], "D14_Counterculture", "DEFINITION · COUNTERCULTURE",
        [
            p_parts(("COUNTERCULTURE", True), (": PUSHING BACK ON", False)),
            p_parts(("MAINSTREAM CULTURE", True), (" TO CHANGE SOCIETY.", False)),
        ],
        "charcoal",
    )
    add_broll("B15", [65, 66, 70], "08_civic_movement_posters", 0)
    add_existing_overlay("B15", [73, 80], "alpha", OVR_DIR / "B15_counter.mov", "pop", "Countercultures spark change")

    # === B16: Cultural Lag ===
    add_def_slide(
        "B16", [95, 96, 97], "D15_CulturalLag", "DEFINITION · CULTURAL LAG",
        [
            p_parts(("CULTURAL LAG", True), (": SOME PARTS OF CULTURE", False)),
            p_parts(("CHANGE FASTER", True), (" THAN OTHERS.", False)),
        ],
        "indigo",
    )
    add_broll("B16", [103, 104, 105, 106], "09_agrarian_harvest_fields", 1)
    add_broll("B16", [108, 109, 110], "31_modern_urban_school_summer", 2)

    # === B17: Drivers 1 & 2: Inventions & Discoveries ===
    add_def_slide(
        "B17", [115, 117, 118], "D16_InventionsDiscoveries", "CULTURAL CHANGE · DRIVERS 1 & 2",
        [
            p_parts(("INVENTIONS", True), (" (TECH & IDEAS) &", False)),
            p_parts(("DISCOVERIES", True), (" RESHAPE CULTURE.", False)),
        ],
        "electric",
    )
    add_broll("B17", [119], "32_smartphone_emojis_social_media", 3)
    add_broll("B17", [130, 131], "33_fresh_tomatoes_karahi_kitchen", 0)

    # === B18: Driver 3: Cultural Diffusion ===
    add_def_slide(
        "B18", [133, 136, 137, 138], "D17_CulturalDiffusion", "DEFINITION · CULTURAL DIFFUSION",
        [
            p_parts(("CULTURAL DIFFUSION", True), (": THE SPREAD OF TRAITS", False)),
            p_parts(("FROM ", False), ("ONE CULTURE TO ANOTHER", True), (".", False)),
        ],
        "teal",
    )
    add_broll("B18", [142, 143, 144, 146, 147], "10_samosa_cricket_chai_table", 1)
    add_existing_overlay("B18", [148, 149], "full", VEC_DIR / "V07_Cultural_Diffusion_Flow.mp4", "slide", "Cultural diffusion vector flow")

    # === B19: Symbolic Interactionism & Globalization ===
    add_def_slide(
        "B19", [160, 161, 162, 163, 164], "D18_SymbolicInteraction", "THEORY · SYMBOLIC INTERACTIONISM",
        [
            p_parts(("SYMBOLIC INTERACTIONISM", True), (": SOCIETY BUILT ON", False)),
            p_parts(("SHARED REALITY", True), (" & ", False), ("SHARED CULTURE", True), (".", False)),
        ],
        "orange",
    )
    add_broll("B19", [167, 168], "34_globalization_kpop_neon_world", 2)
    add_existing_overlay("B19", [169, 170], "alpha", OVR_DIR / "B19_global.mov", "pop", "Globalization overlap badge")

    # === B20: Final Verdict — Reference Slide Visual Homage! ===
    add_existing_overlay("B20", [172, 173], "alpha", OVR_DIR / "B20_verdict.mov", "pop", "Functionalism vs Conflict card")
    add_def_slide(
        "B20", [192, 193, 194], "D19_FabricThesis", "CORE TAKEAWAY",
        [
            p_parts(("CULTURE IS THE ", False), ("FABRIC", True), (" THAT", False)),
            p_parts(("BINDS SOCIETY", True), (" TOGETHER.", False)),
        ],
        "crimson",
    )

    # === B21: Split-Screen Lecture Overview Sidebar ("YOU LEARNED ABOUT") ===
    b21 = by_id["B21"]
    s1, e1 = span_for(b21, [197, 198])
    s2, e2 = span_for(b21, [201])
    s3, e3 = span_for(b21, [203])
    s4, e4 = span_for(b21, [204, 205])
    s5, e5 = span_for(b21, [207, 208])
    b21_dur = round(max(2.0, b21["speech_dur"] - 0.15), 4)
    ov2_mov = V3_SLIDES_DIR / "OV02_YouLearnedAbout.mov"
    remotion_jobs.append(
        {
            "id": "OV02_YouLearnedAbout",
            "compositionId": "LectureRecapSidebar",
            "durationInFrames": max(60, int(round(b21_dur * 30))),
            "codec": "prores",
            "outputFile": str(ov2_mov),
            "inputProps": {
                "bullets": [
                    {"text": "HIGH VS. POPULAR CULTURE & CLASS", "startSec": s1, "endSec": e1},
                    {"text": "SUBCULTURES & POWER IN SOCIETY", "startSec": s2, "endSec": e2},
                    {"text": "ETHNOCENTRISM VS. MULTICULTURALISM", "startSec": s3, "endSec": e3},
                    {"text": "COUNTERCULTURES & CULTURAL CHANGE", "startSec": s4, "endSec": e4},
                    {"text": "FUNCTIONALISM & CONFLICT THEORY", "startSec": s5, "endSec": e5},
                ]
            },
        }
    )
    beat_cues["B21"].append(
        {
            "start": 0.0,
            "end": b21_dur,
            "dur": b21_dur,
            "kind": "alpha",
            "path": str(ov2_mov.relative_to(PROJECT_ROOT)),
            "sfx": "pop",
            "desc": "Split-screen YOU LEARNED ABOUT overview sidebar",
        }
    )

    # De-duplicate or enforce clean separation within every beat (never overlapping cues!)
    for bid, cues in beat_cues.items():
        cues.sort(key=lambda c: c["start"])
        for i in range(len(cues) - 1):
            if cues[i]["end"] > cues[i + 1]["start"] - 0.05:
                cues[i]["end"] = round(max(cues[i]["start"] + 0.5, cues[i + 1]["start"] - 0.05), 4)
                cues[i]["dur"] = round(cues[i]["end"] - cues[i]["start"], 4)

    # Check zero-repetition across B-roll stems
    broll_stems = [b["stem"] for b in broll_jobs]
    assert len(broll_stems) == len(set(broll_stems)), f"Duplicate B-roll detected: {broll_stems}"

    plan = {
        "remotion_jobs": remotion_jobs,
        "broll_jobs": broll_jobs,
        "beat_cues": beat_cues,
    }
    OUT_PLAN.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print(
        f"[v3_03] Built speech-locked plan: {len(remotion_jobs)} Remotion jobs, "
        f"{len(broll_jobs)} ZERO-REPEAT 4K B-roll jobs -> {OUT_PLAN}"
    )


if __name__ == "__main__":
    main()
