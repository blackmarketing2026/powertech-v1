#!/usr/bin/env python3
"""Download all images from FunnelCockpit."""
import urllib.request
import os
import ssl
import sys

IMG_DIR = os.path.join(os.path.dirname(__file__), "assets", "images")
os.makedirs(IMG_DIR, exist_ok=True)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

IMAGES = [
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/0004ec0908250d389af17dcb77e24016.jpg", "0004ec0908250d389af17dcb77e24016.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/26e35d343deafbe81cb974973ce96868.jpg", "26e35d343deafbe81cb974973ce96868.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/27b8c37068bee10fb394cfc5af6c5b32.png", "27b8c37068bee10fb394cfc5af6c5b32.png"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/4eb97bd5053369f8b94da178c7809653.jpg", "4eb97bd5053369f8b94da178c7809653.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/80654acca1336d2388bc2a811ca99d23.jpg", "80654acca1336d2388bc2a811ca99d23.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/823fafbb95e70e316d5bb878e3459022.jpg", "823fafbb95e70e316d5bb878e3459022.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/aeb56f137cfb8ccd343dfde4f7cd25fc.png", "aeb56f137cfb8ccd343dfde4f7cd25fc.png"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/c1d96e4d219f06626204ed0ba979e39e.png", "c1d96e4d219f06626204ed0ba979e39e.png"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/e214099c8eff20745fff469a23e09870.png", "e214099c8eff20745fff469a23e09870.png"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/e6e0ae0b19fa610c1a7d626ad4a80f60.jpg", "e6e0ae0b19fa610c1a7d626ad4a80f60.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/f0416ee980d4d1f5eb28da8c0efe5075.jpg", "f0416ee980d4d1f5eb28da8c0efe5075.jpg"),
    ("https://static.funnelcockpit.com/upload/RBQjxJBoixoW3jkEN/f1b139c2f4194178d48be9d24b5d78a2.jpg", "f1b139c2f4194178d48be9d24b5d78a2.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/03188d84ecff4a3b286be9c39a138d8b.jpg", "03188d84ecff4a3b286be9c39a138d8b.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/2850aa7d025fc7372aad32cd1186029d.jpg", "2850aa7d025fc7372aad32cd1186029d.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/28e5b7ae7f317e1fd8ca6a1ea90a9dc2.png", "28e5b7ae7f317e1fd8ca6a1ea90a9dc2.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/2afdc82158bb2cfffa76aee5a70883d7.png", "2afdc82158bb2cfffa76aee5a70883d7.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/34d41a7e0816342f1aa4d9d487ce4e1a.png", "34d41a7e0816342f1aa4d9d487ce4e1a.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/3971a8ec9b4a535a00800a094a57a8dc.png", "3971a8ec9b4a535a00800a094a57a8dc.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/5913ab21a9adb087269ae9d4346e41d6.jpg", "5913ab21a9adb087269ae9d4346e41d6.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/5a220579802528dbbb53e5ccef0f2aac.jpg", "5a220579802528dbbb53e5ccef0f2aac.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/7112b5d47f85d579e2fe2cff65a0ec48.png", "7112b5d47f85d579e2fe2cff65a0ec48.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/77bbdc07359e2eda0d8bbb4ccf39a531.png", "77bbdc07359e2eda0d8bbb4ccf39a531.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/82c99d0e1efeae1b7d22da2ec2d1c576.png", "82c99d0e1efeae1b7d22da2ec2d1c576.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/8e03ba5c94e29c20bd224e322329b706.jpg", "8e03ba5c94e29c20bd224e322329b706.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/bade28a741c8404b20c9a91725fc67ea.png", "bade28a741c8404b20c9a91725fc67ea.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/c4979f0c0119dc97f97bcc0cc263482e.png", "c4979f0c0119dc97f97bcc0cc263482e.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/d507ac69dac0e183e2fc59dcb7764aa5.png", "d507ac69dac0e183e2fc59dcb7764aa5.png"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/db85b8bf53bd42defb15061f6ffa94ef.jpg", "db85b8bf53bd42defb15061f6ffa94ef.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/f74a212fb712eed3fc58cc66745dbac4.jpg", "f74a212fb712eed3fc58cc66745dbac4.jpg"),
    ("https://static.funnelcockpit.com/upload/W24x7rz5CvMNAuZ9i/fb24955c4ecd5c0c1c567fa319a78b84.jpg", "fb24955c4ecd5c0c1c567fa319a78b84.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/03188d84ecff4a3b286be9c39a138d8b.jpg", "03188d84ecff4a3b286be9c39a138d8b.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/0cf0ae5e4026342522cbae4b5315bcaf.jpg", "0cf0ae5e4026342522cbae4b5315bcaf.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/2850aa7d025fc7372aad32cd1186029d.jpg", "2850aa7d025fc7372aad32cd1186029d.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/28e5b7ae7f317e1fd8ca6a1ea90a9dc2.png", "28e5b7ae7f317e1fd8ca6a1ea90a9dc2.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/2afdc82158bb2cfffa76aee5a70883d7.png", "2afdc82158bb2cfffa76aee5a70883d7.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/3278997195cfac928ae72eb2d67577f0.png", "3278997195cfac928ae72eb2d67577f0.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/34d41a7e0816342f1aa4d9d487ce4e1a.png", "34d41a7e0816342f1aa4d9d487ce4e1a.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/3971a8ec9b4a535a00800a094a57a8dc.png", "3971a8ec9b4a535a00800a094a57a8dc.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/5913ab21a9adb087269ae9d4346e41d6.jpg", "5913ab21a9adb087269ae9d4346e41d6.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/5a220579802528dbbb53e5ccef0f2aac.jpg", "5a220579802528dbbb53e5ccef0f2aac.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/5b22ff043cc634b8ed0995e8a727e8e1.png", "5b22ff043cc634b8ed0995e8a727e8e1.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/5c981a53efe4747bb2dc56fc15a7c5ec.jpg", "5c981a53efe4747bb2dc56fc15a7c5ec.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/6253edead37463000a2c3e770ec8e7dc.jpg", "6253edead37463000a2c3e770ec8e7dc.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/65360c7de9f68dbad68c3d9da2eded2a.png", "65360c7de9f68dbad68c3d9da2eded2a.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/6fbdac2fa47336540c30b26bbe95f2c7.jpg", "6fbdac2fa47336540c30b26bbe95f2c7.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/7112b5d47f85d579e2fe2cff65a0ec48.png", "7112b5d47f85d579e2fe2cff65a0ec48.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/77bbdc07359e2eda0d8bbb4ccf39a531.png", "77bbdc07359e2eda0d8bbb4ccf39a531.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/82c99d0e1efeae1b7d22da2ec2d1c576.png", "82c99d0e1efeae1b7d22da2ec2d1c576.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/8d73ff0471b988858ffa0c0839fada5c.png", "8d73ff0471b988858ffa0c0839fada5c.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/90086f0eaccb07a51423191c99d6c955.png", "90086f0eaccb07a51423191c99d6c955.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/901f7c4e0b2c1b16623ce9eb7e282bb8.png", "901f7c4e0b2c1b16623ce9eb7e282bb8.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/a3b7c682baf219526dbf34d2e2f8206f.png", "a3b7c682baf219526dbf34d2e2f8206f.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/afd6751920974ed8bdadc5beda23b8c1.png", "afd6751920974ed8bdadc5beda23b8c1.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/bade28a741c8404b20c9a91725fc67ea.png", "bade28a741c8404b20c9a91725fc67ea.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/c6522504ad628542150107ab557bcfe3.png", "c6522504ad628542150107ab557bcfe3.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/d09f01af890ade69ee1f44e8c7529bc4.png", "d09f01af890ade69ee1f44e8c7529bc4.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/d507ac69dac0e183e2fc59dcb7764aa5.png", "d507ac69dac0e183e2fc59dcb7764aa5.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/db85b8bf53bd42defb15061f6ffa94ef.jpg", "db85b8bf53bd42defb15061f6ffa94ef.jpg"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/f1046fd78fceeefddce44dedec769a8c.png", "f1046fd78fceeefddce44dedec769a8c.png"),
    ("https://static.funnelcockpit.com/upload/qx3aBBfigpLKdLMkb/fb24955c4ecd5c0c1c567fa319a78b84.jpg", "fb24955c4ecd5c0c1c567fa319a78b84.jpg"),
    ("https://www.powertech-performance.de/assets/img/logo.png", "logo.png"),
]

failed = []
for url, filename in IMAGES:
    dest = os.path.join(IMG_DIR, filename)
    if os.path.exists(dest):
        print(f"  Skip (exists): {filename}")
        continue
    try:
        print(f"  Downloading: {filename}...")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            data = resp.read()
        with open(dest, "wb") as out:
            out.write(data)
    except Exception as e:
        print(f"  FAILED: {filename} - {e}")
        failed.append((url, filename, str(e)))

fallback_logo = os.path.join(IMG_DIR, "28e5b7ae7f317e1fd8ca6a1ea90a9dc2.png")
logo_dest = os.path.join(IMG_DIR, "logo.png")
if not os.path.exists(logo_dest) and os.path.exists(fallback_logo):
    import shutil
    shutil.copy2(fallback_logo, logo_dest)
    print("  Created fallback: logo.png")
    failed = [item for item in failed if item[1] != "logo.png"]

if failed:
    print(f"\n{len(failed)} images failed to download:")
    for url, fn, err in failed:
        print(f"  {fn}: {err}")
    # Update the download list with failures
    with open(os.path.join(IMG_DIR, "image-download-list.md"), "a", encoding="utf-8") as f:
        f.write("\n## Failed Downloads\n\n")
        for url, fn, err in failed:
            f.write(f"- `{fn}`: {url} (Error: {err})\n")
else:
    print(f"\nAll {len(IMAGES)} images downloaded successfully!")
