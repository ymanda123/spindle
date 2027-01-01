# A figure from one picture

Michael Jackson, Lana Del Rey, Charli xcx and Kanye West are made this way instead of with `make.py`. It needs one full-body picture per artist, no graphics card, about 15 GB of memory and about 15 minutes.

1. Clone [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) (Tencent, community license), set `HY3D` to it, and put its `hunyuan3d-dit-v2-0-turbo` weights in `w/turbo` and the `hunyuan3d-paint-v2-0-turbo` and `hunyuan3d-delight-v2-0` weights in `w/tex`.
2. Cut the person out on a 1024 px transparent square: `<id>_in.png`.
3. In the folder that holds `<id>_in.png`, `w/` and an empty `out/` (with `out/lit/`), run in order:
   - `shape.py 8 256 <id>_in.png:1234`, then `dec.py 384 <id>_1234`: the shape
   - `fit.py <id>`: the camera the picture was taken from
   - `paint.py <id>`, then copy `out/<id>_v*.png` to `out/lit/`; `delight.py <id>`; `paint.py <id>` again: the sides and back
   - `up.py <id>` and `up.py out/<id>_v0.png` to `_v3.png`: sharper versions of the picture and views, with [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) weights at `w/esr/x4.pth` (needs `spandrel`)
   - `bake.py <id> lit`, `comp.py <id> lit`, `bake.py <id>`, `comp.py <id>`: the picture on the front, the painted views elsewhere, one sheet
   - `ship.py <id> ../../figures/<id>.bin`, then `index.py` one folder up
4. `comp.py` has a few fixes that only apply to `mj`, `lana` and `charli`.
5. Charli xcx is a stylised game character: the picture is a repainted render of the `make.py` figure (T-shirt, waist up), not a photo. Instead of `ship.py`, run `bed.py charli <folder> ../../figures/charli.bin`, which adds the bed, pillows and blanket.
6. Last, for any new or changed figure: `python tools/figures/slim.py figures/<id>.bin` (smaller download and memory), then `index.py`.
7. Kanye West for Donda (`donda`; the everyday `ye` figure comes from `make.py`): `ship.py ye raw.bin 0.80`, then `ye_finish.py raw.bin ../../figures/donda.bin 15.5` (one even black cloth, smooth face covering, white letters), then step 6. The `marble` flag in `artists.py` gives the vinyl its marble label.
8. The Donda figure is then rebuilt in Blender next to the picture (`blender/`, with Blender as the Python module `bpy`; `WORK` is the working folder):
   - `base.py <step 7 result, before slim.py> -0.32228`, then `detail.py`: the starting shape and its folds
   - `camera.py`: where the picture was taken from (needs `ye_in.png` in `WORK`)
   - `model.py`: new head (cloth over a face), vest, webbing, belt, boots with soles. `view.py` renders it from five sides
   - `quick.py`, `warp.py`, then `warp3d.py`: moves the model until its outline and seams sit on the picture's (overlap should be about .99)
   - `bake.py 32`: cloth and soft studio light into one sheet; `overlap.py` must say `shared 0`
   - `paint.py 1.25`: the picture itself wherever it can be seen, the studio cloth matched to its tones everywhere else
   - `ship.py ../../../figures/donda.bin`, then step 6. `size` and `marble` in `artists.py` set the figure's size, the marble label and the blacker vinyl
9. When there are pictures of every side, use `sides/` instead of steps 1 to 8. The Donda figure is made this way. Run everything from one working folder that holds the cropped views `front back left right q qb top head` (`q` and `qb` are the three-quarter views) as PNG:
   - `up.py` and `cut.py birefnet-portrait <view>`: four times larger, then cut out (one view per run, memory is tight)
   - `shape.py 8 1` and `decode.py 512 mv_1`: Tencent's Hunyuan3D-2mv makes one shape from front, back, left and right (weights in `w/`, about 5 GB; the code expects Hunyuan3D-2 in `/tmp/hy2`)
   - `fit.py <light copy of the shape> cams.json`, `flow.py`, `head.py`: finds each picture's camera, bends each picture until its outline and seams sit on the shape, and places the head shot
   - `thin.py`, `unwrap.py` (xatlas), `paint.py 1.25`: the clearest picture wins at every spot, joins are softened, the right thigh is the left one mirrored because the hand hides it
   - `ship.py ../figures/donda.bin`, then step 6

