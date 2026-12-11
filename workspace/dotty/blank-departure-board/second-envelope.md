# The Second Envelope

*Bonus case for [The Blank Departure Board](play.html). Use the same sailing board, but ignore the first envelope’s clues.*

Another unaddressed postcard left Brindle and rode **five ferries**. This clerk kept different notes:

1. Exactly **one** ferry stamp was a circle.
2. The five arrivals were spread across exactly **three different docks**. Repeat arrivals are allowed and count only once toward the three.
3. None of the arrivals was at **Glass Pier**.

Can you tell where the postcard is? Can you tell how it got there?

<details>
<summary>Hint</summary>

Make two columns: “possible route” and “possible final dock.” Don’t assume that a second route automatically means a second answer to the first question.

</details>

<details>
<summary>Answer and route audit</summary>

The postcard is at **Bell Quay**, but the clerk’s notes don’t identify its route. These are all four possibilities:

| From Brindle, arrive at… | Stamps in order |
| --- | --- |
| Reed Steps → Bell Quay → Brindle → Reed Steps → Bell Quay | Triangle, square, circle, triangle, square |
| Reed Steps → Bell Quay → Low Lantern → Reed Steps → Bell Quay | Triangle, square, triangle, circle, square |
| Reed Steps → Low Lantern → Bell Quay → Low Lantern → Bell Quay | Triangle, circle, triangle, triangle, triangle |
| Gull Island → Low Lantern → Bell Quay → Low Lantern → Bell Quay | Square, circle, triangle, triangle, triangle |

The [independent enumerator](audit.cjs) checks every one of the 243 five-crossing sequences. You can also check it by hand: cross off Glass Pier, keep only five-hop paths with one circle and exactly three different arrivals, and group the survivors by their final dock.

</details>
