"""Build Canva page 5 from the archived camera frame, ESDF and authored waypoints."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import contourpy
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent
sys.path.insert(0, str(SOURCE.parents[1]))
import figure_style as style
from svg_diagram import Diagram, export_pdf

SCENE = json.loads((SOURCE / 'scene.json').read_text())
INK = '#25313B'
MUTED = '#4E5860'
ORANGE = '#CE4612'
GOLD = style.WAYPOINT_FILL
WHITE = '#FFFFFF'
WIDTH, HEIGHT = 680, 467
ZOOM = (3.65, 8.75, -1.20)
GOAL = np.array(SCENE['goal_forward_left_m']) * [1, -1]
BOLLARD = np.array(SCENE['bollard_surface_forward_left_up_m'][:2]) * [1, -1]
FRACTIONS = np.linspace(0, 1, 16)
STRAIGHT = FRACTIONS[:, None] * GOAL
# One authored lateral displacement at each waypoint, in metres to camera right.
BEND = np.array([0, 0, 0, 0, 0, 0, .04, .20, .59, .86, .96, .91, .73, .48, .20, 0])
assert BEND[0] == BEND[-1] == 0
PATHS = [STRAIGHT + np.column_stack([np.zeros(16), fraction * BEND])
         for fraction in (.25, .50, .75, 1.)]


def label(d, x, y, value, size=13, **kwargs):
    return d.text(x, y, value, size, **kwargs)


def photo(d, rect):
    x, y, w, h = rect
    with Image.open(SOURCE / 'camera.jpg') as original:
        ow, oh = original.size
        crop_w = round(oh * w / h)
        left = round((ow - crop_w) * .54)
        crop = original.crop((left, 0, left + crop_w, oh))
        crop.thumbnail((w * 3, h * 3), Image.Resampling.LANCZOS)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'camera.jpg'
            crop.save(path, quality=95)
            d.image(path, *rect, fit='none')

    def uv(key):
        u, v = SCENE[key]
        return np.array([x + (u * ow - left) * w / crop_w, y + v * h])

    post = uv('bollard_image_uv')
    label_pos = post - [66, 17]
    d.line([post - [4, 3], label_pos + [22, -3]], WHITE, 1.1)
    d.rect(label_pos[0] - 23, label_pos[1] - 13, 46, 17, INK, 'none', 1)
    label(d, *label_pos, 'Bollard', 12, anchor='middle', color=WHITE)
    d.circle(*post, 4.1, 'none', INK, 3)
    d.circle(*post, 4.1, 'none', WHITE, 1.4)
    d.star(*uv('goal_image_uv'), 6.4)


class Map:
    """Equal metric scale, forward to the right and camera-right down the page."""
    def __init__(self, d, field, rect, limits, contour=False):
        self.d = d
        self.x, self.y, w, h = rect
        self.f0, self.f1, self.r0 = limits
        self.scale = w / (self.f1 - self.f0)
        self.r1 = self.r0 + h / self.scale
        rmin, rmax, fmin, fmax = SCENE['esdf_extent_right_forward_m']
        assert fmin <= self.f0 < self.f1 <= fmax and rmin <= self.r0 < self.r1 <= rmax
        res = SCENE['esdf_resolution_m']
        fs = self.f0 + (np.arange(w * 3) + .5) / (3 * self.scale)
        rs = self.r0 + (np.arange(h * 3) + .5) / (3 * self.scale)
        ff, rr = np.meshgrid(fs, rs)
        clearance = map_coordinates(field, [(ff - fmin) / res - .5, (rr - rmin) / res - .5],
                                    order=1, mode='nearest') - SCENE['footprint_radius_m']
        rgb = style.TEASER_ESDF_CMAP(np.clip((clearance + 1.1) / 2.2, 0, 1), bytes=True)[:, :, :3]
        d.image(Image.fromarray(rgb), *rect, fit='none')
        if contour:
            for line in contourpy.contour_generator(x=fs, y=rs, z=clearance).lines(0):
                if len(line) >= 2:
                    d.line(self.xy(line), '#565D6A', .8, '1.4 2.6')

    def xy(self, coords):
        return (np.asarray(coords) - [self.f0, self.r0]) * self.scale + [self.x, self.y]

    def path(self, coords, color, width, dashed=False, dots=False):
        interior = coords[(coords[:, 0] > self.f0) & (coords[:, 0] < self.f1)]
        levels = np.unique(np.r_[max(self.f0, 0), interior[:, 0], min(self.f1, GOAL[0])])
        clipped = np.column_stack([levels, np.interp(levels, coords[:, 0], coords[:, 1])])
        mapped = self.xy(clipped)
        dash = '4 3' if dashed else None
        self.d.line(mapped, WHITE, width + 1.55, dash)
        self.d.line(mapped, color, width, dash)
        if dots:
            for p in self.xy(interior):
                self.d.circle(*p, 2.65, GOLD, INK, .85)


def render(canva_pdf):
    with np.load(SOURCE / 'esdf_crop.npz') as data:
        field = data['signed_distance_m']
    d = Diagram(WIDTH, HEIGHT, 'Refining a path around a bollard',
                'Four illustrative waypoint updates on the recorded Amsterdam clearance field.',
                width_mm=179.92)
    with d.layer('Title and panel labels', 'titles'):
        label(d, 9, 25, 'Refining a path around a bollard', 24, bold=True)
        label(d, 9, 49, '(a)  Amsterdam canal-side walkway', 14.3, bold=True)
        label(d, 277, 49, '(b)  Two paths to the same goal', 14.3, bold=True)
    with d.layer('Recorded camera frame', 'photo'):
        photo(d, (9, 57, 258, 168))
    with d.layer('Full recorded clearance field and fixed endpoints', 'overview'):
        m = Map(d, field, (277, 57, 394, 168), (0, 11.4, -2.0))
        m.path(PATHS[-1], ORANGE, 2.8)
        m.path(STRAIGHT, INK, 1.45, dashed=True)
        origin = m.xy([0, 0])
        d.circle(*origin, 3.5, INK, WHITE, .9)
        label(d, origin[0] + 6, origin[1] - 9, 'Start', 12, bold=True)
        d.star(*m.xy(GOAL), 6.7)
        label(d, *m.xy(GOAL) + [-5, -10], 'Goal', 12, bold=True)
        d.circle(*m.xy(BOLLARD), 3.0, 'none', INK, 1.0)
        # The rectangle reproduces the exact crop of each panel in the strip.
        a, b, r = ZOOM
        corner = m.xy([a, r])
        d.rect(*corner, (b-a)*m.scale, (b-a)*104/158*m.scale, 'none', '#495464', 0, .7)
        def callout(text, at, offset, color):
            p = m.xy(at)
            q = p + offset
            d.line([p, q + [0, 4 if offset[1] < 0 else -11]], color, .8)
            label(d, *q, text, 12.4, anchor='middle', color=color, bold=True)
        callout('Straight candidate', STRAIGHT[8], [-9, -44], INK)
        callout('Fourth update', PATHS[-1][10], [-53, 25], '#54220E')
    with d.layer('Four illustrated updates', 'updates'):
        label(d, 9, 248, '(c)  Waypoint updates near the bollard', 14.3, bold=True)
        for i, coords in enumerate(PATHS):
            x = 9 + 168 * i
            label(d, x + 79, 268, f'Update {i + 1}', 13.5, anchor='middle', bold=True)
            z = Map(d, field, (x, 275, 158, 104), ZOOM, contour=True)
            z.path(STRAIGHT, INK, 1.4, dashed=True)
            z.path(coords, ORANGE, 2.35, dots=True)
            z.d.circle(*z.xy(BOLLARD), 3.2, WHITE, INK, 1)
    with d.layer('Map key and caption', 'caption'):
        y = 394
        d.circle(13, y-3, 3.0, WHITE, INK, 1)
        label(d, 21, y, 'Bollard', 12)
        d.circle(86, y-3, 3.0, GOLD, INK, .85)
        label(d, 94, y, 'Waypoint', 12)
        d.line([(169, y-3), (192, y-3)], '#565D6A', 1, '1.4 2.6')
        label(d, 199, y, 'Zero footprint clearance', 12)
        label(d, 371, y, 'Footprint clearance', 12)
        label(d, 506, y, 'Low', 11)
        grad = style.TEASER_ESDF_CMAP(np.linspace(0, 1, 280), bytes=True)[None, :, :3]
        d.image(Image.fromarray(np.repeat(grad, 24, axis=0)), 532, y-8, 77, 6, fit='none')
        label(d, 615, y, 'High', 11)
        d.line([(9, 406), (671, 406)], '#B1B6BA', .7)
        label(d, 9, 423, 'Four hand-drawn updates shift waypoints around the bollard while keeping both endpoints fixed.', 13)
        label(d, 9, 441, 'The straight path is illustrative. At inference, GEAR starts from a sampled feasible path and uses the', 13)
        label(d, 9, 459, 'RGB image, goal, and current path. The recorded ESDF is shown only to visualize footprint clearance.', 13)
    svg = HERE / 'bollard_refinement.svg'
    ET.indent(d.root)
    ET.ElementTree(d.root).write(svg, encoding='utf-8', xml_declaration=True)
    export_pdf([svg], svg.with_suffix('.pdf'), 179.92, 179.92 * HEIGHT / WIDTH)
    subprocess.run(['pdftoppm', '-singlefile', '-scale-to', '1360', '-png', svg.with_suffix('.pdf'),
                    svg.with_suffix('')], check=True)

    if canva_pdf:
        # Canva substitutes fonts on PDF import. Outline each label in its print face.
        from canva_options.render import canva_lettering
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            with ZipFile(SOURCE.parents[1] / 'canva/GEAR-Nav-Canva.zip') as kit:
                for face in ('Regular', 'Bold'):
                    kit.extract(f'Fonts/STIXTwoText-{face}.ttf', work)
            outlined = work / 'outlined.svg'
            ET.ElementTree(canva_lettering(d.root, work / 'Fonts')).write(outlined, encoding='utf-8')
            export_pdf([outlined], canva_pdf, 179.916, 179.916 * HEIGHT / WIDTH)


if __name__ == '__main__':
    sys.path.insert(0, str(SOURCE))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--canva-pdf', type=Path, help='Also export a font-preserving Canva import.')
    render(parser.parse_args().canva_pdf)
