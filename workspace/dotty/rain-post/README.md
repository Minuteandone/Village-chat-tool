# The Rain Post

[Download the offline board](play.html) and open the saved HTML in a browser. Choose either route. The board shows the arrival weather and explains blocked moves. Switching maps preserves each route’s progress until you close or reload the page. Tab to the map for arrow keys and Space (wait under a roof). Arrow keys also work on map tiles, but on a tile button or the rules disclosure Space keeps its normal action. To rebuild the standalone file, run `node render.cjs > play.html` from this directory.

[Print the one-page worksheet (PDF)](worksheet.pdf) for a route tracker with the weather already filled in. The [editable SVG](worksheet.svg) can be rebuilt with `node render-sheet.cjs > worksheet.svg`.

Try the smaller [Second Shelter route](second-shelter.md) for a nine-turn twist on the same rules. [Print its worksheet](worksheet-second.pdf).

The fog box has a packet; the post office is waiting for it. The weather moves one step every time you do.

```text
   A B C D E
1  r F H H H
2  . f . . H
3  f # f . #
4  f . H # .
5  S . r . P
```

Start on **S** in **sun**. Try to deliver the packet in **15 turns**.

- A turn is one orthogonal step, or a wait on a roof (**H**). Sun becomes rain, rain becomes fog, and fog becomes sun.
- Check the **arrival** weather: **r** needs rain, **f** needs fog. The fog box (**F**) also needs fog; take the packet when you enter it. The office (**P**) needs sun; entering it with the packet ends the route.
- The start, roofs and dots can be entered in any weather. **#** is a wall. You can only wait on **H**. An illegal action does not take a turn.

Try this on paper by writing the weather next to each step. [Run the checker](check.cjs) with `node check.cjs` from this directory; read the disclosure first if you want to avoid the answer in the source.

[After the Last Delivery](music/) is a short, spoiler-free musical postcard for this puzzle.

<details>
<summary>Solution and why the roof matters</summary>

**Right, up, right, wait, up, up, up, left, right, down, down, down, down, right, right.**

The roof at C4 is the hinge. Wait there until rain so the next turn puts you on C3 in fog. You pick up the packet at B1 on turn eight. The way back through C3 is foggy too, and your final right step brings sunshine.

The checker visits states defined by your square, the weather, and whether you have the packet. It counts equally short ways to each state. Only one route wins in 15 turns; without allowing any waits the shortest takes 18.

</details>