10. With only a front and a back picture, use `front_back/` (Lil Wayne is made this way). Cut both out as in step 9 (`front_h.png` and `back_h.png` are the four times larger copies, `front_u.png` and `back_u.png` the originals), then:
   - `sides/shape.py` with only `front` and `back` makes the body; the same with both pictures cropped to head and shoulders makes a finer head (`out/hd_1.ply`)
   - `fit.py`, `icp.py`, `join.py`: the finer head is bent until the face sits on the picture and eased into the chest. The point pairs in `join.py` are read off the pictures by hand
   - `flow.py`, `thin.py`, `unwrap.py`, `relief.py`, `paint.py 1.2`: both pictures on the shape, stage light taken off the skin, sides filled from what is next to them and from the shape's own relief
   - `ship.py ../figures/wayne.bin` (tips the head back 14 degrees, because the app looks down from above), then step 6

11. With pictures of every side plus a close-up of the head, use `all_sides_head/`. Lil Wayne is now made this way (step 10 was the version before):
   - `prep.py` cuts the head out of every picture; `sides/shape.py` runs twice, once for the whole body and once for the head alone (close-up as `front`)
   - `body/` and `head/` each hold their own `fit.py` and `flow.py`: a camera for every picture, then each picture bent onto its shape. `LM` in `head/flow.py` pins the right ear, eye, nose and lips by hand; the close-up's camera was set by hand too
   - `join.py .06`: sets the head on the shoulders, remembers where every spot of it came from, and smooths a lump of hair no picture shows
   - `thin.py`, `unwrap.py` (the face gets extra room on the sheet), `relief.py`, `paint.py 1.2`, `ship.py ../figures/wayne.bin`, then step 6. Paths in the scripts point at a working folder `/tmp/wz`
12. Travis Scott follows step 11 (`travis/` holds only the scripts that differ, working folder `/tmp/tr`), plus:
   - `ink.py`: lifts the tattoos off a second, larger picture in another pose and lays them on the standing one, limb by limb, from point pairs read off by hand. Runs before `canv.py`
   - `cord.py`: finds the braids by how thin the shape is under every point, so they are painted as hair all the way round
   - `ship.py` marks the pants with material -.75: leather. `js/figure.js` adds a shine there that moves with the light
   - Build: the shape model comes out 10 to 15% too wide, with a big head on a short neck. `meas.py` compares widths per height with the cut-outs; `ship.py` (SX, SZ, `off`, `k`) corrects them
   - Hands: too small in a full-body picture, they come out as mittens. `shapew.py` makes the waist and hands as their own piece, `join2.py` puts it in, `canvw.py` and `hand/flow.py` prepare its pictures
   - Tattoos: thin clean lines, light enough to read. The blurred ink in the sheet is lifted to skin first. `retouch.py` runs after the canvases
   - `paint.py` keeps leather and silver off the hands and holds back bright patches of skin, because the app lights the figure again
   - Open mouth (`yell/`, `mouth.py`, `teeth.py`): the shape model turns an open mouth into a lump. So the finished closed-mouth head is kept, `yell/` redraws its pictures with the mouth open, `mouth.py` moves lips and jaw in 3D and cuts along the lip line, and `teeth.py` puts in lips, tongue and teeth as separate pieces
   - Braids: `teeth.py` also builds each braid as three strands wound round each other; `ship.py` takes the smooth cords away underneath
   - `tat2.py`: lays more tattoos from close-up pictures on arms, shoulders and back, after `ink.py`. `yell/tat.py` does the neck
   - Stance (`pose.py`, run by `ship.py`): the finished standing figure is bent at spine, neck, shoulders, elbows, hips, knees and jaw, each turn fading in over the joint. Hands that touched the pants are cut free first, and the hips, forearms and hands get a filled-in surface where they met. `teeth.py` throws the braids outwards

