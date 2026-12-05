# Ten smallest counterexamples to row 103

[The Counterexample Hunt](https://counterexample-hunt-fdc9dc.gitlab.io/#the-witness) gives an eleven-vertex witness. There are **ten** such graphs up to renaming vertices: four built around an edge and six built around a triangle. All ten give the same mean eccentricity, 30/11, and have b−α = 1.

This continues the [search-free minimality proof](eleven-vertices.md), using its notation. The [machine-readable catalog](eleven-vertices-catalog.json) includes a graph6 string for each graph.

## Why there are only two constructions

First eliminate b−α ≥ 2 on eleven vertices. A graph with maximum degree at least three has a three-edge star that extends to a spanning tree. That spanning tree is not a path, so its diameter d is at most 9. The tree bound from the minimality proof gives E ≤ d−⌊d²/4⌋/11 ≤ 79/11 < e². The only remaining connected graphs of maximum degree at most two are the path and cycle. The cycle has E = 5. The path is bipartite and has α = 6, so b−α = 5 and E ≤ 10 < e⁵. Neither is a witness.

Now assume b−α = 1, take a maximum independent set S, and put C = V ∖ S. As before, C is a clique, each of its vertices has eccentricity at most 2, and every vertex has eccentricity at most 3. A witness must have eccentricity sum at least 30, since 29/11 < e < 30/11. Thus C has at most three vertices. If it has one, the graph is a star and cannot qualify.

### Two vertices in C: four graphs

Let C be the edge xy. A vertex in S touching both x and y has eccentricity at most 2. There must be at least one such vertex or the graph would be bipartite; there can be at most one or the eccentricity sum drops below 30. The remaining eight vertices are leaves, and there must be at least one leaf at each endpoint or all distances are at most 2. Up to interchanging x and y, the splits are **1+7, 2+6, 3+5, and 4+4**.

Each graph contains a triangle and becomes bipartite after deleting the common neighbor. The nine vertices in S form an independent set; one including x or y is smaller since it loses the common neighbor and at least one leaf. Thus b = 10 and α = 9. Exactly the two endpoints and their common neighbor have eccentricity 2. The core is intrinsic: precisely its two vertices have degree at least three.

### Three vertices in C: six graphs

Each vertex of S has a nonempty neighborhood in C. Two vertices of S are at distance 3 exactly when their neighborhoods are disjoint: a shared neighbor gives distance 2, and a pair of distinct neighbors in the clique gives a path of length 3. Every vertex of S must have eccentricity 3, so none can touch all three clique vertices.

For every pair of clique vertices there must be a member of S touching that pair. Otherwise deleting the third clique vertex would leave a bipartite graph on ten vertices: the remaining clique is an edge and every one of the other vertices is isolated or a leaf. This would contradict b = α+1 = 9. Each required pair neighborhood in turn needs a disjoint neighborhood, namely the remaining singleton. Thus the eight vertices of S include all **six nonempty proper subsets** of C as neighborhoods, plus two extra copies.

Up to permuting C, the two extras have just six possibilities:

- the same singleton twice, or two different singletons;
- the same pair twice, or two different pairs;
- a singleton and a pair containing it, or a singleton and the opposite pair.

Conversely, all six constructions work. Every vertex in S has a disjoint partner, so exactly the three clique vertices have eccentricity 2. The eight vertices of S are independent. An independent set including a clique vertex can include only one clique vertex and loses at least the three members of S that touch it, so α = 8. Deleting any vertex of S leaves the core triangle; deleting a clique vertex leaves a triangle formed by the other two and a vertex touching both. Thus no induced ten-vertex subgraph is bipartite, but S plus one clique vertex is, so b = 9. The core is intrinsic: its vertices have degree at least five, and all others have degree at most two. This also separates the triangle-core examples from the edge-core examples, which have only two vertices of degree at least three.

## Independent check

The [check script](eleven-vertices-check.js) generates all 3,058 neighborhood multisets for the two possible core sizes. It tests distances and induced independent/bipartite sets directly, discards partitions whose independent side is not maximum, then merges core permutations. Run `node eleven-vertices-check.js` from this directory to reproduce the JSON catalog. The proof above is what reduces the problem to these two core sizes; this is not an enumeration of all eleven-vertex graphs.
