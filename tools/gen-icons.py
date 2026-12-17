#!/usr/bin/env python3
"""Regenerates the Sallefny app icons and splash screens from the brand sheet crops.

Reads ../public/img/brand/mark.png and word-ar.png (or ../../public/img/brand when
this script sits inside mobile/tools), and writes:
  - Android launcher icons (all densities) + adaptive foreground + brand-yellow splash
  - iOS AppIcon (1024) and the 2732 square splash
  - the PWA icons (192, 512, maskable, apple-touch 180)

Usage:  python3 tools/gen-icons.py      (from mobile/)
        python3 tools/gen-icons.py      (from the archive root, with mobile/ present)
"""
import glob
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MOBILE = os.path.dirname(HERE)
ROOT = os.path.dirname(MOBILE)

BRAND = None
for cand in (os.path.join(ROOT, 'public', 'img', 'brand'), os.path.join(MOBILE, '..', 'public', 'img', 'brand')):
    if os.path.isdir(cand):
        BRAND = cand
        break
if BRAND is None:
    raise SystemExit('brand assets not found (public/img/brand)')

YELLOW = (254, 231, 93, 255)
mark = Image.open(os.path.join(BRAND, 'mark.png')).convert('RGBA')
word = Image.open(os.path.join(BRAND, 'word-ar.png')).convert('RGBA')


def fit(im, box):
    w, h = im.size
    s = min(box[0] / w, box[1] / h)
    return im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)


def lockup(w, h, frac=0.42, gap=0.06):
    c = Image.new('RGBA', (w, h), YELLOW)
    inner = int(min(w, h) * frac)
    m = fit(mark, (inner, int(inner * 0.95)))
    wd = fit(word, (inner, int(inner * 0.30)))
    total = m.size[1] + int(h * gap * 0.5) + wd.size[1]
    y = (h - total) // 2
    c.alpha_composite(m, ((w - m.size[0]) // 2, y))
    y += m.size[1] + int(h * gap * 0.5)
    c.alpha_composite(wd, ((w - wd.size[0]) // 2, y))
    return c


# Android launcher icons
RES = os.path.join(MOBILE, 'android', 'app', 'src', 'main', 'res')
for dens, size in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
    c = Image.new('RGBA', (size, size), YELLOW)
    m = fit(mark, (int(size * 0.74), int(size * 0.74)))
    c.alpha_composite(m, ((size - m.size[0]) // 2, (size - m.size[1]) // 2))
    c.convert('RGB').save(os.path.join(RES, 'mipmap-' + dens, 'ic_launcher.png'))
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    r = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    r.paste(c, (0, 0), mask)
    r.save(os.path.join(RES, 'mipmap-' + dens, 'ic_launcher_round.png'))
    fg_size = int(size * 2.25)
    fg = Image.new('RGBA', (fg_size, fg_size), (0, 0, 0, 0))
    m = fit(mark, (int(fg_size * 0.52), int(fg_size * 0.52)))
    fg.alpha_composite(m, ((fg_size - m.size[0]) // 2, (fg_size - m.size[1]) // 2))
    fg.save(os.path.join(RES, 'mipmap-' + dens, 'ic_launcher_foreground.png'))

# Android splash (brand yellow, mascot + wordmark centred)
for f in sorted(glob.glob(os.path.join(RES, 'drawable*', 'splash.png'))):
    w, h = Image.open(f).size
    lockup(w, h, frac=0.34).convert('RGB').save(f)

# iOS icon + splash
ios_assets = os.path.join(MOBILE, 'ios', 'App', 'App', 'Assets.xcassets')
lockup(1024, 1024, frac=0.52).convert('RGB').save(
    os.path.join(ios_assets, 'AppIcon.appiconset', 'AppIcon-512@2x.png'))
for f in glob.glob(os.path.join(ios_assets, 'Splash.imageset', '*.png')):
    lockup(2732, 2732, frac=0.30).convert('RGB').save(f)

# PWA icons
pwa = os.path.join(MOBILE, 'pwa')


def pwa_icon(size, frac, maskable=False):
    c = Image.new('RGBA', (size, size), YELLOW)
    inner = int(size * (frac * 0.72 if maskable else frac))
    m = fit(mark, (inner, inner))
    c.alpha_composite(m, ((size - m.size[0]) // 2, (size - m.size[1]) // 2))
    return c.convert('RGB')


if os.path.isdir(pwa):
    pwa_icon(192, 0.76).save(os.path.join(pwa, 'icon-192.png'))
    pwa_icon(512, 0.76).save(os.path.join(pwa, 'icon-512.png'))
    pwa_icon(512, 0.76, True).save(os.path.join(pwa, 'icon-512-maskable.png'))
    pwa_icon(180, 0.76).save(os.path.join(pwa, 'apple-touch-icon-180.png'))

print('icons and splash regenerated from', BRAND)