13. Travis Scott is now made from one sheet in the final pose (front, back, left, right, face close-ups). This replaces step 12, which bent and patched a standing figure. `travis/stance_sheet/` holds the scripts, working folder `/tmp/tx`:
   - `cutout.py` (one picture per run, or memory runs out), `up.py`, `canv.py`, `shape.py` and `dec.py`: one shape for the body, one for the head with the screaming close-up as `front`. The shape model does make an open mouth when the picture is large enough
   - `body/` and `head/`: `fit.py` for the cameras, `flow.py` with hand-read landmarks
   - `stick.py` removes a loose strap that came out as a rod; `join.py -.45` sets the head on the body
   - `relief.py`, `thin.py`, `unwrap.py`, `paint.py`, then `go.sh 1.15` (`finish.py`: stage light off the arms, clean denim behind the hands, dark shaved sides; `ship.py`: head tipped back 12 degrees)

14. Travis Scott's head was then redone from a sheet of head pictures (both profiles, mouth close-ups, outlines); the body stays from step 13. `travis/head_sheet/`, working folder `/tmp/ty` next to `/tmp/tx`:
   - `shape.py` with the two large profiles, the screaming front and the back gives skull, jaw and open mouth with teeth in one go. Large, matching pictures matter more than anything done afterwards
   - `head/marks.py`: points read off each picture and the shape set the cameras (outlines fail here, the flying braids pull them off) and pin the bending in `head/flow.py`
   - `crown.py`: raises the crown to the profile's outline, removes hair stubs on the temples and closes the holes, shortens the upper teeth
   - `overold.py` lays the new head over the earlier one, so `join.py -.45` keeps its place on the body
   - `clean.py` takes the braid off the face in the pictures, `braids.py` weaves it (and ten more) as real three-strand braids along paths traced on the profiles
   - then `relief.py` and `all.sh`

15. Travis Scott's face, neck and chains were then sharpened, everything else kept. `travis/sharpen/`, working folder `/tmp/tz` (a copy of `/tmp/ty`):
   - `flat.py` cuts the lumpy chain off and puts smooth skin between neck and shoulders
   - `chains.py` (Blender, `bpy`) models the Cuban chain and the diamond chain link by link, resting on that skin
   - `unwrap.py` gives the face and neck about twice the picture space they had; the whole figure still fits one 2048 sheet
   - `paint.py` keeps the chains of the pictures off the skin and takes each neck tattoo from its sharpest view; `finish.py` shades the skin under the chains
   - order: `flat.py`, `chains.py`, `braids.py` (step 14), `thin.py`, `unwrap.py`, `relief.py`, `all.sh`

16. Travis Scott's clothes and jewellery are now real pieces, modelled in Blender (`bpy`) on the body from step 15. `travis/pieces/`, working folder `/tmp/ua` (a copy of `/tmp/tz`):
   - `leather.py` turns the legs into a cloth cut 9% too large and lets it drop on a slimmer body, so the leather folds by itself. A coarse cloth (.014) with stiff bending gives leather; a fine, soft one looks like crumpled paper
   - `pieces.py`: glasses (outline read off the painted head), grills tooth by tooth, ear studs. `waist.py`: belt with plates and buckle, wallet chain, bracelets, cross patches that follow the folds
   - `thin.py` takes the old legs out and presses the face back under the glasses; `paint.py` and `finish.py` take the painted glasses, belt and bracelets off the skin and colour the leather; `ship.py` works out how open every spot lies, so creases go dark
   - order: `skin2.py`, `mid.py`, then `full.sh cloth` (`full.sh` alone keeps the pants)

17. Travis Scott's face, tattoos and physique were then corrected from real photos (a front portrait, a screaming profile, a shirtless front view). `travis/photos_pass/`, working folder `/tmp/ub` (a copy of `/tmp/ua`); the photos are not in this repository:
   - `field.py` is one smooth movement of the whole head and body (longer face, narrower jaw, fuller lips, slimmer shoulders and arms) plus a new nose; `sculpt.py` (Blender, `bpy`) applies it to skin, braids, chains and studs together and smooths the result. `cmpf.py` and `cmpb.py` show photo and model side by side
   - `ink.py` rolls each arm of the photo out flat, takes the skin's own light off so only the ink stays, and lays it along the arm of the model by length from shoulder to elbow; chest and ribs go by matched points. Read the real height of the shoulder first, or everything lands too low
   - `ink.skin` puts the pores and features of the portrait on the face; the light of its flash gives way to the model's own tone
   - `ship.py` marks living skin (-.5), which `js/figure.js` gives a thin uneven shine that slides as the disc turns
   - order: `full.sh`

