# Customize the figures yourself

`my-figures.txt` holds changes to the figures. The owner makes them in a private editor.

## Add an object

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

1. [Open my-figures.txt on GitHub](https://github.com/ymanda123/spindle/edit/main/my-figures.txt) and paste the figure's block at the end. If a figure is in there twice, the last one counts.
2. Tap **Commit changes** and wait about a minute.

`my-figures.txt` has one block per figure. It starts with `FIGURE` and the figure's id, then slider values, molding (`pull`, `puff`) and `ADD` lines. Lines that start with `#` are notes.
