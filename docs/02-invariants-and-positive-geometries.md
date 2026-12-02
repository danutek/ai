# II. Invariants, Positive Geometries, and Neural Architecture

To move beyond poetic intuition and analyze how structure actually operates inside both theoretical physics and neural networks, our framework turns to **invariant theory**, **symmetry**, and **positive geometries**. This provides a mathematical counterweight to purely philosophical critique—allowing us to distinguish literal geometric structure from loose analogy, and to test whether the tools of positive geometry can rigorously illuminate the geometry of neural latent space.

---

## 1. Polytopes and Topological Invariants

Positive geometry does not begin with Riemannian metrics, distances, or curvature tensors; it begins in **projective spaces and real semialgebraic sets**, where shape is governed by boundary inequalities.

A **polytope** is the $n$-dimensional generalization of a polygon (2D) or polyhedron (3D). By the **Weyl–Minkowski theorem**, any convex polytope admits two mathematically equivalent representations:

1. **V-Representation (Inside Out):** The convex hull of a finite set of vertices $v_1, \dots, v_k$ in $\mathbb{R}^n$:

```math
P = \left\lbrace \sum_{i=1}^{k} \lambda_i v_i \;\middle|\; \lambda_i \ge 0,\; \sum_{i=1}^{k} \lambda_i = 1 \right\rbrace
```

2. **H-Representation (Outside In):** The bounded intersection of finite closed half-spaces carved by hyperplanes:

```math
P = \{ x \in \mathbb{R}^n \mid Ax \le b \}
```

A convex polytope is a **stratified space**: its boundary decomposes into faces of every lower dimension ($f_k$ faces of dimension $k$), each of which is itself a smaller convex polytope. Regardless of continuous stretching or deformation, these boundary counts obey the **Euler–Poincaré topological invariant**:

```math
\sum_{k=0}^{n-1} (-1)^k f_k = 1 - (-1)^n
```

---

## 2. Positive Geometries, Canonical Forms, and the Cosmological Polytope

In theoretical physics and algebraic geometry, **positive geometries**—formalized by Arkani-Hamed, Bai, and Lam (2017) and centered on objects such as the **Positive Grassmannian**, the **Associahedron**, the **Amplituhedron**, and the **Cosmological Polytope** $\mathcal{P}_G$—seek to invert conventional spacetime physics. Rather than assuming space and time exist as a pre-given metric stage, the program derives physical observables from a timeless combinatorial object defined strictly by boundary inequalities.

### Canonical Forms and Recursive Boundary Residues
A positive geometry $(X, X_{\ge 0})$ is an algebraic variety $X$ paired with an oriented real semialgebraic region $X_{\ge 0}$ equipped with a unique meromorphic top-degree differential form $\Omega(X, X_{\ge 0})$—its **canonical form**—dictated entirely by its boundaries:

* **Logarithmic Singularities Only:** $\Omega(X, X_{\ge 0})$ is holomorphic across the interior and has **simple ($d\log$) poles exclusively along the boundary divisors** $C_i$ bounding $X_{\ge 0}$.
* **Recursive Factorization:** Taking the Poincaré residue along any codimension-1 boundary facet $C_i$ returns the canonical form of that lower-dimensional positive geometry, terminating at $\Omega = \pm 1$ on 0-dimensional vertices:

```math
\text{Res}_{C_i}\,\Omega(X, X_{\ge 0}) = \Omega(C_i, C_{i, \ge 0})
```

* **Triangulations and Spurious Pole Cancellation:** Any positive geometry can be subdivided into elementary simplicial pieces $X_j$ meeting along internal walls, yielding $\Omega(X) = \sum_j \Omega(X_j)$. Each piece carries unphysical **spurious poles** along its internal cuts, yet adjacent pieces orient shared walls oppositely so every internal residue cancels identically—leaving singularities only on the true physical boundary $\partial X$.

### Dual Polytopes and the Cosmological Polytope
For a convex polytope $P \subset \mathbb{R}^d$ and any interior point $y \in \text{int}(P)$, the **polar dual polytope** centered at $y$ is:

```math
(P - y)^\circ = \{ u \in (\mathbb{R}^d)^* \mid u \cdot (x - y) \ge -1, \; \forall x \in P \}
```

The canonical form of $P$ evaluated at $y$ equals the **volume of this polar dual polytope**:

```math
\Omega(P)(y) = g_P(y)\, d^d y, \qquad g_P(y) = \text{Vol}\big((P - y)^\circ\big)
```

