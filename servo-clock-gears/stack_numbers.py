"""Plan B axial stack-up numbers: tube spans, the window each tube end may land in, and the
cut length with its tolerance. Shared by stackup_drawing.py and cut_sheet.py; every number
comes from servo_frame_b.scad's STACKB echo. The window rules are in stackup_drawing.py's
docstring."""
import os, numpy as np
import check_frame as cf

GRUB_R = 1.6
KEYS = ("gear_z hub_len axial_gap pillar_top bridge_z bridge_t pcb_standoff led_back led_t dial_back dial_t "
        "screen_z screen_t hand_z hand_t tube_span post_span base_t hg_fa tube_ods post_od hg_ra hg_cd b_zc "
        "hub_wall bore_fit pillar_d wall_gap led_dial_gap post_stub").split()


def numbers(defs=()):
    cf.SCAD = os.path.join(cf.HERE, "servo_frame_b.scad")
    N = dict(zip(KEYS, [eval(x) for x in cf.echo_line(list(defs), "STACKB")]))
    N["dial_front"] = d = N["dial_back"] + N["dial_t"]
    N["hand_lo"] = lo = [d + h for h in N["hand_z"]]
    N["hand_hi"] = hi = [h + N["hand_t"] for h in lo]
    g, hl, fa = N["gear_z"], N["hub_len"], N["hg_fa"]
    N["bot"] = [(N["pillar_top"] + 0.2, g[0] - hl / 2 - GRUB_R - 1.0), (g[0] + fa + 0.5, g[1] + fa / 2)]
    N["top"] = [(hi[0], N["screen_z"] - 0.5), (hi[1], lo[0] - 0.4)]
    rows = []
    for i in range(2):
        nom = N["tube_span"][i][1] - N["tube_span"][i][0]
        a, b = N["top"][i][0] - N["bot"][i][1], N["top"][i][1] - N["bot"][i][0]
        assert a - 1e-9 <= nom <= b + 1e-9, (i, a, nom, b)
        cut = round((a + b) / 2 * 2) / 2
        tol = np.floor((min(cut - a, b - cut) - 0.3) * 2) / 2
        rows.append((nom, a, b, cut, tol))
    N["rows"] = rows
    N["post_len"] = N["post_span"][1] - N["post_span"][0]
    # post: the stub behind the base may be 3..wall_gap-2 (solderable, clear of the wall);
    # the front end sits on the screen's back (its mount is not designed yet)
    N["post_win"] = (N["post_len"] - (N["post_stub"] - 3), N["post_len"] + (N["wall_gap"] - 2 - N["post_stub"]))
    return N
