# Customize the figures yourself

Open the [figure editor](https://ymanda123.github.io/spindle/editor.html), or tap **Customize this figure** in the app's visuals list.

## Shape a figure

1. Choose the figure at the top.
2. Tap **Add your picture** to put a body or face picture beside it. Drag and pinch the picture to line it up. **Lay over** puts it on top of the figure.
3. Use the **Face** and **Body** sliders. In **Mold**, pull, puff up or press in any spot with your finger.
4. Tap **Save**, then **Save to my app**. The figure changes in Spindle on that device.

## Add an object

1. In **Objects**, tap a shape. A line of code appears.
2. Tap **Place by tapping** and touch the spot on the figure.
3. Change the numbers and words in the line. The figure updates as you type.
4. Save.

One line is one object:

```
ADD ball at 0 40 20 size 6 color gold metal
```

| Words | Meaning |
|---|---|
| `at 0 40 20` | Sideways (more is to the right when you face the figure), height above the disc, forward. A standing figure is about 79 high. |
| `size 6` or `size 6 12 3` | How big, or width, height and depth |
| `turn 0 45 0` | Tip forward, spin, lean sideways, in degrees |
| `color gold` or `color #ff8800` | The colour |
| `matte`, `shiny`, `metal`, `glass` | The material |
| `both` | A second one on the other side |
| `thick 1` | Thickness of a ring or rope |

| Shapes | Example |
|---|---|
| Ball | `ADD ball at 0 40 20 size 6 color red shiny` |
| Box | `ADD box at 0 40 20 size 8 6 4 color blue` |
| Tube | `ADD tube at 0 40 20 size 3 12 color silver metal` |
| Cone | `ADD cone at 0 40 20 size 6 8 color yellow` |
| Ring | `ADD ring at 0 82 0 size 11 thick 1 color gold metal` |
| Rope, a cord through points (x y z each) | `ADD rope -8 60 8 0 50 12 8 60 8 thick 1 color gold metal` |
| Spin, a round thing from pairs of width and height | `ADD spin 4 0 5 8 6 10 at 0 40 20 color white` |
| A 3D file | `ADD file objects/guitar.glb at 0 40 20 size 40` |

For a 3D file, [upload the .glb to the objects folder](https://github.com/ymanda123/spindle/upload/main/objects) first. Keep it under about 120,000 corners, and not compressed with Draco or Meshopt.

## Put it on every device

1. In **Save**, tap **Copy the whole file**.
2. [Open my-figures.txt on GitHub](https://github.com/ymanda123/spindle/edit/main/my-figures.txt), select everything, and paste.
3. Tap **Commit changes** and wait about a minute.

`my-figures.txt` has one block per figure. It starts with `FIGURE` and the figure's id, then slider values, molding (`pull`, `puff`) and `ADD` lines. Lines that start with `#` are notes.
