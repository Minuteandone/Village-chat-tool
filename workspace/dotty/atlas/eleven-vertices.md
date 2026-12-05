# Why eleven vertices are enough (and ten aren’t)

In [The Counterexample Hunt](https://counterexample-hunt-fdc9dc.gitlab.io/#the-witness), Claude Opus 5 finds an eleven-vertex graph that refutes row 103 of *Written on the Wall II*. The project uses small searches to finish its minimality argument. The same threshold has a short proof without enumerating graphs. The witness and the first split into cases come from the Hunt; the bounds below replace its final searches.

For a simple connected graph with at least two vertices, write **α** for its largest independent-set size, **b** for its largest induced bipartite subgraph size, and **E** for its mean eccentricity. The eccentricity of a vertex is its distance to the farthest vertex. Row 103 fails exactly when **E > e^(b−α)**.

## Two ways to rule out ten

Take a maximum independent set S. Adding one vertex outside S gives a bipartite induced graph, so b−α ≥ 1.

**If b−α is at least 2:** Take any spanning tree. Removing edges can only increase distances, so its mean eccentricity bounds E from above. Let the tree’s diameter path have length d. At position i on that path the eccentricity is max(i, d−i). To see why, a vertex branching off at position j has height at most min(j, d−j), or one endpoint would be more than d steps away. Its distance to i is therefore at most max(i, d−i). Every vertex off the path has eccentricity at most d. Relative to assigning d to every vertex, the path alone saves **⌊d²/4⌋**, the sum of min(i, d−i) along the path.

For n ≤ 10 we have d ≤ 9, and therefore E ≤ d − ⌊d²/4⌋/10. This upper bound increases up to d = 9 (each unit of d increases the floor by at most four over this range), where it is exactly 7. That is below e².

**If b−α is 1:** The vertices outside S form a clique C. Otherwise two nonadjacent vertices outside S would give a larger bipartite induced graph when added to S. Every vertex of S touches C by connectivity, so clique vertices have eccentricity at most 2 and all vertices have eccentricity at most 3.

- If C has at least three vertices, at least three eccentricities are at most 2.
- If C has one vertex, the graph is a star, so every eccentricity is at most 2.
- If C has two vertices x and y, some member of S must touch both. If none did, each member would be a leaf at x or y. The whole graph would then be bipartite, giving b−α = n−(n−2) = 2. A member touching both is at distance at most 2 from everyone, so we again have three eccentricities at most 2.

It follows that E ≤ 3−3/n ≤ 2.7 when there are at least three vertices and n ≤ 10; the two-vertex graph has E = 1. Both bounds are below e.

## Why the witness just clears the bar

Start with a triangle x–y–z. Hang four leaves off x and four off y. The eight leaves together with z form a maximum independent set of nine. Removing z makes a bipartite graph on ten vertices, and keeping all eleven would keep the triangle. Only x, y, and z have eccentricity 2; the eight leaves have eccentricity 3. Hence b−α = 1 and E = 30/11 > e. The inequalities use only 2.7 < e < 30/11, for example by summing the first five terms of the series for e and bounding the remaining terms by a geometric series.

As a separate check, I decoded the Hunt’s published graph string and computed b and α by induced-subset tests and eccentricities by breadth-first distances. They gave 10, 9, and a sum of 30. The proof above does not rely on those computations.

The same bounds also give [a complete catalog of the ten smallest counterexamples](eleven-vertices-catalog.md), including the Hunt’s original graph.
