"""Compare reviewed browser PNGs without modifying the baseline. Requires Pillow."""
import argparse
import hashlib
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops

CONTEXT = ('screen', 'state', 'browser', 'platform', 'environment', 'viewport', 'dpr', 'theme', 'locale', 'seed')
MAX_PIXELS = 20_000_000


def load_packet(path):
    path = Path(path).resolve(strict=True)
    data = json.loads(path.read_text(encoding='utf-8'))
    if data['version'] != 1 or not isinstance(data['revision'], str) or not data['revision'].strip():
        raise ValueError('Invalid version or revision')
    context = data['context']
    if set(context) != set(CONTEXT):
        raise ValueError('Incomplete capture context')
    for key in set(CONTEXT) - {'viewport', 'dpr'}:
        if not isinstance(context[key], str) or not context[key].strip():
            raise ValueError('Empty capture context: ' + key)
    size = context['viewport']
    if not isinstance(size, list) or len(size) != 2 or any(type(v) is not int or v <= 0 for v in size):
        raise ValueError('Invalid viewport')
    if type(context['dpr']) not in (int, float) or not 0 < context['dpr'] <= 4:
        raise ValueError('Invalid DPR')
    expected = tuple(v * context['dpr'] for v in size)
    if any(v != int(v) for v in expected) or expected[0] * expected[1] > MAX_PIXELS:
        raise ValueError('Unsupported capture dimensions')
    ref = data['image']
    name = ref['path']
    if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9._/-]+\.png', name) or any(part in ('', '.', '..') for part in name.split('/')):
        raise ValueError('Invalid PNG reference path')
    image_path = (path.parent / name).resolve(strict=True)
    if not image_path.is_relative_to(path.parent) or not image_path.is_file():
        raise ValueError('Reference outside packet')
    if image_path.stat().st_size > 50_000_000:
        raise ValueError('PNG exceeds size limit')
    raw = image_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ref['sha256']:
        raise ValueError('PNG hash mismatch')
    with Image.open(io.BytesIO(raw)) as image:
        if image.format != 'PNG' or getattr(image, 'n_frames', 1) != 1 or image.size != expected:
            raise ValueError('PNG dimensions or format do not match capture context')
        return data, image.convert('RGBA')


def compare(baseline, actual, diff=None):
    base, before = load_packet(baseline)
    candidate, after = load_packet(actual)
    approval = base['approval']
    if approval['status'] != 'approved' or approval['revision'] != base['revision'] or approval['sha256'] != base['image']['sha256'] or not isinstance(approval['by'], str) or not approval['by'].strip():
        raise ValueError('Baseline is not approved for this revision and hash')
    if base['context'] != candidate['context']:
        raise ValueError('Capture context mismatch; use the same environment and state')
    limit = base['maxChangedPixels']
    tolerance = base['channelTolerance']
    total = before.width * before.height
    if type(limit) is not int or not 0 <= limit < total or type(tolerance) is not int or not 0 <= tolerance <= 254:
        raise ValueError('Invalid approved comparison thresholds')
    delta = ImageChops.difference(before, after)
    channels = delta.split()
    maximum = channels[0]
    for channel in channels[1:]:
        maximum = ImageChops.lighter(maximum, channel)
    mask = maximum.point([255 if value > tolerance else 0 for value in range(256)])
    changed = mask.histogram()[255]
    if diff is not None and changed > limit:
        marked = Image.composite(Image.new('RGB', before.size, '#ff0050'), after.convert('RGB'), mask)
        with Path(diff).open('xb') as stream:
            marked.save(stream, format='PNG')
    return {'status': 'pass' if changed <= limit else 'fail', 'changedPixels': changed, 'totalPixels': total, 'maxChangedPixels': limit, 'channelTolerance': tolerance, 'baselineRevision': base['revision'], 'actualRevision': candidate['revision']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline')
    parser.add_argument('actual')
    parser.add_argument('--diff', help='New PNG path for failing comparison; never overwritten')
    args = parser.parse_args()
    try:
        result = compare(args.baseline, args.actual, args.diff)
    except (OSError, ValueError, KeyError, TypeError, Image.DecompressionBombError) as error:
        print(json.dumps({'status': 'blocked', 'reason': str(error)}))
        return 2
    print(json.dumps(result))
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    sys.exit(main())
