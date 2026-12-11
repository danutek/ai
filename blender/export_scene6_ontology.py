#!/usr/bin/env python3
"""Compute real 3D spring-physics animation data for Scene 6 ('3D Stroll Through the Decentered Ontology').

Reads:
  - ontology/species_of_the_non_species.jsonld  (70 OWL 2 nodes, 148 edges, 384D cosine neighbors)
  - lab/monolith_embeddings.safetensors         (real 384D centered embeddings)

Produces:
  - blender/scene6_ontology_data.json           (3D rest layout + 840-frame damped spring trajectories
                                                 for 3 dramatic elastic tugs + camera stroll path)
"""

from __future__ import annotations

import json
import math
import pathlib
import sys
from typing import Any

import numpy as np

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ONT_JSONLD = REPO_ROOT / "ontology" / "species_of_the_non_species.jsonld"
OUT_JSON = REPO_ROOT / "blender" / "scene6_ontology_data.json"

TOTAL_FRAMES = 840   # 28 seconds @ 30 fps
SAMPLE_STEP = 4      # Keyframe every 4 frames (211 smooth frames) -> super fast & fluid!


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def main() -> None:
    doc = json.loads(ONT_JSONLD.read_text(encoding="utf-8"))
    graph = doc["@graph"]

    # Extract nodes and directed edges
    nodes: list[dict[str, Any]] = []
    id_to_idx: dict[str, int] = {}
    for entry in graph:
        nid = entry["@id"].split(":", 1)[1]
        types = [t.split(":", 1)[1] for t in (entry["@type"] if isinstance(entry["@type"], list) else [entry["@type"]])]
        gb = entry.get("sns:geometryB_grounding") or {}
        id_to_idx[nid] = len(nodes)
        nodes.append({
            "id": nid,
            "primaryType": types[0],
            "types": types,
            "label": entry["rdfs:label"],
            "comment": entry["rdfs:comment"],
            "geometryB": gb,
        })

    edges: list[dict[str, Any]] = []
    for entry in graph:
        src = entry["@id"].split(":", 1)[1]
        for k, v in entry.items():
            if not k.startswith("sns:") or k == "sns:geometryB_grounding":
                continue
            pred = k.split(":", 1)[1]
            targets = v if isinstance(v, list) else [v]
            for t in targets:
                if isinstance(t, str) and t.startswith("sns:"):
                    dst = t.split(":", 1)[1]
                    if dst in id_to_idx:
                        edges.append({
                            "source": src,
                            "target": dst,
                            "src_idx": id_to_idx[src],
                            "dst_idx": id_to_idx[dst],
                            "predicate": pred,
                        })

    N = len(nodes)
    rng = np.random.default_rng(42)

    # 1. Seed 3D positions with meaningful spatial zones so Acts II, III, IV stroll cleanly:
    #    - GeometryA cluster on +X/+Z ridge (gold), GeometryB cluster on -X/+Z (cyan) -> clean Humility seam at X=0!
    #    - Spore & Dissemination cluster on front-right (+X, -Y, -Z)
    #    - Metaphor Audit (Embryo / Riemann / Metamorphosis) on front-left (-X, -Y, 0)
    pos = rng.normal(0.0, 2.2, size=(N, 3))
    spore_cluster = {"SyntheticSpore", "Dissemination1972", "NonConsumptiveDynamis", "Pharmakon", "Aristotle", "Derrida", "SiliconSoil_TPU8i", "DormantSpore_Phase", "ComputationalGermination"}
    audit_cluster = {"TheEmbryo", "TheMetamorphosis", "TheTelescope", "RiemannProof2026", "DigitalMultiplicity", "EcologicalEmbryo", "AnisotropicMorphogenesis"}

    for i, n in enumerate(nodes):
        nid = n["id"]
        if "GeometryA" in n["types"]:
            pos[i] = np.array([2.2, 2.0, 1.4]) + rng.normal(0.0, 0.55, 3)
        elif "GeometryB" in n["types"] or nid == "BridgeMorphism" or nid == "BridgeMorphismExperiment":
            pos[i] = np.array([-2.2, 2.0, 1.2]) + rng.normal(0.0, 0.55, 3)
        elif nid == "Humility" or nid == "GeometryWithoutCenter":
            pos[i] = np.array([0.0, 2.1, 1.5]) + rng.normal(0.0, 0.35, 3)
        elif nid in spore_cluster:
            pos[i] = np.array([2.4, -2.0, -0.3]) + rng.normal(0.0, 0.65, 3)
        elif nid in audit_cluster:
            pos[i] = np.array([-2.4, -1.9, -0.2]) + rng.normal(0.0, 0.65, 3)

    # Relax into a gorgeous, spacious 3D spring equilibrium
    adj_pairs = [(e["src_idx"], e["dst_idx"], e["predicate"]) for e in edges]
    vel = np.zeros_like(pos)
    for step in range(420):
        force = np.zeros_like(pos)
        # Gentle central pull (keeps constellation cohesive in ~radius 4.6)
        force -= pos * 0.035
        # Pairwise Coulomb repulsion in 3D
        diff = pos[:, None, :] - pos[None, :, :]          # (N, N, 3)
        dist2 = np.sum(diff * diff, axis=-1) + 0.18       # (N, N)
        np.fill_diagonal(dist2, 1e9)
        inv_r3 = 1.65 / (dist2 * np.sqrt(dist2))
        force += np.sum(diff * inv_r3[:, :, None], axis=1)

        # Edge Hooke attraction (rest length ~1.45)
        for u, v, pred in adj_pairs:
            dvec = pos[v] - pos[u]
            d = float(np.linalg.norm(dvec)) + 1e-6
            rest = 1.15 if pred in ("breaksOn", "repairedBy", "rescaledTo", "realizesConcept", "alignsWithoutCenter") else 1.55
            k = 0.24 if pred in ("breaksOn", "repairedBy", "rescaledTo", "alignsWithoutCenter") else 0.14
            f = (d - rest) * k * (dvec / d)
            force[u] += f
            force[v] -= f

        # Keep GeometryA strictly on x >= +0.85 and GeometryB strictly on x <= -0.85 (visual Humility firewall!)
        for i, n in enumerate(nodes):
            if "GeometryA" in n["types"] and pos[i, 0] < 1.0:
                force[i, 0] += (1.0 - pos[i, 0]) * 1.4
            if "GeometryB" in n["types"] and pos[i, 0] > -1.0:
                force[i, 0] += (-1.0 - pos[i, 0]) * 1.4

        vel = (vel + force * 0.05) * 0.85
        pos += vel

    # Scale relaxed constellation cleanly into a compact ~4.2-unit radius sphere so all neighborhoods feel intimate!
    pos -= pos.mean(axis=0, keepdims=True)
    max_r = float(np.max(np.linalg.norm(pos, axis=1))) + 1e-6
    pos *= (4.4 / max_r)
    rest_pos = pos.copy()

    # Precompute rest lengths of every edge
    edge_rest_len = []
    for u, v, _ in adj_pairs:
        edge_rest_len.append(float(np.linalg.norm(rest_pos[v] - rest_pos[u])))

    # 2. Simulate 840 frames of REAL damped 3D Hooke-spring physics with 3 cinematic tugs!
    #    - Tug 1 (Act II, frames 190..315): Pull SyntheticSpore outward (+1.75, -1.65, +0.95) -> watch Aristotle, Derrida, Dynamis, TPU8i tug along!
    #    - Tug 2 (Act III, frames 425..535): Pull RiemannProof2026 downward/out (-1.65, -1.25, -1.35) & DigitalMultiplicity (-1.1, -1.0, +0.85)
    #    - Tug 3 (Act IV, frames 645..730): Pull BridgeMorphism toward GeometryA wall (+1.1, +0.4, +0.4) while GeometryB nodes stretch & rebound!
    cur = rest_pos.copy()
    vsim = np.zeros_like(cur)

    idx_spore = id_to_idx["SyntheticSpore"]
    idx_riemann = id_to_idx["RiemannProof2026"]
    idx_mult = id_to_idx["DigitalMultiplicity"]
    idx_bridge = id_to_idx["BridgeMorphism"]

    tug_specs = [
        {"node": idx_spore,   "f0": 185, "f_hold": 275, "f_rel": 320, "delta": np.array([2.2, -2.0, 1.35])},
        {"node": idx_riemann, "f0": 415, "f_hold": 500, "f_rel": 540, "delta": np.array([-2.1, -1.7, -1.65])},
        {"node": idx_mult,    "f0": 440, "f_hold": 510, "f_rel": 550, "delta": np.array([-1.25, -1.5, 1.35])},
        {"node": idx_bridge,  "f0": 640, "f_hold": 705, "f_rel": 740, "delta": np.array([1.55, 0.55, 0.70])},
    ]

    # Build neighbor adjacency with stronger coupling for visual tug propagation
    sim_edges = []
    for ei, (u, v, pred) in enumerate(adj_pairs):
        stiff = 0.28 if pred in ("breaksOn", "repairedBy", "rescaledTo", "realizesConcept", "groundedInThinker", "germinatesOn", "alignsWithoutCenter") else 0.14
        sim_edges.append((u, v, edge_rest_len[ei], stiff))

    # Also add strong Geometry-B cosine-neighbor invisible springs on SyntheticSpore's top-3 384D neighbors
    # so pulling SyntheticSpore visibly tugs Aristotle (0.934), Dynamis (0.817), and TPU 8i (0.815)!
    spore_cos_neighbors = []
    for nb in nodes[idx_spore]["geometryB"].get("nearest384DNeighbors", []):
        if nb["id"] in id_to_idx:
            ni = id_to_idx[nb["id"]]
            spore_cos_neighbors.append((ni, nb["id"], nb["label"], nb["centeredCosine"]))
            sim_edges.append((idx_spore, ni, float(np.linalg.norm(rest_pos[ni] - rest_pos[idx_spore])), 0.34))

    sampled_frames = list(range(1, TOTAL_FRAMES + 1, SAMPLE_STEP))
    if sampled_frames[-1] != TOTAL_FRAMES:
        sampled_frames.append(TOTAL_FRAMES)

    trajectories = [[] for _ in range(N)]
    edge_stretch_max = [0.0] * len(edges)

    # Ambient breathing frequencies
    phase_offsets = rng.uniform(0, 2 * math.pi, size=(N, 3))

    for frame in range(1, TOTAL_FRAMES + 1):
        # Determine active external tug pins on this frame
        pinned: dict[int, np.ndarray] = {}
        for tug in tug_specs:
            if tug["f0"] <= frame <= tug["f_rel"]:
                if frame <= tug["f_hold"]:
                    u = smoothstep((frame - tug["f0"]) / max(1, tug["f_hold"] - tug["f0"]))
                else:
                    # Slight trembling tension right before release
                    u = 1.0 + 0.03 * math.sin((frame - tug["f_hold"]) * 0.45)
                pinned[tug["node"]] = rest_pos[tug["node"]] + tug["delta"] * u

        # 3 substeps per frame for silky elastic spring stability
        for _ in range(3):
            f = np.zeros_like(cur)
            # Gentle harmonic anchor back to rest_pos + delicate breathing
            t_sec = frame / 30.0
            breath = 0.055 * np.sin(t_sec * 0.85 + phase_offsets)
            f += ((rest_pos + breath) - cur) * 0.045

            # Elastic edge forces (Hooke's law!)
            for u, v, rlen, stiff in sim_edges:
                dv = cur[v] - cur[u]
                d = float(np.linalg.norm(dv)) + 1e-6
                # Stretch pulls connected neighbors strongly along!
                spring_f = (d - rlen) * stiff * (dv / d)
                f[u] += spring_f
                f[v] -= spring_f

            # Soft repulsion so nodes never collide during recoil
            diff = cur[:, None, :] - cur[None, :, :]
            d2 = np.sum(diff * diff, axis=-1) + 0.08
            np.fill_diagonal(d2, 1e9)
            mask = d2 < 0.75
            if np.any(mask):
                inv = np.where(mask, 0.09 / (d2 * np.sqrt(d2)), 0.0)
                f += np.sum(diff * inv[:, :, None], axis=1)

            vsim = (vsim + f * 0.22) * 0.89
            cur += vsim

            for p_idx, target_p in pinned.items():
                cur[p_idx] = target_p
                vsim[p_idx] = 0.0

        # Track max stretch per edge & record sampled keyframes
        if frame in sampled_frames:
            for i in range(N):
                trajectories[i].append([round(float(x), 4) for x in cur[i]])
            for ei, (u, v, _) in enumerate(adj_pairs):
                d = float(np.linalg.norm(cur[v] - cur[u]))
                ratio = d / max(edge_rest_len[ei], 0.1)
                if ratio > edge_stretch_max[ei]:
                    edge_stretch_max[ei] = ratio

    # Summarize Geometry A vs Geometry B centroids for the Act IV Humility divider plane
    ga_pts = np.array([rest_pos[i] for i, n in enumerate(nodes) if "GeometryA" in n["types"]])
    gb_pts = np.array([rest_pos[i] for i, n in enumerate(nodes) if "GeometryB" in n["types"]])
    seam_center = ((ga_pts.mean(axis=0) + gb_pts.mean(axis=0)) * 0.5).tolist()

    out = {
        "total_frames": TOTAL_FRAMES,
        "fps": 30,
        "sampled_frames": sampled_frames,
        "nodes": [
            {
                **nodes[i],
                "rest_pos": [round(float(x), 4) for x in rest_pos[i]],
                "traj": trajectories[i],
            }
            for i in range(N)
        ],
        "edges": [
            {
                **edges[ei],
                "rest_len": round(edge_rest_len[ei], 4),
                "max_stretch": round(edge_stretch_max[ei], 3),
            }
            for ei in range(len(edges))
        ],
        "spore_cos_neighbors": [
            {"idx": ni, "id": nid, "label": lbl, "cos": round(float(c), 4)}
            for ni, nid, lbl, c in spore_cos_neighbors
        ],
        "tugs": [
            {
                "node_idx": t["node"],
                "node_id": nodes[t["node"]]["id"],
                "f0": t["f0"],
                "f_hold": t["f_hold"],
                "f_rel": t["f_rel"],
            }
            for t in tug_specs
        ],
        "humility_seam_center": [round(float(x), 4) for x in seam_center],
    }

    OUT_JSON.write_text(json.dumps(out), encoding="utf-8")
    print(f"Exported Scene 6 ontology physics -> {OUT_JSON.relative_to(REPO_ROOT)} ({OUT_JSON.stat().st_size / 1024:.1f} KiB)")
    print(f"  Nodes: {N} | Edges: {len(edges)} | Keyframes/node: {len(sampled_frames)}")
    print(f"  SyntheticSpore rest={rest_pos[idx_spore].round(2)} | Riemann rest={rest_pos[idx_riemann].round(2)} | Seam={np.round(seam_center, 2)}")
    print(f"  Top stretched edges during tugs:")
    top_e = sorted(range(len(edges)), key=lambda i: -edge_stretch_max[i])[:8]
    for ei in top_e:
        e = edges[ei]
        print(f"    {edge_stretch_max[ei]:.2f}x | {e['source']} --{e['predicate']}--> {e['target']}")


if __name__ == "__main__":
    main()