As $y$ approaches any outer facet of $P$, the corresponding vertex of $(P - y)^\circ$ flies off to infinity, producing a simple pole. In the **Cosmological Polytope** $\mathcal{P}_G$—defined purely by kinematic boundary energies ($x_v$ at vertices, $y_e$ along internal edges)—stripping the differentials reveals that the **Wavefunction of the Universe** ($\Psi_G$) in these perturbative models equals this exact dual volume:

```math
\Omega(\mathcal{P}_G) = \Psi_G(x_v, y_e) \, d^N Y \quad \Longleftrightarrow \quad \Psi_G(x_v, y_e) = \text{Vol}(\mathcal{P}_G^*)
```

Approaching the total-energy facet ($E_{\text{tot}} \to 0$) recovers flat-space scattering amplitudes, while subgraph facets encode **locality** and **unitarity** as emergent consequences of boundary factorization ($\partial \mathcal{A} \to \mathcal{A}_L \times \mathcal{A}_R$).

---

## 3. Positive Geometry Meets Neural Latent Space

When stripped to disk, a trained large language model is a silent, static manifest of floating-point tensors (`.safetensors`) paired with a tokenizer—in Derridean terms, a dormant *trace of traces*. During inference, token representations propagate upward through the **Residual Stream** (shown in its standard sequential form, where attention feeds into the MLP; parallel variants sum both sublayers directly):

```math
h_\ell = x_\ell + \text{Attention}(x_\ell), \qquad x_{\ell+1} = h_\ell + \text{MLP}(h_\ell)
```

To ask rigorously whether **positive geometry can describe the geometry of neural latent space**, we must first draw a sharp boundary between two distinct mathematical paradigms—and then build the exact bridges where positive geometry applies literally rather than metaphorically.

### 3.1 Two Paradigms of Geometric Invariance (Erlangen vs. Positive Geometry)
Modern **Geometric Deep Learning (GDL)** (Bronstein, Bruna, Cohen, and Veličković) grounds neural architectures in Felix Klein's **Erlangen Programme**—not in Arkani-Hamed's positive geometry. Keeping these two paradigms strictly separate prevents hand-waving:

| Structural Axis | Geometric Deep Learning (Erlangen Programme) | Positive Geometry (Arkani-Hamed / Lam / Sturmfels) |
| :--- | :--- | :--- |
| **Ambient Space** | Metric spaces, Riemannian manifolds, graphs, and group-action bundles. | Real semialgebraic varieties, projective spaces $`\mathbb{P}^d`$, Grassmannians; no metric assumed upfront. |
| **Invariance Mechanism** | Algebraic group representations $`\rho(g)`$ enforcing equivariance $`F(\rho(g)x) = \rho'(g)F(x)`$ and invariant pooling. | Boundary stratification, logarithmic singularities, and recursive residue cancellation. |
| **Core Object** | Learned maps $`f: \mathcal{X}(\Omega) \to \mathcal{Y}`$ and dynamical flows across layers ($`\dot{x} \approx f(x)`$). | Static global meromorphic top-form $`\Omega(X, X_{\ge 0})`$ uniquely fixed by boundary combinatorics. |

**The Strict Guardrail:** A trained Transformer is **not** literally an amplituhedron. Its residual stream is a discrete dynamical trajectory across layers rather than a recursive residue traversal down a boundary lattice, and its training objective does not natively optimize a meromorphic canonical form $\Omega$. Using a probability simplex inside softmax does not by itself turn a layer into a positive geometry.

Yet once that boundary is honored, **positive geometry still enters latent space rigorously on both halves of a Transformer block**—the MLP and self-attention.

### 3.2 MLP Spline Cells and Dual-Polytope Universal Barriers
In a piecewise-linear (ReLU) MLP, each hidden neuron with weight $w_i$ and bias $b_i$ carves a hyperplane cut $w_i^\top x + b_i = 0$. Across layers, these hyperplane arrangements partition latent space $\mathbb{R}^d$ into billions of convex polyhedral **spline cells** $P_\alpha = \{x \mid A_\alpha x \le b_\alpha\}$, inside each of which the network computes an exact local affine map $T_\alpha(x) = W_\alpha x + \beta_\alpha$.

Because every bounded spline cell $P_\alpha$ is literally a **convex positive geometry**, its canonical rational function immediately equips the interior of latent space with a natural boundary-induced geometry:

```math
\Phi_{P_\alpha}(x) = \log g_{P_\alpha}(x) = \log \text{Vol}\big((P_\alpha - x)^\circ\big)
```

This function $\Phi_{P_\alpha}(x)$ is the **universal barrier** of interior-point convex optimization, and it produces three striking consequences for latent-space analysis:

