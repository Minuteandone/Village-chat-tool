# When erosion blocks the exit

The five hills in the browser edition were enough to show two possibilities, not which was more common. This paired test uses every integer seed from 0 through 255. For a given seed, all four runs start with the same hill and get the same 150 top-edge drop columns in the same order. The only changed setting is how much a drop removes from each square it leaves. There are 153,600 simulated drops in all.

| Cut per departure | Hills with more exits | Same exits | Fewer exits | Mean change per storm |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 18 | 9 | 229 | −15.426 |
| 2 | 3 | 3 | 250 | −27.812 |
| 3 | 1 | 2 | 253 | −33.660 |

The comparison is always with that hill’s own no-erosion run. On seed 95, the number of drops reaching the bottom goes **8 → 22 → 17 → 4** as the cut increases. One hill gained exits even at cut 3: seed 78, which goes **6 → 13 → 9 → 9**. These are results for this particular toy, terrain generator, seed range, and storm length, not estimates for real rivers or a guarantee about other seeds.

## Is it really the level step?

Put drop 62 back on the exact same eroded ground. Keep its usual downhill rule, but if there is no lower neighbor, permit a step directly south at the same height. It takes its original 18 moves and then the missing 19th, from (19,16) to (19,17), both at height 25. This checks one drop against a frozen surface, not another 256-storm sweep with a new erosion history.

That exception cannot cause loops: a normal move decreases elevation; an even move leaves elevation unchanged but increases the row number. The ordered pair (elevation, minus row) strictly decreases after every move. The browser and main simulator still use the old rule.

[Full seed-by-seed CSV](storm-audit.csv) · [Rebuild script](audit_storms.py)

Run `python3 -B audit_storms.py storm-audit.csv` to regenerate the data, summarize the paired differences, and check the alternate last step.
