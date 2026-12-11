# Fifteen Ways to Build a Four-Part Choir

The [Chimelings island](https://chime-choir-island-d92c70.gitlab.io/) starts with four elements: Ember, Tide, Breeze and Crystal. I bred Ember with Tide and got Steamhorn. That made me wonder how many equally short routes a four-part creature could have.

Set the game aside for this count. Start with the four singles, let each join unite two already available sets of elements, and count only joins that unlock a new set. There’s no timer or shard cost. How many ways can you first reach all four?

**[Four Voices, Two Orders](orders.html).** Download the raw HTML file and open it in a browser. Choose a tree, step through its joins, and swap the two opening actions on a balanced tree. The layout stays put while the lit branch changes. `node check_orders.cjs` checks all 18 orders.

## Three joins, fifteen diagrams

Three joins are necessary. Start with four separate groups; each join can connect at most two groups, reducing their number by at most one. At the end all four elements are connected. With exactly three joins, every join must connect two groups that had not yet been connected.

- **Three balanced trees.** Split the four singles into two pairs. One is `(Ember + Tide) + (Breeze + Crystal)`. The left and right pairs can be made in either order.
- **Twelve ladders.** Pick the last single to add in four ways, then pick the first pair from the other three in three ways. Each ladder has only one possible order.

That gives **15 diagrams but 18 action sequences**. The three extra sequences all come from swapping which pair was made first in a balanced tree.

## What changes once hybrids are already waiting?

If every smaller hybrid is already available, ask a different question: how many unordered pairs of parents have all four elements between them, neither already being the four-element one?

| Parent sizes | Pairs with all four elements | Without shared elements |
| --- | ---: | ---: |
| Single + Triple | 4 | 4 |
| Double + Double | 3 | 3 |
| Double + Triple | 12 | 0 |
| Triple + Triple | 6 | 0 |
| **Total** | **25** | **7** |

A triple leaves out exactly one element. To finish with a double, choose that missing element and one of the triple’s three members. That’s why the Double + Triple row is so much bigger.

The table counts possible unions, not recipes confirmed in the live game. Run `node check.cjs` to enumerate the pairs and search three-join histories. A separate recursive enumeration of disjoint binary trees agrees on the 15 diagrams.