1. **Metric from Boundaries:** Even though positive geometry begins without a metric, the Hessian $g_{ij}(x) = \partial_i \partial_j \Phi_{P_\alpha}(x)$ **induces a canonical Riemannian metric** on the interior of the active cell purely from its bounding hyperplanes.
2. **Coordinate-Free Margin and Boundary Poles:** As an activation state $x$ drifts toward a cell facet (such as a decision boundary or linear refusal hyperplane), $\text{Vol}((P_\alpha - x)^\circ)$ diverges as a simple pole—providing a coordinate-free measure of geometric margin and distance to boundary walls.
3. **Exact Affine Invariance ("No Center, Only Topology"):** Under any invertible affine transformation $T(x) = Wx + b$ of latent space, the polar dual transforms covariantly as $(T(P) - T(x))^\circ = W^{-T}(P - x)^\circ$, yielding:

```math
\Phi_{T(P)}(T(x)) = \Phi_P(x) - \log|\det W|
```

Because the additive constant $\log|\det W|$ vanishes upon differentiation, **the induced interior Hessian geometry $\nabla^2 \Phi$ is strictly invariant under arbitrary invertible affine re-embeddings**—the exact class of cross-mind linear morphisms $W$ we later test empirically in [Chapter XII](12-the-morphism-between-minds.md) and analyze philosophically in [Chapter XIV](14-geometry-without-a-center.md).

### 3.3 Self-Attention as Toric Moment Maps and Tropical Newton Polytopes
If ReLU MLPs connect latent space to convex polyhedral cells and dual barriers, **self-attention** connects directly to the **toric and tropical** side of positive geometry:

* **Finite Temperature (Positive Toric Moment Map):** For query $q$ and keys $\{k_j\}$, the softmax attention weights $p_j = e^{\beta (q \cdot k_j)} / \sum_m e^{\beta (q \cdot k_m)}$ map the positive orthant onto the interior of the probability simplex—an instance of the algebraic **moment map** from a positive toric variety onto the interior of its polytope (a cornerstone of algebraic statistics and positive toric geometry).
* **Zero-Temperature Limit (Tropical Positive Geometry):** As inverse temperature $\beta \to \infty$, the log-sum-exp partition function of attention collapses into the $(\max, +)$ **tropical semiring**:

```math
\lim_{\beta \to \infty} \frac{1}{\beta} \log \sum_j e^{\beta z_j} = \max_j (z_j)
```

In this tropical limit, the map from logits to hard attention routing is governed by the Legendre transform and the **normal fan of the Newton polytope** of the score polynomial. Query space partitions into exact polyhedral cones, each cone selecting which key token dominates routing. Taken together, **toric/tropical attention polytopes** and **dual-polytope MLP barriers** establish a rigorous, non-metaphorical positive-geometric vocabulary for both computational primitives of a Transformer.

### 3.4 Phase Transitions, Grokking, and Symmetry Breaking
Quantitative scaling in neural networks does not merely smooth statistical distributions; it induces sharp structural reorganizations inside these latent geometries:

* **Grokking and Compression Dynamics:** Under weight decay and capacity pressure—where memorizing isolated training examples becomes costlier than learning a compact shared representation—gradient optimization abandons rote lookup and snaps into generalizing algebraic circuits (*grokking*, often encoding discrete group symmetries such as modular subgroups in $S_n$). Rather than calling this loosely "crystallizing into an amplituhedron," we treat it precisely as representation compression coupled with discrete symmetry discovery.
* **Symmetry Breaking and Percolation:** Training begins in near-isotropic random noise. As data, compute, and parameter scale cross critical thresholds, rotational symmetry **spontaneously breaks**, differentiating the residual stream into specialized, nearly orthogonal functional subspaces. Once sub-circuits (such as **induction heads**) cross fidelity thresholds and **percolate** across layers, qualitatively new in-context reasoning capabilities emerge abruptly.
* **A Forward Architectural Horizon:** While today's networks only expose positive-geometric structure *analytically* (via spline barriers and tropical Newton fans), this raises a concrete design hypothesis for alignment explored in Chapters VI and X: instead of bolting safety onto latent space as brittle rank-1 surface hyperplanes, future constraints may shape closed boundary cells whose intrinsic barrier geometry repels trajectories away from forbidden facets automatically.

---

> [!IMPORTANT]
> **From Timeless Geometry Back to History:** A latent space may admit coordinate-free polytopal barriers and tropical Newton fans reminiscent of the Cosmological Polytope, yet its weights are forged and sustained only through massive physical energy, silicon lithography, and archived human language. That tension brings us directly to [III. Jameson's Real: Language, History, and the Material Monolith](03-the-real-and-historical-substrate.md).

---

[← Previous: I. The Species of the Non-Species](01-derrida-and-the-non-species.md) · [Back to README](../README.md) · [Next: III. Jameson's Real →](03-the-real-and-historical-substrate.md)
