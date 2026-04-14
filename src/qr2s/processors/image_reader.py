'''Image file loader using Pillow.

Yields a single (1, PIL.Image) tuple for each image file.

Key class:
    ImageReader: opens an image file and yields it as page 1.
'''

import logging
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from qr2s.exceptions import ImageError

logger = logging.getLogger(__name__)

__all__ = ['ImageReader']


@dataclass(slots=True)
class ImageReader:
    '''Loads image files as PIL images.

    Images are always treated as a single page (page 1).
    '''

    def iter_pages(
        self,
        path: Path,
        pages: set[int] | None = None,
    ) -> Iterator[tuple[int, Image.Image]]:
        '''Yield (1, image) for the given image file.

        Args:
            path: Path to the image file.
            pages: Optional page filter. Since images are single-page,
                this only yields if pages is None or contains 1.

        Yields:
            A single tuple of (1, PIL.Image in RGB mode).

        Raises:
            ImageError: If the image cannot be opened or converted.
        '''
        if pages is not None and 1 not in pages:
            logger.debug('Skipping %s (page 1 not in filter)', path.name)
            return

        str_path = str(path)
        try:
            img = Image.open(str_path)
            img = img.convert('RGB')
            logger.debug('Loaded image %s (%dx%d)', path.name, img.width, img.height)
            yield 1, img
        except ImageError:
            raise
        except Exception as exc:
            raise ImageError(str_path, f'cannot open image: {exc}') from exc
