"""Export page 6 with a native text box for each SVG label."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fontTools.misc.transform import Identity
from lxml import etree as ET

HERE = Path(__file__).resolve().parent
FIGS = HERE.parents[2]
sys.path.insert(0, str(FIGS / 'realworld_isaacsim/styled'))
from build_canva import CanvaPage, KIT
from editable_pptx import EMU, Slide


class EditableTextPage(CanvaPage):
    """Keep the Canva path exporter and the base exporter's native type."""
    text = Slide.text


def export():
    root = ET.parse(str(HERE / 'forward_up.svg')).getroot()
    with TemporaryDirectory() as tmp, ZipFile(KIT) as fonts:
        for weight in ('Regular', 'Bold'):
            fonts.extract(f'Fonts/STIXTwoText-{weight}.ttf', tmp)
        page = EditableTextPage(root, Path(tmp) / 'Fonts')
        try:
            page.deck.slide_width = round(page.width * 9525)
            page.deck.slide_height = round(page.height * 9525)
            page.slide.name = 'Refining a path around a bollard'
            page.deck.core_properties.title = page.slide.name
            page.draw(root, Identity.scale(9525 / EMU))
            for shape in page.slide.shapes:
                if not (shape.has_text_frame and shape.text):
                    continue
                # Use a serif face recognized by Canva's presentation importer.
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        run.font.name = 'Times New Roman'
                if shape.top > 417 * 9525:
                    shape.width = page.deck.slide_width - shape.left - 9 * 9525
            labels = root.xpath('//*[local-name()="text"]/text()')
            boxes = [shape.text for shape in page.slide.shapes if shape.has_text_frame and shape.text]
            assert boxes == labels
            page.deck.save(HERE / 'forward_up_editable.pptx')
        finally:
            for face in page.faces.values():
                face.close()


if __name__ == '__main__':
    export()
