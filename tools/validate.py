"""Checks a ccNC theme pack folder. Usage: python3 validate.py <pack-folder>  (prints problems; exit 1 on any error)"""
import json, os, re, struct, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ICONS = set(open(os.path.join(ROOT, 'icon-names.txt')).read().split())
COLOR = re.compile(r'^#([0-9a-fA-F]{6}|[0-9a-fA-F]{8})$')
errors, warnings = [], []

def err(m): errors.append(m)
def warn(m): warnings.append(m)

def jpeg_size(p):
    with open(p, 'rb') as f:
        if f.read(2) != b'\xff\xd8': return None
        while True:
            b = f.read(1)
            while b and b != b'\xff': b = f.read(1)
            while b == b'\xff': b = f.read(1)
            if not b: return None
            m = b[0]
            if m in (0xd8, 0x01) or 0xd0 <= m <= 0xd7: continue
            n = struct.unpack('>H', f.read(2))[0]
            if m in (0xc0, 0xc1, 0xc2, 0xc3):
                f.read(1); h, w = struct.unpack('>HH', f.read(4)); return w, h
            f.seek(n - 2, 1)

def png_size(p):
    with open(p, 'rb') as f:
        h = f.read(24)
    if h[:8] != b'\x89PNG\r\n\x1a\n': return None
    return struct.unpack('>II', h[16:24])

FONT_KEYS = ('regular', 'semibold', 'bold', 'numeric', 'numeric_semibold')
# Font licences that allow redistribution (SPDX names); anything else needs a person to read the licence.
FONT_LICENSES = ('OFL-1.1', 'OFL-1.0', 'Apache-2.0', 'MIT', 'CC0-1.0', 'Ubuntu-font-1.0', 'Bitstream-Vera')

