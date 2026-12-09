import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def create_cmru_vpn_icon(size=512):
    # High-resolution master icon
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = size * 0.05
    corner = size * 0.22
    
    # 1. Subtle drop shadow
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sbox = [pad + 4, pad + size * 0.04, size - pad - 4, size - pad + size * 0.04]
    sdraw.rounded_rectangle(sbox, radius=corner, fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(size * 0.04))
    img.alpha_composite(shadow)

    # 2. Main squircle background with vertical gradient
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg_draw = ImageDraw.Draw(bg)
    bbox = [pad, pad, size - pad, size - pad]
    
    # Create gradient mask
    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle(bbox, radius=corner, fill=255)
    
    # Gradient colors: Deep Royal Blue (#1e3a8a) to Vibrant Blue (#2563eb)
    for y in range(int(pad), int(size - pad)):
        ratio = (y - pad) / (size - 2 * pad)
        r = int(30 * (1 - ratio) + 37 * ratio)
        g = int(58 * (1 - ratio) + 99 * ratio)
        b = int(138 * (1 - ratio) + 235 * ratio)
        bg_draw.line([(pad, y), (size - pad, y)], fill=(r, g, b, 255))
    
    # Apply mask
    bg.putalpha(mask)
    img.alpha_composite(bg)

    # Inner glow border
    bdraw = ImageDraw.Draw(img)
    bdraw.rounded_rectangle(bbox, radius=corner, outline=(96, 165, 250, 140), width=max(2, int(size * 0.015)))

    # 3. Shield shape
    # Center coords
    cx, cy = size / 2, size * 0.44
    sw = size * 0.28  # shield half width
    sh = size * 0.30  # shield half height
    
    shield_pts = [
        (cx - sw, cy - sh * 0.7),
        (cx, cy - sh),
        (cx + sw, cy - sh * 0.7),
        (cx + sw, cy + sh * 0.2),
        (cx, cy + sh),
        (cx - sw, cy + sh * 0.2),
    ]
    
    # Shield fill (Crisp white/silver gradient)
    bdraw.polygon(shield_pts, fill=(248, 250, 252, 245), outline=(226, 232, 240, 255))
    
    # Inner shield accent (Emerald / Cyan glow line)
    inner_sw = sw * 0.85
    inner_sh = sh * 0.85
    inner_pts = [
        (cx - inner_sw, cy - inner_sh * 0.7),
        (cx, cy - inner_sh),
        (cx + inner_sw, cy - inner_sh * 0.7),
        (cx + inner_sw, cy + inner_sh * 0.2),
        (cx, cy + inner_sh),
        (cx - inner_sw, cy + inner_sh * 0.2),
    ]
    bdraw.polygon(inner_pts, fill=(238, 242, 255, 255))

    # Padlock icon inside shield
    lock_cx, lock_cy = cx, cy - size * 0.02
    lock_w, lock_h = size * 0.12, size * 0.11
    shackle_r = size * 0.05
    
    # Shackle (arc)
    shackle_bbox = [
        lock_cx - shackle_r,
        lock_cy - lock_h / 2 - shackle_r * 1.5,
        lock_cx + shackle_r,
        lock_cy - lock_h / 2 + shackle_r * 0.5
    ]
    bdraw.arc(shackle_bbox, start=180, end=0, fill=(30, 58, 138, 255), width=max(2, int(size * 0.022)))
    
    # Lock body
    l_box = [
        lock_cx - lock_w / 2,
        lock_cy - lock_h / 2,
        lock_cx + lock_w / 2,
        lock_cy + lock_h / 2
    ]
    bdraw.rounded_rectangle(l_box, radius=int(size * 0.02), fill=(37, 99, 235, 255), outline=(29, 78, 216, 255))
    
    # Keyhole
    bdraw.ellipse([lock_cx - size * 0.012, lock_cy - size * 0.02, lock_cx + size * 0.012, lock_cy + size * 0.005], fill=(255, 255, 255, 255))
    bdraw.polygon([
        (lock_cx - size * 0.008, lock_cy),
        (lock_cx + size * 0.008, lock_cy),
        (lock_cx + size * 0.012, lock_cy + size * 0.025),
        (lock_cx - size * 0.012, lock_cy + size * 0.025),
    ], fill=(255, 255, 255, 255))

    # 4. "CMRU" Monogram badge at bottom
    text_cy = size * 0.77
    badge_w, badge_h = size * 0.46, size * 0.12
    badge_box = [cx - badge_w / 2, text_cy - badge_h / 2, cx + badge_w / 2, text_cy + badge_h / 2]
    bdraw.rounded_rectangle(badge_box, radius=int(badge_h * 0.4), fill=(15, 23, 42, 230), outline=(56, 189, 248, 200), width=max(1, int(size * 0.008)))
    
    # Simple clean text drawing with fallback
    # Draw "CMRU" lettering
    font_size = int(size * 0.075)
    font = None
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except:
        try:
            font = ImageFont.truetype("segoeui.ttf", font_size)
        except:
            font = ImageFont.load_default()

    label = "CMRU VPN"
    if font:
        bbox = bdraw.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        bdraw.text((cx - tw / 2, text_cy - th / 2 - size * 0.008), label, fill=(255, 255, 255, 255), font=font)

    return img

