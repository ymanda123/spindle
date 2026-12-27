# Strand hair for a picture-made figure (used for Lana Del Rey)

Order: `seg.py` (find the hair), `prep.py` (export it), `solve.cjs` (grow strands), `build.py <out.bin> [strands]` (shape, color, clean up; runs `flowers.py`), then `../../index.py`.

The strands are grown with AnyHair 1.3.0 by baitouwuya (Apache 2.0), as bundled in Humanoit (https://github.com/azakhary/humanoit, code MIT). It is only used offline and is not part of the app. None of Humanoit's character models or photo-hair assets are used. Paths in the scripts point at a work folder (`/tmp/lh`).

The face: `facepaint.py` (before `build.py`) takes a straight-on portrait of the figure with `portrait.py`, repaints the eyes, liner, brows and far cheek on it, and puts it back on the sheet. `headup.py`, run by `build.py`, tips the head back to meet the app's camera.