def main(d):
    j = os.path.join(d, 'theme.json')
    if not os.path.isfile(j): err('theme.json missing'); return
    try: t = json.load(open(j, encoding='utf-8'))
    except Exception as e: err('theme.json is not valid JSON: %s' % e); return
    pid = t.get('id', '')
    if not re.match(r'^[a-z0-9][a-z0-9_-]{1,31}$', pid): err('id must be 2-32 chars of a-z 0-9 _ - (got %r)' % pid)
    for k in ('name', 'author', 'version'):
        if not isinstance(t.get(k), str) or not t[k].strip(): err('%s is required' % k)
    if t.get('version') and not re.match(r'^\d+(\.\d+)*$', t['version']): err('version must be dotted numbers, e.g. 1.0')
    if len(t.get('name', '')) > 32: err('name is longer than 32 characters')
    if len(t.get('author', '')) > 32: err('author is longer than 32 characters')
    gh = t.get('github')
    if gh is not None and not re.match(r'^[A-Za-z0-9-]{1,39}$', str(gh)): err('github must be your GitHub username (letters, numbers, -)')
    if len(t.get('description', '') or '') > 80: err('description is longer than 80 characters')
    brands = t.get('brands', [])
    if not isinstance(brands, list) or not set(brands) <= {'hyundai', 'kia'}: err('brands must be a list of "hyundai" / "kia"')
    c = t.get('colors', {})
    bg = c.get('background')
    if not (isinstance(bg, list) and len(bg) == 4): err('colors.background must be 4 colours')
    for k, v in c.items():
        for x in (v if isinstance(v, list) else [v]):
            if not isinstance(x, str) or not COLOR.match(x): err('colors.%s: %r is not #rrggbb / #aarrggbb' % (k, x))
    total = 0
    w = t.get('wallpaper')
    if w:
        p = os.path.join(d, w)
        if not os.path.isfile(p): err('wallpaper %s missing' % w)
        else:
            s = jpeg_size(p)
            if s != (1920, 720): err('wallpaper must be a 1920x720 JPEG (got %s)' % (s,))
            if os.path.getsize(p) > 2 * 1024 * 1024: err('wallpaper is over 2 MB')
            total += os.path.getsize(p)
    else:
        warn('no wallpaper: ccNC draws the colour gradient')
    ic = t.get('icons')
    if ic:
        p = os.path.join(d, ic)
        if not os.path.isdir(p): err('icons folder %s missing' % ic)
        else:
            for f in sorted(os.listdir(p)):
                fp = os.path.join(p, f)
                if f.startswith('.'): continue
                n = f[:-4] if f.endswith('.png') else None
                if n not in ICONS: err('icons/%s: not a ccNC icon name (see icon-names.txt)' % f); continue
                if png_size(fp) != (90, 90): err('icons/%s must be a 90x90 PNG' % f)
                if os.path.getsize(fp) > 200 * 1024: err('icons/%s is over 200 KB' % f)
                total += os.path.getsize(fp)
    for k in ('boot_video', 'shutdown_video'):
        v = t.get(k)
        if v:
            p = os.path.join(d, v)
            if not os.path.isfile(p) or not v.lower().endswith('.mp4'): err('%s %s missing or not .mp4' % (k, v))
            elif os.path.getsize(p) > 30 * 1024 * 1024: err('%s is over 30 MB' % k)
            else: total += os.path.getsize(p)
    f = t.get('font')
    if f is not None:
        if not isinstance(f, dict) or not f.get('regular'): err('font must be an object with at least "regular"')
        else:
            if not isinstance(f.get('name', ''), str) or len(f.get('name', '')) > 32: err('font.name must be text, max 32 characters')
            for k, v in f.items():
                if k in ('name', 'license', 'license_file'): continue
                if k not in FONT_KEYS: err('font.%s: not a font weight (%s)' % (k, ', '.join(FONT_KEYS))); continue
                if not isinstance(v, str) or not re.match(r'^fonts/[A-Za-z0-9_.-]{1,60}\.(ttf|otf)$', v):
                    err('font.%s must be fonts/<name>.ttf or .otf (got %r)' % (k, v)); continue
                p = os.path.join(d, v)
                if not os.path.isfile(p): err('font.%s: %s missing' % (k, v)); continue
                head = open(p, 'rb').read(4)
                if head not in (b'\x00\x01\x00\x00', b'OTTO', b'true'): err('font.%s: %s is not a TrueType/OpenType font' % (k, v))
                if os.path.getsize(p) > 4 * 1024 * 1024: err('font.%s is over 4 MB' % k)
                total += os.path.getsize(p)
            # A font keeps its own licence, and it has to allow sharing the font file: name it and include its text.
            lic, lf = f.get('license'), f.get('license_file')
            if not isinstance(lic, str) or not lic.strip() or len(lic) > 40:
                err('font.license is required: the font\'s licence, e.g. "OFL-1.1" (it must allow redistribution)')
            elif lic not in FONT_LICENSES:
                warn('font.license %r is not one of %s: a reviewer has to check that it allows redistribution' % (lic, ', '.join(FONT_LICENSES)))
            if not isinstance(lf, str) or not re.match(r'^fonts/[A-Za-z0-9_.-]{1,60}\.txt$', lf):
                err('font.license_file is required: the licence text as fonts/<name>.txt (got %r)' % (lf,))
            else:
                p = os.path.join(d, lf)
                if not os.path.isfile(p): err('font.license_file: %s missing' % lf)
                elif not 100 <= os.path.getsize(p) <= 200 * 1024: err('font.license_file: %s must be the full licence text (100 bytes to 200 KB)' % lf)
            for k in ('semibold', 'bold', 'numeric'):
                if k not in f: warn('font has no %s: ccNC uses %s instead' % (k, 'regular' if k == 'numeric' else 'the closest weight'))
            warn('custom font: owners are warned that fonts sized differently from ccNC\'s may make some screens look off; '
                 'keep letter height, width and line height close to ccNC\'s, and use tabular (same-width) digits for numeric')
    if total > 60 * 1024 * 1024: err('pack is over 60 MB')

if __name__ == '__main__':
    main(sys.argv[1])
    for w in warnings: print('warning:', w)
    for e in errors: print('ERROR:', e)
    print('OK' if not errors else '%d error(s)' % len(errors))
    sys.exit(1 if errors else 0)
