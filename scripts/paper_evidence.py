"""Inspect a native PDF text layer and compile reviewed page-region facts."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory


def compact(text):
    return ' '.join(text.split())


def read_pdf(path, expected=None):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError as error:
        raise ValueError('region verification requires pypdf') from error
    original = path.read_bytes()
    digest = sha256(original).hexdigest()
    if expected is not None and expected != digest:
        raise ValueError(f'{path.name}: locked PDF has changed')
    try:
        reader = PdfReader(BytesIO(original), strict=True)
    except PdfReadError as error:
        raise ValueError(f'{path.name}: cannot open native PDF: {error}') from error
    if reader.is_encrypted:
        raise ValueError(f'{path.name}: encrypted PDF requires manual review')
    return reader, digest


def read_page(reader, number):
    if type(number) is not int or not 1 <= number <= len(reader.pages):
        raise ValueError('physical page outside source PDF')
    page = reader.pages[number - 1]
    if page.rotation % 360:
        raise ValueError('rotated page requires a separately reviewed source region')
    box = page.cropbox
    left, bottom, width, height = map(float, (box.left, box.bottom, box.width, box.height))
    if not all(math.isfinite(n) for n in (left, bottom, width, height)) or min(width, height) <= 0:
        raise ValueError('invalid PDF crop box')
    spans = []

    def collect(text, ctm, tm, font, size):
        label = compact(text)
        if not label:
            return
        x = tm[4] * ctm[0] + tm[5] * ctm[2] + ctm[4]
        y = tm[4] * ctm[1] + tm[5] * ctm[3] + ctm[5]
        spans.append({'text': label, 'anchor_xy': [(x - left) / width, 1 - (y - bottom) / height]})

    page.extract_text(visitor_text=collect)
    if not spans:
        raise ValueError('no extractable text on physical page; use manual review for scanned or image-only evidence')
    return {'physical_page': number, 'crop_box_points': [left, bottom, width, height], 'spans': spans}


def within(box, span):
    left, top, right, bottom = box
    x, y = span['anchor_xy']
    return left <= x <= right and top <= y <= bottom


def unique(items, label):
    if len(items) != 1:
        raise ValueError(f'{label} must match exactly one native text span inside the locked region (found {len(items)})')
    return items[0]


def crop_rectangle(box):
    if (not isinstance(box, list) or len(box) != 4
            or not all(type(n) in (int, float) and math.isfinite(n) and 0 <= n <= 1 for n in box)
            or box[0] >= box[2] or box[1] >= box[3]):
        raise ValueError('bbox must be finite [left, top, right, bottom] fractions in the PDF crop box')
    return box


def render_crop(reader, digest, number, box, output, dpi):
    from pypdf import PdfWriter
    from pypdf.generic import RectangleObject

    if not 1 <= number <= len(reader.pages):
        raise ValueError('physical page outside source PDF')
    original = reader.pages[number - 1]
    if original.rotation % 360:
        raise ValueError('rotated page requires a separately reviewed source crop')
    original_box = original.cropbox
    left, bottom, width, height = map(float, (original_box.left, original_box.bottom,
                                               original_box.width, original_box.height))
    x0, y0, x1, y1 = crop_rectangle(box)
    area = [left + x0 * width, bottom + (1 - y1) * height,
            left + x1 * width, bottom + (1 - y0) * height]
    converter = shutil.which('pdftoppm')
    if converter is None:
        raise ValueError('pdftoppm is required to extract a visible source crop')
    writer = PdfWriter()
    page = writer.add_page(original)
    page.cropbox = RectangleObject(area)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        source = Path(directory) / 'crop.pdf'
        preview = Path(directory) / 'figure'
        writer.write(source)
        result = subprocess.run([converter, '-png', '-singlefile', '-cropbox', '-r', str(dpi),
                                 str(source), str(preview)], capture_output=True, timeout=90)
        rendered = preview.with_suffix('.png')
        if result.returncode or not rendered.is_file():
            raise ValueError('source crop rendering failed: ' + result.stderr.decode('utf-8', errors='replace'))
        rendered.replace(output)
    return {'pdf_sha256': digest, 'physical_page': number, 'bbox': box, 'points': area,
            'dpi': dpi, 'image': str(output), 'image_sha256': sha256(output.read_bytes()).hexdigest()}


def compile_fact(key, item, page, digest):
    box = crop_rectangle(item['bbox'])
    spans = [span for span in page['spans'] if within(box, span)]
    heading = compact(item['anchor'])
    expected = compact(item['expected'])
    if not heading or not expected or ('field' in item) == ('exact_text' in item):
        raise ValueError(f'{key}: provide a native anchor, a reviewed value and exactly one of field or exact_text')
    anchor = unique([span for span in spans if span['text'] == heading], f'{key}: panel heading {heading!r}')
    if 'field' in item:
        field = compact(item['field'])
        if not field.endswith(':'):
            raise ValueError(f'{key}: field must end in a colon')
        prefix = f'{field} '
        selected = unique([span for span in spans if span['text'].startswith(prefix)], f'{key}: field {field!r}')
        value = selected['text'][len(prefix):]
        if value != expected:
            raise ValueError(f'{key}: locked region says {value!r}; the reviewed value is {expected!r}')
    else:
        exact_text = compact(item['exact_text'])
        selected = unique([span for span in spans if span['text'] == exact_text], f'{key}: text span {exact_text!r}')
        matches = list(re.finditer(r'(?<!\w)' + re.escape(expected) + r'(?!\w)', selected['text']))
        if len(matches) != 1:
            raise ValueError(f'{key}: reviewed value must appear once in the selected native span')
        value = matches[0].group()
    screen = selected['text']
    spoken = selected['text']
    for target, configured in (('screen', item.get('screen')), ('spoken', item.get('spoken'))):
        if configured is not None and (configured.count('{value}') != 1
                                        or re.search(r'[{}]', configured.replace('{value}', ''))
                                        or '\n' in configured or '\r' in configured):
            raise ValueError(f'{key}: {target} requires exactly one {{value}} in a single plain-text sentence')
    if 'screen' in item:
        screen = item['screen'].replace('{value}', value)
    if 'spoken' in item:
        spoken = item['spoken'].replace('{value}', value)
    figure = item['figure']
    figure_digest = item['figure_sha256']
    if not isinstance(figure, str) or not figure or not re.fullmatch(r'[a-f0-9]{64}', figure_digest):
        raise ValueError(f'{key}: provide the named source picture and its SHA-256')
    return {'source': item['source'], 'sha256': digest,
            'locator': f'Physical p. {page["physical_page"]}, {heading}, normalized crop region {box}',
            'statement': selected['text'],
            'region': {'bbox': box, 'physical_page': page['physical_page'],
                       'crop_box_points': page['crop_box_points'], 'anchor': anchor, 'field': selected},
            'value': value, 'screen': screen, 'spoken': spoken, 'figure': figure, 'figure_sha256': figure_digest}


def compile_contract(path, asset_directory):
    spec = json.loads(path.read_text(encoding='utf-8-sig'))
    if spec['version'] != 1 or not isinstance(spec['facts'], dict) or not spec['facts']:
        raise ValueError('provide a version 1 contract with one or more facts')
    facts, documents, pages = {}, {}, {}
    for key, item in spec['facts'].items():
        source = (asset_directory / item['source']).resolve()
        expected = item['source_sha256']
        if source.suffix.lower() != '.pdf' or not re.fullmatch(r'[a-f0-9]{64}', expected):
            raise ValueError(f'{key}: provide local PDF and its SHA-256')
        if source not in documents:
            documents[source] = read_pdf(source, expected)
        reader, digest = documents[source]
        if expected != digest:
            raise ValueError(f'{key}: conflicting PDF SHA-256 in the evidence contract')
        number = item['physical_page']
        if type(number) is not int:
            raise ValueError(f'{key}: physical_page must be a one-based integer')
        if (source, number) not in pages:
            pages[source, number] = read_page(reader, number)
        fact = compile_fact(key, item, pages[source, number], digest)
        if 'crop_manifest' in item:
            manifest_path = (asset_directory / item['crop_manifest']).resolve()
            manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
            crop = crop_rectangle(manifest['bbox'])
            field = fact['region']['field']
            anchor = fact['region']['anchor']
            if (manifest['pdf_sha256'] != digest or manifest['physical_page'] != number
                    or manifest['image_sha256'] != fact['figure_sha256']
                    or not within(crop, field) or not within(crop, anchor)):
                raise ValueError(f'{key}: source crop must match the chosen PDF, page, image and evidence')
            fact['source_crop'] = {'manifest': str(manifest_path), 'bbox': crop, 'dpi': manifest['dpi']}
        facts[key] = fact
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('--page', required=True, type=int)
    parser.add_argument('--crop', nargs=4, metavar=('LEFT', 'TOP', 'RIGHT', 'BOTTOM'), type=float)
    parser.add_argument('--png', type=Path)
    parser.add_argument('--dpi', type=int, choices=range(72, 401), default=180, metavar='72..400')
    args = parser.parse_args()
    if bool(args.crop) != bool(args.png):
        parser.error('--crop and --png are used together')
    if args.png and (args.png.suffix.lower() != '.png' or args.png.resolve() == args.pdf.resolve()):
        parser.error('--png needs a distinct .png destination')
    try:
        reader, digest = read_pdf(args.pdf)
        if args.crop:
            report = render_crop(reader, digest, args.page, args.crop, args.png, args.dpi)
        else:
            report = {'pdf_sha256': digest, **read_page(reader, args.page)}
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(2, f'paper_evidence: {error}\n')


if __name__ == '__main__':
    main()
