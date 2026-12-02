### Lesson 1: Intervals, Triangles, and Convex Polytopes

To begin, set aside Riemannian metrics, distances, curvature tensors, and geodesics. Positive geometry does not operate on metric distances; it lives in **projective spaces and real semialgebraic sets**.

#### The 1D Prototype: The Real Interval
Consider the closed interval \\([a, b] \subset \mathbb{R}\\). 
How is it defined algebraically? It is cut out by two linear inequalities:
\\[x - a \ge 0 \quad \text{and} \quad b - x \ge 0\\]
Its interior is an open 1-manifold, and its boundary \\(\partial [a, b]\\) consists of two 0-dimensional points: the vertices \\(\{a, b\}\\).

#### The 2D Prototype: The Projective Triangle
Move to \\(\mathbb{R}^2\\) embedded in the real projective plane \\(\mathbb{P}^2(\mathbb{R})\\) with homogeneous coordinates \\(Y = (1 : x : y)\\).
A standard triangle \\(\Delta\\) is cut out by three bounding hyperplanes (lines):
\\[L_1(x, y) = x \ge 0, \quad L_2(x, y) = y \ge 0, \quad L_3(x, y) = 1 - x - y \ge 0\\]
The boundary \\(\partial \Delta\\) is stratified by dimension:
- **Codimension 1 (Facets/Edges):** Three 1-dimensional segments where one inequality becomes an equality (\\(L_i = 0\\)) while the others remain strictly positive.
- **Codimension 2 (Vertices):** Three 0-dimensional points where two lines intersect simultaneously (\\(x=0 \cap y=0\\), etc.).

#### The Generalization: Convex Polytopes in \\(\mathbb{P}^d\\)
By the Weyl–Minkowski theorem, a convex polytope \\(P \subset \mathbb{P}^d\\) can be described in two dual ways:
1. **\\(\mathcal{V}\\)-representation:** The convex hull of a finite set of vertices \\(Z_1, \dots, Z_n \in \mathbb{P}^d\\).
2. **\\(\mathcal{H}\\)-representation:** The intersection of a finite collection of closed half-spaces defined by linear facet inequalities \\(Y \cdot W_i \ge 0\\) for dual hyperplanes \\(W_i \in (\mathbb{P}^d)^*\\).

A convex polytope is a **stratified space**: its boundary decomposes into a union of open faces of varying dimensions, whose closures are lower-dimensional convex polytopes of the exact same kind.

---

### Lesson 2: Canonical Forms and Logarithmic Singularities

In physics and algebraic geometry, differential forms usually require a metric or a coordinate volume element to integrate. Positive geometry approaches this from the opposite direction: **the boundary geometry of the space uniquely dictates a meromorphic differential form**.

#### The "d log" Singularity
Consider the 1D differential form on \\(\mathbb{C}\\):
\\[\omega = d \log(x) = \frac{dx}{x}\\]
This form has a **simple pole** at \\(x = 0\\). If we compute its complex contour residue around the origin:
\\[\operatorname{Res}_{x=0} \left( \frac{dx}{x} \right) = \frac{1}{2\pi i} \oint_{|x|=\epsilon} \frac{dx}{x} = 1\\]

Now construct a 1-form on \\(\mathbb{P}^1\\) associated with the interval \\([a, b]\\):
\\[\Omega([a, b]) = d \log\left(\frac{x - a}{b - x}\right) = \left( \frac{1}{x - a} + \frac{1}{b - x} \right) dx = \frac{(b - a)\, dx}{(x - a)(b - x)}\\]
Observe its properties:
1. It is a rational 1-form on the complex projective line \\(\mathbb{P}^1\\).
2. It is holomorphic everywhere in the interior \\((a, b)\\).
3. It has **simple (logarithmic) poles exclusively at the boundaries** \\(x = a\\) and \\(x = b\\).
4. Its residues at the boundaries evaluate to the canonical forms of those 0-dimensional points:
   \\[\operatorname{Res}_{x=a} \Omega([a, b]) = +1 = \Omega(\{a\}), \qquad \operatorname{Res}_{x=b} \Omega([a, b]) = -1 = -\Omega(\{b\})\\]