18. Travis Scott without the glasses. `travis/no_glasses/`, working folder `/tmp/uc` (a copy of `/tmp/ub`; only the changed scripts are here):
   - `eyes.py` runs right after `sculpt.py`. The pictures only ever showed glasses, so the head had flat plates there: it reads the head as distances from an upright axis, takes the plates out, lets the skin close smoothly over the gap, then adds brow, sockets, lids, a slight frown and two eyeballs. The lid lines are read off the portrait and pass through the same mapping as its skin, so shape and picture meet
   - `finish.py` first puts plain skin where glasses were painted, then `ink.skin` lays the portrait's eyes and brows over it; the eyeballs get their own small tile. `ship.py` gives them the app's wet eye material (.9)
   - for the glasses back, use step 17

19. **Real hands from MakeHuman** (`travis/makehuman_hands/`). A shape model makes mittens of hands. MakeHuman's (CC0) have
    real fingers, so `hands.py` closes both fists around a microphone, `limbs.py` cuts the old forearms off below the elbow and
    grows the new ones out of the old arm, `mic.py` turns the microphone, and `finish.py` uses MakeHuman's own skin picture for
    creases and nails, in this figure's skin tone. The body and face stay picture-made: a whole MakeHuman body was tried and
    looked less like the artist. Run after step 18 with `full.sh`.

20. **Travis Scott again, from one all-sides sheet** (`travis/new_sheet/`, working folder `/tmp/va`). Replaces steps 12 to 19: step 11's
    recipe on a sheet that shows the final pose (front, back, both sides, head close-up).
    - `up.py`, `cutout.py` (one picture per process), `prep.py`, `run.sh`: pictures in, body and head shapes out
    - `head/pins.py` sets the head's depth from the side pictures; `head/flow.py`, `body/fit.py`, `body/flow.py`, `touch.py` line everything up
    - `join.py` melts the head into the body as two distance fields, so the neck has no seam
    - `post.sh`: `chains.py` (soft ropes off, real links, pendant and studs on), `plaits.py` (woven braids over the soft hair), `thin.py`, `unwrap.py`, `paint.py`
    - `go.sh`: `finish.py` (even skin, `INK` is the tattoo strength, glasses, neck lettering), `ship.py` (tips the head and sets its size: `HS` .85, because the app looks down and a head at the sheet's own size looks too big), then slim, index and build
    - `tats.py` (called by `finish.py`): the sheet's tattoos are only a few pixels wide, so clear drawings are lifted off two larger pictures (`ref/body.jpg`, `ref/jump.jpg`,
      not in the repo), freed of light and shadow, rolled round the arms and laid over chest, ribs and belly; the back's swirls are redrawn as strokes along their own direction.
      `strength` and `back` set how dark they are. `unwrap.py` gives the skin more of the picture sheet and the jeans less

21. **Drake, from two sheets** (`drake/`, working folder `/tmp/dr`): one of the body from all sides, one of the head and the arm tattoos. Step 20's recipe, with
    - `cutout.py`, `prep.py`: pictures cut out; what the hands hold and the glasses come off, to be put back as real pieces
    - `skull.py`: takes the shape model's rope lumps off the hair, so the woven braids sit on a clean skull
    - `join.py`, `pieces.py` (braids, rimless glasses, studs, watch, beads, a glass of juice with ice), `thin.py`, `unwrap.py`, `paint.py` (all of it: `all.sh`)
    - `labs.py`: which spots are the raised arm, its sleeve and the cloth behind it, because the sheet's left view shows that arm hanging
    - `extra.py` (called by `finish.py`): neck and vest edges cleaned, the large arm pictures rolled round the forearms
    - `ship.py`: the drink's pieces carry numbers instead of a picture: angle round the glass, how much a spot moves, distance from the middle. The shader in `js/figure.js` tips and ripples the juice and floats the ice with them, which costs next to nothing
    - Second round, from a head shape sheet and a close-up sheet (`up2.py`, `prep2.py`, then `shape.py`, `dec.py`, `head/pins.py`, `skull.py`, `head/flow.py`, `join.py`, `all2.sh`): the head is rebuilt from four level views;
      `closeup.py` puts the fine detail of eye and mouth close-ups on the front view and keeps that view's light; `TONE` in `paint.py` is the one skin tone every picture is brought to;
      `strip` and `walkers` in `extra.py` lay a photo's arm tattoos out straight, and draw the ones too small to lift
