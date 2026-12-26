# -*- coding: utf-8 -*-
"""生成种子占位图片（封面 / 头像）。首次启动 seed 时若缺少会调用本模块。"""
import os

STATIC_SEED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'seed')

COVER_COLORS = [
    ('#4caf50', '#1b5e20'),
    ('#66bb6a', '#2e7d32'),
    ('#8bc34a', '#33691e'),
    ('#ffb300', '#e65100'),
    ('#29b6f6', '#01579b'),
    ('#ff7043', '#bf360c'),
    ('#7e57c2', '#311b92'),
    ('#26a69a', '#004d40'),
]

AVATAR_COLORS = ['#4caf50', '#26a69a', '#29b6f6', '#ffb300', '#ff7043', '#7e57c2', '#ef5350', '#66bb6a']


def _font(size):
    candidates = [
        r'C:\Windows\Fonts\msyh.ttc',
        r'C:\Windows\Fonts\msyhbd.ttc',
        r'C:\Windows\Fonts\simhei.ttf',
        '/System/Library/Fonts/PingFang.ttc',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    ]
    from PIL import ImageFont
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def generate_covers(count=8):
    from PIL import Image, ImageDraw
    os.makedirs(STATIC_SEED_DIR, exist_ok=True)
    for i in range(count):
        c1, c2 = COVER_COLORS[i % len(COVER_COLORS)]
        w, h = 640, 360
        img = Image.new('RGB', (w, h))
        top, bottom = _hex_to_rgb(c1), _hex_to_rgb(c2)
        draw = ImageDraw.Draw(img)
        for y in range(h):
            ratio = y / h
            color = tuple(int(top[j] + (bottom[j] - top[j]) * ratio) for j in range(3))
            draw.line([(0, y), (w, y)], fill=color)
        # 圆与线条装饰
        draw.ellipse([w - 180, -80, w + 80, 180], outline=(255, 255, 255), width=6)
        draw.ellipse([-60, 240, 140, 380], outline=(255, 255, 255), width=4)
        draw.line([(0, h - 40), (w, h - 40)], fill=(255, 255, 255, 60), width=2)
        font = _font(28)
        draw.text((28, h - 56), f'智慧农业 · 封面 {i + 1}', fill=(255, 255, 255), font=font)
        img.save(os.path.join(STATIC_SEED_DIR, f'cover{i + 1}.png'))
    print(f'generated {count} covers -> {STATIC_SEED_DIR}')


def generate_avatars(count=8):
    from PIL import Image, ImageDraw
    os.makedirs(STATIC_SEED_DIR, exist_ok=True)
    for i in range(count):
        size = 200
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        color = _hex_to_rgb(AVATAR_COLORS[i % len(AVATAR_COLORS)])
        draw.ellipse([0, 0, size - 1, size - 1], fill=color)
        draw.ellipse([50, 30, 150, 130], fill=(255, 255, 255))
        draw.ellipse([40, 110, 160, 220], fill=(255, 255, 255))
        img.save(os.path.join(STATIC_SEED_DIR, f'avatar{i + 1}.png'))
    print(f'generated {count} avatars -> {STATIC_SEED_DIR}')


if __name__ == '__main__':
    generate_covers()
    generate_avatars()