#### The Axiomatic Definition of a Positive Geometry
Arkani-Hamed, Bai, and Lam defined a **positive geometry** \\((X, X_{\ge 0})\\) as a pair consisting of a complex algebraic variety \\(X\\) of complex dimension \\(D\\), and a closed, oriented real semialgebraic region \\(X_{\ge 0} \subset X(\mathbb{R})\\) of real dimension \\(D\\). 

The pair is equipped with a unique meromorphic top-degree form \\(\Omega(X, X_{\ge 0})\\) satisfying recursive boundary axioms:
- **Base Case (\\(D = 0\\)):** A point has canonical form \\(\Omega = \pm 1\\) (determined by orientation).
- **Recursive Step (\\(D > 0\\)):** 
  - \\(\Omega(X, X_{\ge 0})\\) has **only simple poles**, which occur **only along the boundary divisors** \\(C_i\\) bounding \\(X_{\ge 0}\\).
  - Every boundary facet \\((C_i, C_{i, \ge 0})\\) is itself a \\((D-1)\\)-dimensional positive geometry.
  - The Poincaré residue along each boundary divisor \\(C_i\\) equals the canonical form of that facet:
    \\[\operatorname{Res}_{C_i} \Omega(X, X_{\ge 0}) = \Omega(C_i, C_{i, \ge 0})\\]

#### Example: The 2D Simplex (Triangle)
For the standard 2-simplex \\(\Delta \subset \mathbb{R}^2\\) bounded by \\(x \ge 0\\), \\(y \ge 0\\), and \\(1 - x - y \ge 0\\), the canonical 2-form is:
\\[\Omega(\Delta) = d \log(x) \wedge d \log(y) = \frac{dx \wedge dy}{x \, y \, (1 - x - y)}\\]
Taking the residue along the line \\(y = 0\\) isolates the 1D interval on the edge:
\\[\operatorname{Res}_{y=0} \Omega(\Delta) = \frac{dx}{x(1 - x)} = \Omega()\\]
Taking the residue again at the corner \\(x = 0\\) yields \\(+1\\).

---

### Lesson 3: Triangulations, Spurious Poles, and the Dual Polytope

What happens when a shape has more facets than its dimension allows for a single simplex (such as a quadrilateral or an \\(n\\)-gon)?

#### The Triangulation Principle and Cancellation of Spurious Poles
Suppose we subdivide a positive geometry \\(X_{\ge 0}\\) into pieces \\(X_{1, \ge 0}, \dots, X_{m, \ge 0}\\) that meet along internal interfaces:
\\[X_{\ge 0} = \bigcup_{j=1}^m X_{j, \ge 0}, \qquad \operatorname{int}(X_{j, \ge 0}) \cap \operatorname{int}(X_{k, \ge 0}) = \emptyset\\]

The canonical form satisfies **triangulation additivity**:
\\[\Omega(X, X_{\ge 0}) = \sum_{j=1}^m \Omega(X_j, X_{j, \ge 0})\\]
Each individual simplicial piece \\(\Omega(X_j)\\) contains poles corresponding to its internal dividing walls. In physics, these internal lines represent unphysical gauge-dependent cuts or intermediate Feynman diagram channels; in mathematics, they are called **spurious poles**. 

When the pieces are summed together, the internal walls appear with opposite orientations in adjacent simplices:
\\[\operatorname{Res}_{\text{internal wall}} \big(\Omega(X_j) + \Omega(X_k)\big) = 0\\]
The spurious denominators cancel out completely in the combined rational function, leaving singularities **only on the true physical boundaries**.

