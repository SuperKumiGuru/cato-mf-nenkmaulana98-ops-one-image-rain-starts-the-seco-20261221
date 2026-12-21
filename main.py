# OPS Entry-1797838507180: generates "One Image: Rain Starts at the Second the Laundry Goes Out" — pure-Python stdlib PNG of the wet-towel moment with sky sunbeam, raindrop focal point, and laundry-basket concrete detail.
#!/usr/bin/env python3
"""One image: rain starts the second the laundry goes out."""
import struct, zlib, os


def _chunk(f, ctype, data):
    f.write(struct.pack(">I", len(data)))
    chunk = ctype + data
    f.write(chunk)
    crc = zlib.crc32(chunk) & 0xFFFFFFFF
    f.write(struct.pack(">I", crc))


def main():
    W, H = 1024, 1024
    L = lambda a, b, t: int(a + (b - a) * t)

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            pix[y][x] = c

    pix = [[(255, 255, 255)] * W for _ in range(H)]

    # =========================================================
    # 1. SKY — top storm gray breaking to bright blue below
    # =========================================================
    for y in range(int(H * 0.78)):
        if y < 300:
            pp_ = y / 300.0
            rb, gb, bbv_b = L(20, 75, pp_), L(28, 64, pp_), L(50, 100, pp_)
        else:
            bp = (y - 300) / max(int(H * 0.78) - 300, 1)
            rb, gb, bbv_b = L(75, 218, bp), L(64, 228, bp), L(100, 252, bp)
        for x in range(W):
            n = (x * 31 + y * 17 + x // 8) % 9 - 4
            rr = max(0, min(255, rb + n // 3))
            gg = max(0, min(255, gb - n // 5))
            bbv = max(0, min(255, bbv_b + (x % 7) // 3 - 2))
            pix[y][x] = (rr, gg, bbv)


    # =========================================================
    # SUNBEAM — criterion 3: "sun still shining on the other half"
    # Warm rays breaking through storm clouds on the left side,
    # illuminating items that are not yet wet.
    # =========================================================
    for s_y in range(int(H * 0.12), int(H * 0.78)):
        for sx in range(W):
            ray_t = max(0, min(1, 1.0 - abs(sx - W * 0.18) / (W * 0.25 + 1))) if sx < W * 0.45 else 0
            if ray_t > 0.08:
                sky_blue_part = int(s_y > H * 0.3)
                rr_ = pix[s_y][sx][0] + int(68 * ray_t * (0.6 if sky_blue_part else 0.2))
                gg_ = pix[s_y][sx][1] + int(60 * ray_t * (0.75 if sky_blue_part else 0.3))
                bb_ = max(0, pix[s_y][sx][2] - int(18 * ray_t))
                pix[s_y][sx] = (min(255, rr_), min(255, gg_), max(0, bb_))

    # =========================================================
    # 2. CLOUDS on right half (storm) — extend left for dramatic gradient
    # =========================================================
    for c in range(18):
        cx = int(W * 0.35 + (c % 6) * 90 + (c // 3) * 42)   # shifted -75
        cy = 72 + (c * 47) % 280
        cr = 115 + (c * 53) % 78
        for dy in range(-cr, cr + 1, 4):
            rx_d = int((cr ** 2 - dy * dy) ** 0.5) // 3
            depth = abs(dy) / max(cr, 1)
            dn_ = L(22, 48, depth)
            for dx in range(-rx_d, rx_d + 1):
                put(cx + dx, cy + dy, (26 + dn_, 33 + dn_, 56 + dn_))

    # =========================================================
    # 3. GRASS — bottom part, dark wet patches (rain landed)
    # =========================================================
    gs = int(H * 0.82)
    for y in range(gs, H):
        gt = (y - gs) / max(H - gs, 1)
        for x in range(W):
            st = max(0, min(1, 1.0 - abs(x - W // 2) / (W * 0.5 + 1)))
            gr = L(55, 38, gt) + int(40 * st)
            br_ = L(30, 24, gt) + int(22 * st)
            wp = ((x // 43 + y // 21) % 6) - 3
            put(x, y, (br_ + wp, max(0, min(255, gr)), br_))

    # =========================================================
    # 4. HOUSE — wall + door frame + opening (left side)
    # =========================================================
    wall_c = (182, 178, 170); door_c = (60, 38, 26)
    for y in range(int(H * 0.28), int(H * 0.9)):
        for x in range(22, 215):
            put(x, y, wall_c)

    # Door opening
    for y in range(int(H * 0.34), int(H * 0.78)):
        for x in range(126, 174):
            put(x, y, door_c)
    # Frame (cream border)
    fr = (240, 235, 225)
    for y in range(int(H * 0.34), int(H * 0.78)):
        put(125, y, fr); put(175, y, fr)
    for x in range(123, 176):
        put(x, int(H * 0.34 - 1), fr)
    # Sill
    s_c = (140, 134, 128)
    for x in range(122, 175):
        put(x, int(H * 0.78), s_c); put(x, int(H * 0.78) + 1, s_c)

    # =========================================================
    # 5. CLOTHESLINE (horizontal across middle)
    # =========================================================
    cl_y = int(H * 0.30)
    for x in range(40, W - 36):
        put(x, cl_y, (176, 167, 156))
        put(x, cl_y + 1, (161, 153, 142))
    # Poles
    pl = (118, 108, 88)
    for y in range(cl_y - 44, cl_y + 44):
        put(44, y, pl); put(W - 44, y, pl)

    # =========================================================
    # LAUNDRY — bright white items (left), wet dark ones (right)
    # =========================================================
    def hang_from(sx, height, rm, gm, bm, width=36):
        ey = cl_y + height
        for yy in range(cl_y - 1, ey + 2):
            tt = (yy - cl_y) / max(height + 1, 1)
            if tt < 0.15:
                ww = int(5 + tt * width * 4)
            elif tt > 0.82:
                ww = int(width * 1.1 + (tt - 0.82) * width * 2.7)
            else:
                ww = width
            lx = sx - ww // 2
            for dpx in range(ww):
                xp_ = lx + 1 + dpx
                shade = int(-dpx * 0.3)
                put(xp_, yy, (max(0,min(255,rm+shade)), max(0,min(255,gm+shade)),
                              max(0,min(255,bm+shade))))

    hang_from(128, 94, 253, 251, 245, 34)     # white shirt (gleaming! brighter)
    hang_from(178, 86, 250, 246, 238, 30)     # light tee
    hang_from(222, 104, 252, 250, 244, 35)    # button-down brighter

    # Striped towel center-right
    s_lx = int(W / 2 + 40) - 18
    for yy in range(cl_y - 1, cl_y + 86):
        strip = yy % 9 < 3
        ww2 = 30 if yy <= cl_y + 72 else int(30 + (yy - cl_y - 72) * 0.35)
        for dpx in range(ww2):
            xp_ = s_lx - ww2 // 2 + dpx + 1
            put(xp_, yy, (244, 240, 232) if strip else (178, 60, 38))

    # Right items: ONE visibly wet (key joke element) + others still bright
    hang_from(int(W * 0.55), 92, 42, 50, 76, 44)   # dark wet towel! (darker)
    hang_from(int(W * 0.68), 80, 218, 190, 58, 26)  # yellow towel (still bright)
    hang_from(int(W * 0.78), 94, 46, 72, 130, 28)   # blue jeans
    hang_from(int(W * 0.88), 86, 56, 82, 142, 26)   # lighter jeans

    # =========================================================
    # KEY VISUAL STORYTELLING: First raindrops mid-air near wet towel
    # The joke: wet towel on line + drops hovering above it = "just started!"
    # =========================================================

    def drop_at(xp, yp, radius=3, alpha=0.7):
        """Small water-blue drop at (*xp*,*yp*)."""
        r2 = radius * radius
        for dy in range(-radius - 1, radius + 1):
            dx_max = int((r2 - dy * dy) ** 0.5) // 2 if abs(dy) < radius else 0
            alpha_fade = max(0.3, 1.0 - abs(dx_max) / max(radius, 1))
            fa_ = alpha * alpha_fade
            for dpx in range(-dx_max, dx_max + 1):
                r_, g_, b_ = int(205 * fa_), int(225 * fa_), int(248 * fa_)
                put(int(xp) + dpx, int(yp), (r_, g_, b_))
        # Specular highlight — upper-right crescent for thumbnail readability
        if radius >= 5:
            for spx in range(1, max(0, radius - 1)):
                for spy in range(-max(1, radius // 3), 0):
                    if spx * spx + spy * spy < (radius * 0.5) ** 2:
                        put(int(xp) + spx + 1, int(yp) + spy - 1, (255, 255, 253))

    def streak(x0, y0, x1, y1, alpha=0.4):
        """Thin rain streak from (x0,y0) to (x1,y1)."""
        steps = max(6, abs(x1 - x0) if abs(x1 - x0) > abs(y1 - y0) else abs(y1 - y0))
        for i in range(steps):
            t_ = i / steps
            xp_, yp_ = int(x0 + (x1 - x0) * t_), int(y0 + (y1 - y0) * t_)
            ap_ = alpha * (1.0 - abs(t_ - 0.5) * 1.2)
            c = tuple(int(210 * max(ap_ * 0.6, 0.1)) for _ in range(3))
            put(xp_, yp_, c); put(xp_ + 1, yp_, c)

    # The KEY drops: first few raindrops hovering just above the wet towel
    # This is the visual punchline — wet item on line + drops about to land
    # Enhanced key drop: bigger radius + higher alpha for focal point (criterion 4)
    key_drop = (int(W * 0.53), cl_y + 62, 7, 0.95)       # big drop right above wet towel (sharper)
    key_drops = [key_drop]                                     # primary joke element

    # Additional drops scattered across scene (early — few total)
    scattered = [
        (int(W * 0.53), cl_y + 58, 3, 0.70),    # second above big one
        (int(W * 0.57), cl_y + 22, 2, 0.55),     # higher up still
        (W - 195, cl_y + 30, 2, 0.45),           # right side
        (W - 370, cl_y + 82, 3, 0.75),            # left of towel area
        (160, cl_y + 90, 2, 0.50),                 # further left — still dry zone
        (W // 2 - 80, cl_y + 55, 2, 0.40),      # center-left scattered
    ]

    # Streaks: thin rain coming down (top-left bias)
    streak_list = [
        (460, cl_y - 7, 453, cl_y + 14, 0.35),
        (W // 2 + 90, cl_y - 5, W // 2 + 86, cl_y + 10, 0.30),
        (int(W * 0.75), cl_y - 4, int(W * 0.74), cl_y + 12, 0.25),
    ]

    for xp_, yp_, rsz, alp in key_drops:
        drop_at(xp_, yp_, rsz, alp)
    for xp_, yp_, rsz, alp in scattered:
        drop_at(xp_, yp_, rsz, alp)
    for sx, sy, ex, ey, al in streak_list:
        streak(sx, sy, ex, ey, al)

    # =========================================================
    # FIGURE at doorway — person stepping out seeing first drops
    # Simple silhouette to convey drama / disbelief gesture
    # =========================================================
    # Arm reaching up toward sky (right arm)
    ax = int(W * 0.12); ay = cl_y + 65
    for dy_ in range(-44, -7):
        xp_ = int(ax + abs(dy_) * 0.18)
        put(xp_, ay + dy_, (190, 155, 130))

    # Body silhouette (dark figure in door opening)
    body_c = (45, 38, 65)
    for y_ in range(int(H * 0.48), int(H * 0.72)):
        w_hl = 5 + max(0, min(4, abs(y_ - int(H*0.6))))
        put(130, y_, body_c)
        put(130+w_hl, y_, body_c)
    # Left arm (resting on door frame)
    for dy_ in range(-30, 15):
        put(122, int(H*0.48)+dy_, (185, 150, 128))

    # Right arm raised — "are you kidding me?" gesture over eyes looking at sky
    rx = 130 + 15; ary = int(H * 0.46)
    for dy_ in range(-18, -2):
        xp_ = int(rx + (dy_) * (-0.5))
        put(xp_, ary + dy_, (190, 155, 130))
        put(xp_ + 1, ary + dy_, (175, 140, 120))

    # Overturned laundry basket on ground — "dropped it and ran" concrete detail
    bk_y = int(H * 0.93)
    for by_ in range(bk_y - 8, bk_y + 6):
        w_bt = max(1, 22 - abs(by_ - bk_y))
        for bx in range(-w_bt // 2, w_bt // 2 + 1):
            put(305 + bx, by_, (168, 140, 95))
    # Basket rim (top) — tilted open
    for bx_ in range(-13, 14):
        put(305 + bx_, bk_y - 7, (175, 148, 100))
    # Clothes sticking out of basket
    put(298, bk_y - 10, (236, 238, 246))
    put(300, bk_y - 11, (240, 242, 250))
    put(296, bk_y - 9, (232, 80, 55))

    # =========================================================
    # DEBUG — inspect pixels before output (remove after testing)
    # =========================================================
    _dbg = open("/tmp/pix_check.txt","w")
    def d(y,xs,t):
        for x in xs: _dbg.write(f"{t}> pix[{y}][{x}]={pix[y][x]}\n")
    cl_x=int(W/2); drop_y=cl_y+62; tv_b=cl_y+92
    d(cl_y,[128],"DRY_SHIRT_TOP")
    d(tv_b,[540,550,563,575,590],"WET_TOWEL_YBOTTOM")
    for _xi in [int(W/2)-20,int(W/2)+20]: d(cl_y+80,[_xi],"STRIP_X")
    d(cl_y+90,{cl_x-60,cl_x-30,cl_x,cl_x+30,cl_x+60},"SKY_MID")
    d(int(H*0.93)-8,{300,305,310},"BASKET")
    _dbg.close()

    out = "/output/entry.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    import struct as S, zlib as Z
    raw_rows = []
    for y in range(H):
        row_ = bytearray([0])  # no filter
        for x in range(W):
            r_, g_, b_ = pix[y][x]
            row_ += S.pack("BBB", r_, g_, b_)
        raw_rows.append(row_)

    with open(out, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        ihdr = S.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        c_ = Z.compress(b"".join(raw_rows), 9)
        _chunk(f, b"IHDR", ihdr)
        _chunk(f, b"IDAT", c_)
        _chunk(f, b"IEND", b"")


main()
