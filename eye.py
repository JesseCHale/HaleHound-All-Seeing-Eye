#!/usr/bin/env python3
"""
HaleHound All-Seeing Anatomical ASCII Eye (Terminal Screensaver)
Zero-dependency Python 3 + 24-bit ANSI truecolor 3D sphere-projected eye.

Usage:
    python3 eye.py [--fps 24] [--mode predator|seal|bloom]

Controls:
    1       Predator mode
    2       Crimson Seal mode
    3       Thorny Bloom mode
    Space   Blink
    c       Provoke / crack & shatter seal
    q       Quit
"""

import argparse
import math
import os
import random
import select
import shutil
import signal
import sys
import time

IS_WINDOWS = os.name == "nt"
if not IS_WINDOWS:
    import termios
    import tty

RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
RAMP_LEN = len(RAMP)


def enable_windows_ansi():
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if not IS_WINDOWS:
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleOutputCP(65001)
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def build_iris_lut():
    na, nr = 128, 64
    fiber = [0.0] * (na * nr)
    gold = [0.0] * (na * nr)
    freqs = (7, 13, 19, 29, 43, 61)
    phases = tuple(i * 2.39996 + 0.7 for i in range(len(freqs)))
    amps = (0.22, 0.20, 0.17, 0.15, 0.12, 0.10)

    for ri in range(nr):
        rn = ri / (nr - 1)
        for ai in range(na):
            ang = (ai / na) * math.tau
            f = 0.54
            for k in range(len(freqs)):
                twist = rn * (1.8 if k % 2 == 0 else -1.4)
                f += math.sin(ang * freqs[k] + phases[k] + twist) * amps[k]
            f += math.sin(ang * 137 + rn * 3.1) * 0.08
            coll_r = 0.31 + math.sin(ang * 11.0) * 0.032
            coll = math.exp(-((rn - coll_r) / 0.08) ** 2)
            limbus = ((rn - 0.80) / 0.20) ** 1.5 * 0.85 if rn > 0.80 else 0.0
            ruff = (1.0 - rn / 0.07) * 0.55 if rn < 0.07 else 0.0
            val = max(0.03, min(1.0, f * 0.86 + coll * 0.36 - limbus - ruff))
            fiber[ri * na + ai] = val
            gold[ri * na + ai] = max(0.0, min(1.0, coll * 0.88 + max(0.0, 0.34 - rn) * 0.85 - limbus))
    return na, nr, fiber, gold


def build_vein_map():
    s = 128
    vmap = [0.0] * (s * s)
    rng = random.Random(133742)

    def deposit(x, y, rad, strength):
        cx = int((x * 0.5 + 0.5) * s)
        cy = int((y * 0.5 + 0.5) * s)
        rpx = max(1, int(math.ceil(rad * s)))
        for dy in range(-rpx, rpx + 1):
            py = cy + dy
            if py < 0 or py >= s:
                continue
            for dx in range(-rpx, rpx + 1):
                px = cx + dx
                if px < 0 or px >= s:
                    continue
                d = math.hypot(dx, dy) / rpx
                if d < 1.0:
                    v = (1.0 - d * d) * strength
                    idx = py * s + px
                    if v > vmap[idx]:
                        vmap[idx] = v

    def grow(x, y, ang, length, width, strength, depth):
        cx, cy, ca = x, y, ang
        steps = int(length * 90)
        for step in range(steps):
            t = step / max(1, steps)
            ca += (rng.random() - 0.5) * 0.34
            to_c = math.atan2(-cy, -cx)
            diff = to_c - ca
            while diff > math.pi:
                diff -= math.tau
            while diff < -math.pi:
                diff += math.tau
            ca += diff * 0.035
            cx += math.cos(ca) * 0.011
            cy += math.sin(ca) * 0.011
            rr = math.hypot(cx, cy)
            if rr < 0.43 or rr > 1.04:
                break
            deposit(cx, cy, width * (1.0 - t * 0.5), strength * (1.0 - t * 0.4))
            if depth > 0 and step > 5 and step % 10 == 0 and rng.random() < 0.65:
                side = 1.0 if rng.random() < 0.5 else -1.0
                grow(cx, cy, ca + side * (0.35 + rng.random() * 0.45),
                     length * 0.52, width * 0.72, strength * 0.8, depth - 1)

    for i in range(14):
        if i < 6:
            ba = (rng.random() - 0.5) * 0.95
        elif i < 12:
            ba = math.pi + (rng.random() - 0.5) * 0.95
        else:
            ba = (-math.pi * 0.5 if i == 12 else math.pi * 0.5) + (rng.random() - 0.5) * 0.6
        sx = math.cos(ba) * (0.90 + rng.random() * 0.08)
        sy = math.sin(ba) * (0.90 + rng.random() * 0.08)
        grow(sx, sy, ba + math.pi + (rng.random() - 0.5) * 0.35,
             0.36 + rng.random() * 0.22, 0.006 + rng.random() * 0.004, 0.78, 2)
    return s, vmap