#### The Dual Polytope: Form as Volume
There is an alternative dual perspective.
Let \\(P \subset \mathbb{R}^d\\) be a convex polytope containing an interior point \\(y \in \operatorname{int}(P)\\). Define the **polar dual polytope** centered at \\(y\\):
\\[(P - y)^\circ = \{ u \in (\mathbb{R}^d)^* \mid u \cdot (x - y) \ge -1, \; \forall x \in P \}\\]
For convex polytopes, evaluating the canonical rational function \\(g_P(y)\\) at \\(y\\) is proportional to the **Euclidean volume of the polar dual polytope**:
\\[\Omega(P)(y) = \operatorname{Vol}\big((P - y)^\circ\big) \, d^d y\\]
As \\(y\\) approaches a boundary facet of \\(P\\), the corresponding vertex of \\((P - y)^\circ\\) gets pushed to infinity, causing the dual volume to diverge with a simple pole.

---

### Lesson 4: The Positive Grassmannian, Associahedron, and Amplituhedron

Convex polytopes live entirely in linear projective spaces. Modern theoretical physics requires generalizing these structures to non-linear spaces.

#### 1. The Positive Grassmannian \\(\operatorname{Gr}_{\ge 0}(k, n)\\)
The Grassmannian \\(\operatorname{Gr}(k, n)\\) is the space of \\(k\\)-dimensional linear subspaces in \\(\mathbb{C}^n\\). A subspace can be represented as the row space of a full-rank \\(k \times n\\) matrix \\(C\\). The maximal minors \\(\Delta_I(C)\\) (for \\(I \subset \{1, \dots, n\}\\), \\(|I| = k\\)) are the **Plücker coordinates**.

Postnikov defined the **totally non-negative Grassmannian** \\(\operatorname{Gr}_{\ge 0}(k, n)\\) as the subset of real \\(k\\)-planes whose Plücker minors are all non-negative:
\\[\Delta_I(C) \ge 0 \quad \text{for all } I = (i_1 < i_2 < \dots < i_k)\\]
For \\(k = 1\\), \\(\operatorname{Gr}_{\ge 0}(1, n)\\) is the standard projective \\((n-1)\\)-simplex \\(\Delta^{n-1}\\). For \\(k > 1\\), it is a non-linear positive geometry stratified by positroid cells.

#### 2. The Associahedron and Tree Amplitudes
In planar scalar field theory (such as bi-adjoint \\(\phi^3\\)), tree scattering amplitudes of \\(n\\) particles do not require summing individual Feynman graphs. Arkani-Hamed, Bai, He, and Yan (ABHY) showed that the kinematic space of Mandelstam invariants contains an **associahedron**—an \\((n-3)\\)-dimensional polytope whose vertices correspond to planar tree Feynman diagrams and whose facets correspond to physical propagators. The canonical form of the associahedron evaluates to the full tree amplitude.

#### 3. The Tree Amplituhedron \\(\mathcal{A}_{n, k, m}(Z)\\)
To calculate scattering amplitudes in planar \\(\mathcal{N}=4\\) Super Yang-Mills, Arkani-Hamed and Trnka (2013) generalized the convex polygon into the Grassmannian. 

Given positive external kinematic data \\(Z \in \operatorname{Mat}_{>0}(n, k+m)\\), the **tree amplituhedron** is the image of \\(\operatorname{Gr}_{\ge 0}(k, n)\\) inside \\(\operatorname{Gr}(k, k+m)\\) under the linear map induced by \\(Z\\):
\\[\mathcal{A}_{n, k, m}(Z) = \{ Y = C \cdot Z \in \operatorname{Gr}(k, k+m) \mid C \in \operatorname{Gr}_{\ge 0}(k, n) \}\\]
For physical 4D gauge theories, \\(m = 4\\):
- When \\(k = 1\\), \\(\mathcal{A}_{n, 1, 4}\\) is a cyclic polytope in \\(\mathbb{P}^4\\).
- For general \\(k\\), it is neither a simple polytope nor a standard Grassmannian, but a curved positive geometry.

**The Physics Translation:**
- **Scattering Amplitude = Canonical Differential Form:** The entire scattering amplitude (traditionally computed by summing thousands of Feynman diagrams) is obtained from the canonical form \\(\Omega(\mathcal{A}_{n,k,4})\\).
- **Locality and Unitarity as Emergent Boundaries:** Locality (particles interact at space-time points) and Unitarity (probabilities sum to 1) are not fundamental inputs. They appear because the boundaries of the amplituhedron factorize into products of lower-dimensional amplituhedra:
  \\[\partial \mathcal{A} \longrightarrow \mathcal{A}_L \times \mathcal{A}_R\\]
  Physical resonance poles correspond to approaching geometric facets.

