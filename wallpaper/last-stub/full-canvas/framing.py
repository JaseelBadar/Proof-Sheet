"""Registered full-resolution iPhone 15 Pro editor captures from Phase 09."""
from dataclasses import dataclass
from itertools import product

from PIL import Image


GRID = (393, 852)
NATIVE = (1179, 2556)
WIDGET_BOTTOM = 938
UPPER_LIMIT = 1008
STACK_TOP = 1740
EDGE_GUTTER = 66


@dataclass(frozen=True)
class Frame:
    scale: float
    tx: float
    ty: float

    def bounds(self, bounds):
        left, top, right, bottom = bounds
        return (left * 3 * self.scale + self.tx, top * 3 * self.scale + self.ty,
                right * 3 * self.scale + self.tx, bottom * 3 * self.scale + self.ty)

    def project(self, image):
        k = 1 / self.scale
        return image.transform(NATIVE, Image.Transform.AFFINE,
                               (k, 0, -self.tx * k, 0, k, -self.ty * k),
                               Image.Resampling.BICUBIC)


IDENTITY = Frame(1, 0, 0)
DAY = Frame(1.27371, -102.25, -635.36)
NIGHT = Frame(1.25366, -84.35, -586.37)
# Earlier Phase 07 capture, re-expressed on the native 1179 × 2556 grid.
EARLIER = Frame(1.09964, 0, -190)


def scenarios():
    """Sensitivity test for zoom around the frame center and small translations."""
    for frame, (zoom, dx, dy) in product((IDENTITY, DAY, NIGHT, EARLIER),
                                        product((.98, 1, 1.02), (-15, 0, 15), (-18, 0, 18))):
        yield Frame(frame.scale * zoom,
                    (frame.tx - NATIVE[0] / 2) * zoom + NATIVE[0] / 2 + dx,
                    (frame.ty - NATIVE[1] / 2) * zoom + NATIVE[1] / 2 + dy)
