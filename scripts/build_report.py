#!/usr/bin/env python3
"""Validate a walkthrough manifest and bundle its screenshots into one offline report."""
import argparse
import base64
import hashlib
import html
import json
import re
import struct
import sys
from pathlib import Path

KINDS = ('original', 'evidence', 'reference', 'revision', 'proposal')
CHOICES = ('同意', '试试', '保留原样', '待确认')


def check(valid, message):
    if not valid:
        raise ValueError(message)


def strings(obj, keys, where):
    check(isinstance(obj, dict), f'{where} 应是对象')
    for key in keys.split():
        check(isinstance(obj.get(key), str) and obj[key].strip(), f'{where} 缺少文本 {key}')


def image_info(b):
    if b.startswith(b'\x89PNG\r\n\x1a\n') and b[12:16] == b'IHDR':
        return 'png', *struct.unpack('>II', b[16:24])
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        if b[12:16] == b'VP8X':
            return 'webp', *(int.from_bytes(b[x:x+3], 'little') + 1 for x in (24, 27))
        if b[12:16] == b'VP8L' and b[20] == 47:
            v = int.from_bytes(b[21:25], 'little')
            return 'webp', (v & 16383) + 1, ((v >> 14) & 16383) + 1
        if b[12:16] == b'VP8 ' and b[23:26] == b'\x9d\x01\x2a':
            return 'webp', *(v & 16383 for v in struct.unpack('<HH', b[26:30]))
    if b[:2] == b'\xff\xd8':
        pos = 2
        while pos < len(b) and b[pos] == 255:
            while b[pos] == 255:
                pos += 1
            marker = b[pos]
            pos += 1
            if marker in (218, 217):
                break
            if marker in (192, 193, 194, 195, 197, 198, 199, 201, 202, 203, 205, 206, 207):
                h, w = struct.unpack('>HH', b[pos+3:pos+7])
                return 'jpeg', w, h
            length = int.from_bytes(b[pos:pos+2], 'big')
            if length < 2:
                break
            pos += length
    raise ValueError('需要有效的 PNG、JPEG 或 WebP 图片')


def inside(box, bounds, where):
    check(isinstance(box, list) and len(box) == 4 and all(type(n) in (int, float) for n in box),
          f'{where} 应为 [x, y, 宽, 高]')
    x, y, w, h = box
    a, b, u, v = bounds
    check(x >= a and y >= b and w > 0 and h > 0 and x+w <= a+u and y+h <= b+v,
          f'{where} {box} 超出范围 {bounds}')


def prepare(src, dest):
    raw = json.loads(src.read_text(encoding='utf-8'))
    strings(raw, 'title version scope', '报告')
    accent = raw.get('accent', '#2c66f6')
    check(re.fullmatch(r'#[0-9a-fA-F]{6}', accent), 'accent 需要六位十六进制颜色')
    check(isinstance(raw.get('screens'), list) and raw['screens'], '请提供 screens 数组')
    check(isinstance(raw.get('findings'), list), '请提供 findings 数组')
    screens, images, ids = {}, {}, set()
    for scr in raw['screens']:
        strings(scr, 'id page state src', '截图')
        key = scr['id']
        check(re.fullmatch('[A-Za-z0-9_.-]+', key) and key not in screens, f'截图 id 无效或重复 {key}')
        path = (src.parent / scr.pop('src')).resolve()
        check(path != dest, '不可覆盖截图')
        data = path.read_bytes()
        try:
            fmt, width, height = image_info(data)
        except (IndexError, struct.error, ValueError) as error:
            raise ValueError(f'无法识别图片 {path.name}，请使用 PNG、JPEG 或 WebP') from error
        scale = scr.setdefault('scale', 1)
        check(type(scale) in (int, float) and 0 < scale < 100 and width and height, f'{key} 尺寸或倍率无效')
        check(scr.setdefault('kind', 'original') in KINDS, f'{key} kind 无效')
        digest = hashlib.sha256(data).hexdigest()
        if digest not in images:
            images[digest] = f'data:image/{fmt};base64,' + base64.b64encode(data).decode()
        scr.update(w=width, h=height, asset=digest)
        screens[key] = scr

    def panel(view, where):
        strings(view, 'screen', where)
        sc = screens.get(view['screen'])
        check(sc, f"{where} 找不到截图 {view['screen']}")
        full = [0, 0, sc['w'], sc['h']]
        crop = view.setdefault('crop', full)
        inside(crop, full, where+' crop')
        check('mark' not in view or 'marks' not in view, f'{where} 请使用 mark 或 marks 其中一项')
        if 'mark' in view:
            view['marks'] = [view.pop('mark')]
        check(isinstance(view.setdefault('marks', []), list), f'{where} marks 应为数组')
        for mark in view['marks']:
            inside(mark, crop, where+' mark')
        return sc['kind']

    for entry in raw['findings']:
        strings(entry, 'group label page title observation suggestion verify', '走查项')
        num = entry.get('id')
        check(type(num) is int and num > 0 and num not in ids, f'条目编号无效或重复 {num}')
        ids.add(num)
        where = f'第 {num} 项'
        panels = entry.get('panels')
        check(isinstance(panels, list) and 1 <= len(panels) <= 2, where+' 应包含一或两栏')
        check(entry.get('decision', '') in ('', *CHOICES), where+' 决定选项无效')
        check(isinstance(entry.get('note', ''), str), where+' 备注应为文本')
        related = entry.setdefault('related', [])
        check(isinstance(related, list) and all(k in screens for k in related), where+' 相关画面无效')
        kinds = []
        for p in panels:
            strings(p, 'title caption', where)
            kinds.append(panel(p, where))
            if p.get('alternatives'):
                strings(p, 'tab', where)
                for a in p['alternatives']:
                    strings(a, 'tab screen', where)
                    check(panel(a, where) == kinds[-1], where+' 同一栏切换需使用同类截图')
        check(any(k in ('original','evidence','revision') for k in kinds), where+' 缺少原屏、实测附图或修订稿证据')
    raw['choices'] = CHOICES
    raw['key'] = 'ui-review:' + hashlib.sha256(json.dumps(raw, sort_keys=True).encode()).hexdigest()[:24]
    raw['images'] = images
    return raw, accent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('-o', '--output', type=Path, required=True)
    args = parser.parse_args()
    dest = args.output.resolve()
    template = Path(__file__).resolve().parents[1] / 'assets' / 'report.html'
    check(dest.suffix.lower() in ('.html','.htm') and dest not in (args.manifest.resolve(), template), '请选择独立的 HTML 输出路径')
    data, accent = prepare(args.manifest.resolve(), dest)
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
    text = template.read_text(encoding='utf-8')
    check(text.count('__REPORT_DATA__') == 1, '报告模板缺少数据位置')
    text = text.replace('__ACCENT__', accent).replace('__TITLE__', html.escape(data['title']))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text.replace('__REPORT_DATA__', payload), encoding='utf-8')
    print(f"{dest}  ·  {len(data['findings'])} 项  ·  {len(data['screens'])} 张画面")


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, TypeError) as exc:
        sys.exit(f'生成失败　{exc}')