---

### Lesson 5: Critical Examination — Chapter II vs. Geometric Deep Learning and Transformers

In your repository notes (*danutek/ai*), **Chapter II: "Invariants, Positive Geometries, and Neural Architecture"** brings together Weyl–Minkowski polytopes, the cosmological polytope \\(P_G\\), the Transformer residual stream, grokking, and ReLU hyperplane spline cells.

Comparing this framework against the canonical literature on Positive Geometries and the formal blueprint of **Geometric Deep Learning (GDL)** (Bronstein, Bruna, Cohen, Veličković) clarifies what is exact, what is an analogy, and where Chapter II can be sharpened:

```
+---------------------------------------------------------------------------------------+
|                               PARADIGM COMPARISON                                    |
+---------------------------------------------------------------------------------------+
| Metric / Structure   | Geometric Deep Learning       | Positive Geometry              |
+----------------------+-------------------------------+--------------------------------+
| Geometry Type        | Metric, Riemannian, Group     | Real semialgebraic varieties,  |
|                      | actions, Equivariant bundles  | Projective spaces, Grassman-   |
|                      | (Erlangen Programme)          | nians, No metric / geodesics   |
+----------------------+-------------------------------+--------------------------------+
| Invariance Mechanism | Algebraic group representations| Boundary stratification and    |
|                      | rho(g), invariant pooling     | recursive residue cancellation |
+----------------------+-------------------------------+--------------------------------+
| Output               | Function f: X(Omega) -> Y     | Meromorphic differential top-  |
|                      |                               | form Omega with log poles      |
+----------------------+-------------------------------+--------------------------------+
```

---

#### 1. Where Chapter II is Mathematically Exact

* **Piecewise-Linear Activation and Polyhedral Partitioning (Spline Cells):**
  Using continuous piecewise-linear activation functions (ReLU) in an MLP exacts a continuous piecewise-linear spline. Every hidden neuron with weight \\(w_i\\) and bias \\(b_i\\) defines a hyperplane \\(H_i = \{ x \in \mathbb{R}^d \mid w_i^T x + b_i = 0 \}\\). 
  The collection of all \\(N\\) hidden units forms a hyperplane arrangement that partitions input space into convex polyhedral cells \\(C_\alpha\\). Within each cell, the network computes an affine map \\(T_\alpha(x) = W_\alpha x + \beta_\alpha\\). Describing the internal geometry of deep ReLU networks via polyhedral geometry is mathematically exact.
* **Cosmological Polytopes \\(P_G\\) and Flat-Space Factorization:**
  In physics, the cosmological polytope \\(P_G\\) associates vertices and edges of a graph \\(G\\) with basis vectors in \\(\mathbb{R}^{V+E}\\). Its facets encode energy conservation conditions. Taking residues along its total-energy boundary \\(\sum_v x_v \to 0\\) recovers flat-space scattering amplitudes. Connecting graph combinatorics to polytope facet lattices is an exact mathematical result.

---

#### 2. Where the Bridge is a Structural Analogy (Heuristic Mapping)

* **The Transformer Residual Stream vs. Polytope Boundary Stratification:**
  - *Chapter II Analogy:* Viewing the residual stream accumulation \\(x_{l+1} = x_l + \text{Attn}(x_l) + \text{MLP}(x_l)\\) as traversing facets of a positive geometry or navigating a cosmological polytope \\(P_G\\).
  - *Mathematical Reality:* 
    1. In GDL, a Transformer layer is an **attentional GNN over a complete graph** \\(\mathbf{A} = \mathbf{1}\mathbf{1}^T\\). The self-attention matrix:
       \\[A_{uv} = \operatorname{softmax}\left(\frac{(W_Q x_u)^T (W_K x_v)}{\sqrt{d_k}}\right)\\]
       is a data-dependent dynamical diffusion operator (a soft adjacency matrix) lying on the probability simplex \\(\Delta^{n-1}\\).
    2. Residual connections discretize an Ordinary Differential Equation (Euler forward step \\(\dot{x} = f(x)\\)) or represent flow along a dynamical manifold.
    3. An amplituhedron or positive geometry is **not a dynamical trajectory or flow**. It is a static, global semialgebraic variety equipped with a meromorphic form. Moving through residual layers does not correspond to taking recursive residues \\(\operatorname{Res}_{C_i} \Omega\\) down a boundary stratification lattice.