def main():
    base_dir = r"d:\laragon\www\vpn\cmru-vpn-client"
    src_dir = os.path.join(base_dir, "src")
    res_dir = os.path.join(src_dir, "Resources")
    nsis_img_dir = os.path.join(base_dir, "nsis", "images")
    
    os.makedirs(res_dir, exist_ok=True)
    os.makedirs(nsis_img_dir, exist_ok=True)
    
    print("1. Generating master CMRU VPN 512x512 icon...")
    master = create_cmru_vpn_icon(512)
    
    # Save PNG master
    master_png_path = os.path.join(res_dir, "cmru-vpn-logo.png")
    master.save(master_png_path, "PNG")
    print(f"Saved: {master_png_path}")
    
    # Save mono_lock.png (used in About dialog & macOS bundle)
    lock_300 = master.resize((300, 300), Image.Resampling.LANCZOS)
    lock_300.save(os.path.join(res_dir, "mono_lock.png"), "PNG")
    print(f"Saved: {os.path.join(res_dir, 'mono_lock.png')}")

    # Save Windows multi-res .ico
    ico_path = os.path.join(src_dir, "openconnect-gui.ico")
    icon_sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (24, 24), (16, 16)]
    master.save(ico_path, format="ICO", sizes=icon_sizes)
    print(f"Saved Windows ICO: {ico_path} with sizes {icon_sizes}")
    
    # Also save cmru-vpn.ico for future or direct references
    master.save(os.path.join(src_dir, "cmru-vpn.ico"), format="ICO", sizes=icon_sizes)

    # Save macOS .icns
    icns_path = os.path.join(res_dir, "mono_lock.icns")
    master.save(icns_path, format="ICNS")
    print(f"Saved macOS ICNS: {icns_path}")
    
    # Also save cmru-vpn.icns
    master.save(os.path.join(res_dir, "cmru-vpn.icns"), format="ICNS")

    # 4. Generate NSIS installer bitmaps
    print("2. Generating NSIS Installer bitmaps...")
    # header-openconnect.bmp: 150x57
    header_w, header_h = 150, 57
    hdr = Image.new("RGB", (header_w, header_h), (255, 255, 255))
    h_draw = ImageDraw.Draw(hdr)
    # Right-aligned icon thumbnail
    thumb_size = 46
    thumb = master.resize((thumb_size, thumb_size), Image.Resampling.LANCZOS)
    hdr.paste(thumb, (header_w - thumb_size - 6, (header_h - thumb_size) // 2), thumb)
    # Header separator line
    h_draw.line([(0, header_h - 1), (header_w, header_h - 1)], fill=(226, 232, 240))
    hdr_path = os.path.join(nsis_img_dir, "header-openconnect.bmp")
    hdr.save(hdr_path, "BMP")
    print(f"Saved: {hdr_path} ({header_w}x{header_h})")

    # install-openconnect.bmp: 164x314 (Vertical wizard sidebar)
    side_w, side_h = 164, 314
    side = Image.new("RGB", (side_w, side_h), (30, 58, 138))
    s_draw = ImageDraw.Draw(side)
    # Vertical gradient
    for y in range(side_h):
        ratio = y / side_h
        r = int(24 * (1 - ratio) + 37 * ratio)
        g = int(45 * (1 - ratio) + 99 * ratio)
        b = int(115 * (1 - ratio) + 235 * ratio)
        s_draw.line([(0, y), (side_w, y)], fill=(r, g, b))
    
    # Large centered logo on upper third
    side_logo_sz = 96
    side_logo = master.resize((side_logo_sz, side_logo_sz), Image.Resampling.LANCZOS)
    side.paste(side_logo, ((side_w - side_logo_sz) // 2, 40), side_logo)
    
    # Text branding
    font_s = None
    try:
        font_s = ImageFont.truetype("arialbd.ttf", 14)
        font_sub = ImageFont.truetype("arial.ttf", 10)
    except:
        font_s = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    if font_s:
        # Title
        t_box = s_draw.textbbox((0, 0), "CMRU VPN", font=font_s)
        tw = t_box[2] - t_box[0]
        s_draw.text(((side_w - tw) // 2, 150), "CMRU VPN", fill=(255, 255, 255), font=font_s)
        
        # Subtitle
        sub_text = "Secure Access"
        sub_box = s_draw.textbbox((0, 0), sub_text, font=font_sub)
        sub_w = sub_box[2] - sub_box[0]
        s_draw.text(((side_w - sub_w) // 2, 172), sub_text, fill=(191, 219, 254), font=font_sub)
        
        univ_text = "Chiang Mai Rajabhat Univ."
        u_box = s_draw.textbbox((0, 0), univ_text, font=font_sub)
        u_w = u_box[2] - u_box[0]
        s_draw.text(((side_w - u_w) // 2, side_h - 30), univ_text, fill=(147, 197, 253), font=font_sub)

    side_path = os.path.join(nsis_img_dir, "install-openconnect.bmp")
    side.save(side_path, "BMP")
    print(f"Saved: {side_path} ({side_w}x{side_h})")

    print("\nAll CMRU visual identity assets successfully generated and deployed!")

if __name__ == "__main__":
    main()