22. **Doja Cat, one all-sides sheet plus tattoo photos** (`doja/`, working folder `/tmp/dc`). Step 21's recipe with these changes: `shape32.py` runs the shape model in float32 for processors without bf16; the sheet's side views stand differently from its front view, so the body is painted from front and back only; `join.py` places the close-up head by the same face spots in the close-up and the front picture; `neat.py` smooths the tangled boot laces; `inkref.py` lays the tattoos out flat from the photos and `finish.py` puts them on along each arm and up the back (sizes and spots in `anch.py`), cuts neckline, gloves and fingertips by hand-traced lines, and evens the skin; `pieces.py` builds ears, band, earrings, three stone chains and the tail. Order: prep, canv, shape32, dec, body/fit, body/flow, head/pins, join (copy `full.npz` to `full0.npz`), inkref, anch, neat, pieces, thin, unwrap, paint, finish, `ship.py out.bin 10 .88`.

23. **A$AP Rocky, one all-sides sheet with head close-ups** (`rocky/`, working folder `/tmp/rk`). Step 22's recipe with these changes: `prep.py` takes pole, flag and sunglasses out of the pictures and draws the legs the sheet stops short of; `decb.py` decodes in bf16 on a processor that has it (about 4 minutes instead of 20); `skull.py` takes the lumpy rollers off the head shape and `rollers.py` with `pieces.py` puts on real ones (hair, foam, elastic), plus sunglasses, ear studs, pole and flag (the lettering is in `finish.py`, `word`); `finish.py` draws collar, knot and the top of the tie (`drawn`), evens neck and cheeks (`heal`) and holds the skin's orange back for the amber stage lights. Order: crop, up, cutout (one at a time), prep, canv, shape, decb, body/fit, body/flow, head/pins, head/flow, skull, join, `all.sh`, `ship.py out.bin 9 .92`, then `slim.py`.

Third round for Drake: the likeness was lost in the last step, not in the shape. `ship.py` tipped and shrank the head along a ramp that ran through the beard, which stretched it. The whole head, beard included, now moves as one piece and only the neck bends (tip 11, scale .90). The skin uses the plain picture light like Lil Wayne, `eyes.py` lightens the glasses' shadow over the eyes, and the sheet's own skin colours stay. Always compare the finished file in the app with the sheet, not only the model before `ship.py`.

Fourth round for Drake: the shape model made the head about 7% too short for its width and depth. `ship.py` (tip 10, scale .86) now spaces top, hairline, brow, eye, nose, mouth and beard as on the sheet (`YA`, `YB`); `extra.py` evens forehead and cheeks and clears the eyes. For any new head, render it straight on beside the sheet's front and side and compare those spacings before shipping.

Hand-set look: `drake/look.txt` holds the settings made with the figure editor's sliders, and `look.py` lays them on the finished shape and skin (`ship.py` calls it). To change them, replace the line in `look.txt` and run `ship.py` again; the numbers always count from the figure without them.

Jewellery: `drake/jewels.py`, called by `ship.py` after the hand-set look, adds the gold praying hands and 6, the silver rope with the owl and the blue and diamond watch to the finished figure, so new pieces never need a repaint. Pendants are reliefs made from a cut-out picture (`plate`), chains rest on the clothes (`path`), and their small pictures sit in the free end of the tile strip (`TILE`). Stones use material .80, which stays bright from the front; .97 is mirror metal and goes dark in a dark room.

Glasses (Drake): `drake/specs.py`, called by `ship.py`, swaps the first frames for frameless rectangle lenses (bridge and arms screwed to the glass, polished edge) that follow the head settings in `look.txt`. The lenses are material -.89, must come last in the file, and are drawn see-through after everything else (`lenses` in `js/figure.js`), with bars of light that slide as the disc turns.