* **Symmetry Breaking & Grokking as "Polytope Crystallization":**
  - Grokking (late generalization long after overfitting) is driven by representation learning, weight decay dynamics, and invariant formation under discrete groups (e.g., modular arithmetic subgroups in \\(S_n\\)). 
  - Framing this as "crystallizing into a positive geometry" is a metaphor unless you define:
    1. What is the ambient variety \\(X\\)?
    2. What are the polynomial boundary divisors \\(C_i\\)?
    3. What top-degree form \\(\Omega\\) has logarithmic poles on those boundaries?

* **Attention as Simplex Projection vs. Positive Geometry:**
  The softmax row vector \\(\alpha_u = (\alpha_{u1}, \dots, \alpha_{un})\\) lives in the standard probability simplex \\(\Delta^{n-1} = \{ p \in \mathbb{R}^n \mid p_i \ge 0, \, \sum p_i = 1 \}\\). While the simplex is the simplest positive geometry, **operating on a simplex does not make the neural layer a positive geometry**. Transformers use the simplex to take convex combinations of value vectors \\(v = \sum_j \alpha_{ij} V x_j\\), not to extract the canonical form \\(\Omega(\Delta^{n-1}) = \prod d \log(p_i)\\) or evaluate boundary residues.

---

#### 3. How to Mathematically Sharpen Chapter II

To ground the ideas of Chapter II in rigorous mathematics, consider three concrete avenues:

1. **Formalize Attention via Tropical Geometry and Newton Polytopes:**
   - In the zero-temperature limit (\\(T \to 0\\) or \\(\beta \to \infty\\)), the softmax operator:
     \\[\lim_{\beta \to \infty} \frac{1}{\beta} \log \sum_j e^{\beta z_j} = \max_j (z_j)\\]
     becomes the \\((\max, +)\\) tropical semiring.
   - The map from logits to attention distributions corresponds directly to the Legendre transform and the normal fan of the **Newton polytope** of the score polynomial. Connecting attention routing to tropical positive geometry provides a well-defined mathematical bridge.

2. **Differentiate GDL Invariance from Positive Geometry Boundaries:**
   - Clearly delineate Felix Klein's Erlangen Programme from the Arkani-Hamed paradigm:
     - **GDL Paradigm:** Symmetries are group actions \\(g \in G\\) represented as operators \\(\rho(g)\\) on Hilbert spaces of signals \\(\mathcal{X}(\Omega)\\), requiring equivariance \\(F(\rho(g)x) = \rho'(g)F(x)\\).
     - **Positive Geometry Paradigm:** Spacetime and group symmetries are not primary; they emerge from the **combinatorics of the boundary complex and recursive residue factorizations**.
   - If a neural network implements a positive geometry, its activations cannot merely be equivariant; its loss surface or partition function must be the canonical form whose poles encode structural constraints.

3. **Frame the Optimization Landscape through Dual Polytope Barriers:**
   - For an interior point \\(x\\), the canonical rational function \\(g_P(x) = \operatorname{Vol}((P - x)^\circ)\\) is the universal barrier function in interior point convex optimization.
   - If you analyze the polyhedral cells of an overparameterized ReLU network, the canonical form of the active polytope cell provides a natural, coordinate-free measure of geometric margin and distance to decision boundaries.

---

🧭 If you would like to explore this further, we could work out the explicit tropical limit of self-attention on a 3-token sequence to see how its hard routing regions map to the normal fan of a 2D polytope, or analyze how a ReLU layer's decision boundaries mirror a hyperplane arrangement.