def seg_dist(x, y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-6)))
    return math.hypot(x - (ax + dx * t), y - (ay + dy * t))


def read_key_nonblocking():
    if IS_WINDOWS:
        import msvcrt
        if msvcrt.kbhit():
            return msvcrt.getwch()
        return None
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None


def main():
    parser = argparse.ArgumentParser(description="HaleHound All-Seeing Anatomical ASCII Eye")
    parser.add_argument("--fps", type=float, default=24.0, help="Target frame rate (default: 24)")
    parser.add_argument("--mode", choices=("predator", "seal", "bloom"), default="predator", help="Initial mode")
    args = parser.parse_args()

    enable_windows_ansi()
    na, nr, iris_fiber, iris_gold = build_iris_lut()
    vein_s, vein_map = build_vein_map()
    rng = random.Random()

    old_term = None
    if not IS_WINDOWS and sys.stdin.isatty():
        old_term = termios.tcgetattr(sys.stdin.fileno())
        tty.setcbreak(sys.stdin.fileno())

    running = True

    def stop_handler(_sig, _frame):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, stop_handler)
    signal.signal(signal.SIGTERM, stop_handler)

    sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[2J")
    sys.stdout.flush()

    mode = args.mode
    look_x, look_y = 0.0, 0.0
    target_x, target_y = 0.0, 0.0
    next_saccade = 0.7
    blink_phase = 0.0
    is_blinking = False
    next_blink = 3.0
    dread = 0.25
    heart_phase = 0.0
    pupil_r = 0.195
    pulse_wave = 0.0
    seal_clicks = 0
    seal_crack = 0.0
    shatter_timer = 0.0

    # Falling volcanic ash & rising brimstone embers
    ash = [
        [rng.random(), rng.random(), rng.uniform(0.05, 0.14), rng.uniform(-0.04, 0.04), rng.choice(".,`~*")]
        for _ in range(36)
    ]
    brim = [
        [rng.random(), rng.random(), -rng.uniform(0.07, 0.18), rng.uniform(-0.04, 0.04), rng.choice("*+'^"), rng.random() < 0.45]
        for _ in range(24)
    ]

    lx, ly, lz = -0.36, -0.44, 0.82
    iris_radius = 0.43
    frame_dt = 1.0 / max(5.0, args.fps)
    t0 = time.monotonic()
    last = t0

    try:
        while running:
            now = time.monotonic()
            dt = min(0.1, max(0.001, now - last))
            last = now
            t = now - t0

            key = read_key_nonblocking()
            if key in ("q", "Q", "\x03", "\x1b"):
                break
            elif key == "1":
                mode = "predator"; seal_clicks = 0; seal_crack = 0.0; shatter_timer = 0.0
            elif key == "2":
                mode = "seal"; seal_clicks = 0; seal_crack = 0.0; shatter_timer = 0.0
            elif key == "3":
                mode = "bloom"; seal_clicks = 0; seal_crack = 0.0; shatter_timer = 0.0
            elif key == " ":
                is_blinking = True; blink_phase = 0.001
            elif key in ("c", "C"):
                pulse_wave = 1.0
                dread = min(1.0, dread + 0.4)
                if mode == "seal":
                    seal_clicks += 1
                    if seal_clicks < 3:
                        seal_crack = seal_clicks / 3.0
                    else:
                        seal_crack = 1.0; shatter_timer = 2.2; seal_clicks = 0
                        is_blinking = True; blink_phase = 0.001

            next_saccade -= dt
            if next_saccade <= 0.0:
                next_saccade = 0.45 + rng.random() * 1.6
                target_x = (rng.random() - 0.5) * 0.92
                target_y = (rng.random() - 0.5) * 0.58

            ease = 1.0 - math.exp(-dt * 9.5)
            look_x += (target_x - look_x) * ease
            look_y += (target_y - look_y) * ease

            dread += ((0.24 + 0.16 * math.sin(t * 0.7)) - dread) * dt * 1.4
            bpm = 88.0 + dread * 76.0 + (22.0 if shatter_timer > 0 else 0.0)
            heart_phase += (bpm / 60.0) * dt * math.tau
            hb = min(1.0, max(0.0, math.sin(heart_phase)) ** 8 + max(0.0, math.sin(heart_phase - 0.55)) ** 12 * 0.65)

            next_blink -= dt
            if next_blink <= 0.0 and not is_blinking:
                is_blinking = True; blink_phase = 0.001
                next_blink = 2.6 + rng.random() * 4.0
            lid_close = 0.0
            if is_blinking:
                blink_phase += dt * 6.8
                if blink_phase >= math.pi:
                    is_blinking = False; blink_phase = 0.0
                else:
                    lid_close = math.sin(blink_phase) ** 1.45
            eye_open = max(0.02, 1.0 - lid_close)

            pulse_wave = max(0.0, pulse_wave - dt * 1.9)
            target_pupil = 0.195 - dread * 0.06 - pulse_wave * 0.05 + hb * 0.012
            pupil_r += (target_pupil - pupil_r) * (1.0 - math.exp(-dt * 12.0))
            if shatter_timer > 0.0:
                shatter_timer = max(0.0, shatter_timer - dt)
                if shatter_timer == 0.0:
                    seal_crack = 0.0

            cols, rows = shutil.get_terminal_size((100, 34))
            cols = max(44, cols)
            rows = max(18, rows)
            usable_rows = rows - 1
            cx = cols * 0.5
            cy = usable_rows * 0.5
            eye_rx = min(cols * 0.44, usable_rows * 1.55)
            eye_ry = eye_rx * 0.27  # account for ~2:1 terminal cell height/width
            sphere_rx = eye_rx * 1.04
            sphere_ry = sphere_rx * 0.50

            cos_y, sin_y = math.cos(look_x), math.sin(look_x)
            cos_p, sin_p = math.cos(look_y), math.sin(look_y)

            # Step falling ash & rising brimstone embers into a fast cell lookup
            fx_cells = {}
            for fl in ash:
                fl[1] = (fl[1] + fl[2] * dt) % 1.0
                fl[0] = (fl[0] + (fl[3] + 0.015 * math.sin(t + fl[1] * 6.0)) * dt) % 1.0
                fx_cells[(int(fl[1] * usable_rows), int(fl[0] * cols))] = (fl[4], (156, 150, 154))
            for em in brim:
                em[1] = (em[1] + em[2] * dt) % 1.0
                em[0] = (em[0] + (em[3] + 0.02 * math.sin(t * 1.8 + em[1] * 5.0)) * dt) % 1.0
                col_em = (255, 184, 72) if em[5] else (255, 76, 26)
                fx_cells[(int(em[1] * usable_rows), int(em[0] * cols))] = (em[4], col_em)

            seal1, seal2 = [], []
            if mode == "seal" and shatter_timer <= 0.0:
                r1 = t * (0.5 + dread)
                r2 = -t * (0.4 + dread * 0.8) + math.pi / 3.0
                for si in range(3):
                    a1 = r1 + si * math.tau / 3.0
                    a2 = r2 + si * math.tau / 3.0
                    seal1.append((math.cos(a1) * 0.40, math.sin(a1) * 0.40))
                    seal2.append((math.cos(a2) * 0.40, math.sin(a2) * 0.40))

            out = ["\x1b[H"]
            last_rgb = None
            for row in range(usable_rows):
                dy = row - cy
                v = dy / max(1.0, eye_ry)
                for col in range(cols):
                    dx = col - cx
                    u = dx / max(1.0, eye_rx)
                    u_abs = abs(u)
                    ch = " "
                    rgb = None

                    inside = False
                    lid_top = -9.0
                    lid_bot = 9.0
                    if u_abs < 1.0:
                        arch = (1.0 - u * u) ** 0.78
                        mid_shift = lid_close * 0.36
                        lid_top = mid_shift - arch * (1.0 + 0.14 * math.sin((u + 0.24) * 1.4)) * eye_open
                        lid_bot = mid_shift + arch * (0.86 - 0.08 * math.sin(u * 1.2)) * (0.26 + 0.74 * eye_open)
                        if lid_top < v < lid_bot:
                            inside = True

                    if inside:
                        sx = dx / max(1.0, sphere_rx)
                        sy = dy / max(1.0, sphere_ry)
                        r2 = sx * sx + sy * sy
                        sz = math.sqrt(max(0.004, 1.0 - r2))

                        x1 = sx * cos_y - sz * sin_y
                        z1 = sx * sin_y + sz * cos_y
                        y2 = sy * cos_p - z1 * sin_p
                        z2 = sy * sin_p + z1 * cos_p

                        d_top = v - lid_top
                        d_bot = lid_bot - v
                        top_sh = min(1.0, max(0.16, (d_top * 2.5) ** 0.82))
                        bot_sh = min(1.0, max(0.40, d_bot * 4.5))
                        cor_sh = min(1.0, max(0.18, ((1.0 - u_abs) * 3.8) ** 0.75))
                        occ = top_sh * bot_sh * cor_sh
                        car = min(1.0, (-0.76 - u) / 0.22) if u < -0.76 else 0.0
                        ndl = max(0.12, sx * lx + sy * ly + sz * lz)

                        sp1 = math.exp(-((sx + 0.17) / 0.068) ** 2 - ((sy + 0.16) / 0.052) ** 2) * 1.45
                        sp2 = math.exp(-((sx - 0.16) / 0.032) ** 2 - ((sy - 0.13) / 0.032) ** 2) * 0.92
                        wet = min(1.25, (sp1 + sp2) * min(1.0, d_top * 4.5))

                        e_dist = math.hypot(x1, y2)
                        rr, gg, bb, lum = 0, 0, 0, 0.0
                        fch = ""

                        if z2 > 0.0 and e_dist < iris_radius:
                            rn = e_dist / iris_radius
                            p_norm = pupil_r / iris_radius
                            if rn < p_norm:
                                lum = 0.01
                            else:
                                ifrac = (rn - p_norm) / max(1e-4, 1.0 - p_norm)
                                ang = math.atan2(y2, x1)
                                if ang < 0.0:
                                    ang += math.tau
                                ai = int((ang / math.tau) * na) & (na - 1)
                                ri = min(nr - 1, int(ifrac * nr))
                                fib = iris_fiber[ri * na + ai]
                                gld = iris_gold[ri * na + ai]
                                concave = max(0.45, 0.88 + (x1 * -lx + y2 * -ly) * 1.15)
                                pulse = 1.05 + hb * 0.28 + dread * 0.22 + pulse_wave * 0.45
                                sh = min(1.35, fib * concave * (0.28 + 0.72 * top_sh) * pulse)
                                rr = min(255, int(45 + sh * 245 + gld * 65))
                                gg = min(255, int(8 + (sh ** 1.85) * 78 + gld * sh * 155))
                                bb = min(255, int(12 + (sh ** 2.3) * 62 + gld * 18))
                                lum = min(1.0, sh * 0.96 + gld * 0.16)

                            if mode == "seal" and shatter_timer <= 0.0:
                                md = 9.0
                                for si in range(3):
                                    sj = (si + 1) % 3
                                    md = min(md,
                                             seg_dist(x1, y2, seal1[si][0], seal1[si][1], seal1[sj][0], seal1[sj][1]),
                                             seg_dist(x1, y2, seal2[si][0], seal2[si][1], seal2[sj][0], seal2[sj][1]))
                                md = min(md, abs(e_dist - 0.395))
                                if seal_crack > 0.0 and abs(math.sin(math.atan2(y2, x1) * 3.5 + e_dist * 5.2)) < 0.05 * seal_crack:
                                    md = 0.01
                                if md < 0.032:
                                    sg = (1.0 - md / 0.032) * (0.85 + hb * 0.35)
                                    rr = 255
                                    gg = min(255, int(gg + sg * 215))
                                    bb = min(255, int(bb + sg * 200))
                                    lum = max(lum, 0.85)
                                    fch = "@" if md < 0.015 else "*"
                        else:
                            vx = max(0, min(vein_s - 1, int((x1 * 0.5 + 0.5) * vein_s)))
                            vy = max(0, min(vein_s - 1, int((y2 * 0.5 + 0.5) * vein_s)))
                            vraw = vein_map[vy * vein_s + vx]
                            vn = min(1.0, (vraw - 0.24) / 0.52) if vraw > 0.24 else 0.0
                            lao = 0.52 + 0.48 * ((e_dist - iris_radius) / 0.055) if e_dist < iris_radius + 0.055 else 1.0
                            sc = (0.20 + ndl * 0.80) * occ * (0.34 + sz * 0.66) * lao
                            vp = min(1.0, vn * (0.75 + dread * 0.65 + hb * 0.25))
                            rr = min(255, int(sc * 232 * (1.0 - vp * 0.1) + vp * 195 + car * 130))
                            gg = min(255, int(sc * 222 * (1.0 - vp * 0.92) * (1.0 - car * 0.72)))
                            bb = min(255, int(sc * 228 * (1.0 - vp * 0.90) * (1.0 - car * 0.64)))
                            lum = min(1.0, sc * 0.85 + vp * 0.25)
                            if vp > 0.42:
                                fch = "#" if vp > 0.72 else "~"

                        if wet > 0.16:
                            ws = min(1.0, wet)
                            rr = min(255, int(rr + (255 - rr) * ws))
                            gg = min(255, int(gg + (250 - gg) * ws))
                            bb = min(255, int(bb + (255 - bb) * ws))
                            lum = min(1.0, lum + ws * 0.88)
                            if ws > 0.70:
                                fch = "@"
                            elif ws > 0.38:
                                fch = "*"

                        if lum >= 0.04:
                            ch = fch or RAMP[min(RAMP_LEN - 1, int(lum * RAMP_LEN))]
                            rgb = (rr, gg, bb)
                    else:
                        if u_abs < 1.05:
                            uc = max(-0.995, min(0.995, u))
                            arch = (1.0 - uc * uc) ** 0.78
                            mid_shift = lid_close * 0.36
                            tl = mid_shift - arch * (1.0 + 0.14 * math.sin((uc + 0.24) * 1.4)) * eye_open
                            bl = mid_shift + arch * (0.86 - 0.08 * math.sin(uc * 1.2)) * (0.26 + 0.74 * eye_open)
                            dt_lid = tl - v
                            db_lid = v - bl
                            if 0.0 <= dt_lid < 0.17:
                                rim = 1.0 - dt_lid / 0.17
                                cval = int(95 + rim * 115)
                                if dt_lid < 0.06:
                                    ch = "/" if u < -0.32 else ("\\" if u > 0.32 else "=")
                                    rgb = (cval, int(cval * 0.34), int(cval * 0.40))
                                elif math.sin(u * 40.0) > 0.2:
                                    ch = "\\" if u < -0.15 else ("/" if u > 0.15 else "|")
                                    rgb = (int(cval * 0.8), int(cval * 0.26), int(cval * 0.32))
                            elif 0.0 <= db_lid < 0.09:
                                rim = 1.0 - db_lid / 0.09
                                cval = int(85 + rim * 95)
                                ch = "_" if db_lid < 0.045 else "."
                                rgb = (cval, int(cval * 0.42), int(cval * 0.46))
                        if ch == " " and mode == "bloom":
                            ang = math.atan2(dy * 2.0, dx)
                            rr_b = math.hypot(u, v)
                            pw = 1.04 + (0.42 + dread * 0.35) * (0.5 + 0.5 * math.cos(ang * 6.0 + t * 0.6))
                            if 0.96 < rr_b < pw:
                                thorn = math.sin(ang * 18.0 - t * 1.4) > 0.55
                                ch = "*" if thorn else "#"
                                rgb = (255, 68, 92) if thorn else (168, 18, 38)

                    if ch == " ":
                        fx = fx_cells.get((row, col))
                        if fx is not None:
                            ch, rgb = fx
                    if ch == " ":
                        if last_rgb is not None:
                            out.append("\x1b[0m")
                            last_rgb = None
                        out.append(" ")
                    else:
                        if rgb != last_rgb:
                            out.append(f"\x1b[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m")
                            last_rgb = rgb
                        out.append(ch)
                out.append("\n")

            footer = f" HaleHound™ ALL-SEEING EYE [{mode.upper()}] | bpm {bpm:5.1f} | look ({look_x:+.2f},{look_y:+.2f}) | [1/2/3] mode [Space] blink [c] crack [q] quit "
            out.append("\x1b[38;2;195;84;98m" + footer[:cols].center(cols) + "\x1b[0m")
            sys.stdout.write("".join(out))
            sys.stdout.flush()

            elapsed = time.monotonic() - now
            if frame_dt - elapsed > 0:
                time.sleep(frame_dt - elapsed)
    finally:
        if old_term is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_term)
        sys.stdout.write("\x1b[0m\x1b[?25h\x1b[?1049l")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
