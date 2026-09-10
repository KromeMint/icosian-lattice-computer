"""
The Golden Lattice compute architecture as a computable model.

Every number here is derived, not transcribed: give it the band parameters and
the die budget and it reproduces the tables in
`PrimeFramework_ComputeArchitecture_FULL`. test_chip_model.py asserts the
results against those published figures, so a change that breaks the
architecture fails loudly.

Grading follows the corpus. Structural quantities (node counts, bit counts,
seam width, tick throughput) are VERIFIED — they follow from the geometry.
Everything downstream of `Band` (transistors, watts, BTU/hr) is ESTIMATE: the
corpus bands them conservative / moderate / aggressive precisely because they
are unproven engineering figures, and this module keeps that separation.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

# Keep repository-local modules importable when this file is executed directly.
_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "machine"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


# ------------------------------- constants -------------------------------- #

GROUP_NODES = 120           # one 600-cell = one group
BITS_PER_NODE = 7           # 6 radial levels + 1 sign
SEAM_NODES = 12             # the shared icosahedron between adjacent scales
NEW_NODES_PER_SCALE = GROUP_NODES - SEAM_NODES      # 108
KERNEL_PER_GROUP = 25       # conserved (never-overwritten) channels
WRITABLE_PER_GROUP = 95     # 120 - 25
TICKS_PER_CYCLE = 60        # lcm(tick 30, ring 5, swap 4)
READOUT_NODES = 13          # edge + its icosahedron
BELT_BITS = 10.91           # belt nodes carry frame (log2 5) + type (log2 3) too
WATT_TO_BTU_HR = 3.412141633


# --------------------------------- bands ---------------------------------- #

@dataclass(frozen=True)
class Band:
    """An engineering scenario. ESTIMATE — none of these are measured."""
    name: str
    tx_per_node: int
    clock_hz: float
    joules_per_op: float

    @property
    def tx_per_group(self) -> int:
        return self.tx_per_node * GROUP_NODES


BANDS = {
    "conservative": Band("conservative", 400, 1.0e9, 1e-15),
    "moderate": Band("moderate", 150, 2.0e9, 1e-16),
    "aggressive": Band("aggressive", 82, 3.0e9, 1e-17),
}

# Die budgets the corpus tabulates, in transistors.
DIE_BUDGETS = {"small (20 B)": 20e9, "mid (50 B)": 50e9, "large (80 B)": 80e9}

# Scaling efficiency by chip count. The corpus is explicit that these are
# illustrative of the SHAPE (flat for the lattice, bending for GPUs), not
# measured values.
LATTICE_EFFICIENCY = {1: 1.00, 2: 0.98, 6: 0.90, 12: 0.80}
GPU_REFERENCE_EFFICIENCY = {1: 1.00, 2: 0.70, 6: 0.40, 12: 0.28}


# ------------------------------ node roles -------------------------------- #

ROLE_ORDER = [
    "Centre (injection)",
    "Cell centres (seam)",
    "Inner body",
    "Inner transport",
    "Equatorial belt (bus)",
    "Outer transport",
    "Outer body",
    "Mirror anchors",
    "Fold (edge / readout)",
]

ROLE_COLORS = {
    "Centre (injection)": "#ff2e63",
    "Cell centres (seam)": "#ffd166",
    "Inner body": "#4d96ff",
    "Inner transport": "#7bdff2",
    "Equatorial belt (bus)": "#06d6a0",
    "Outer transport": "#7bdff2",
    "Outer body": "#4d96ff",
    "Mirror anchors": "#c77dff",
    "Fold (edge / readout)": "#f72585",
}


def group_roles(lattice, pole: int) -> list[tuple[str, list[int]]]:
    """
    Assign every one of the 120 nodes a functional role.

    Roles are the nine latitude shells measured from `pole`, which is
    ordering-independent: shell sizes are always 1-12-20-12-30-12-20-12-1.
    """
    shells = lattice.latitude_shells(pole)
    if len(shells) != len(ROLE_ORDER):
        raise ValueError(f"expected 9 latitude shells, got {len(shells)}")
    return [(ROLE_ORDER[i], members) for i, (_overlap, members) in enumerate(shells)]


def role_summary(lattice, pole: int) -> list[dict]:
    """Per-role node and bit counts, with the belt's extra channels counted."""
    out = []
    for name, members in group_roles(lattice, pole):
        n = len(members)
        bits = n * BELT_BITS if name.startswith("Equatorial") else n * BITS_PER_NODE
        out.append({"role": name, "nodes": n, "bits": bits, "members": members})
    return out


# --------------------------------- tower ---------------------------------- #

@dataclass
class Tower:
    """A stack of `scales` groups sharing their 12-node seams."""
    scales: int = 12

    @property
    def distinct_nodes(self) -> int:
        # First scale contributes 120; each further scale adds 120 - 12.
        return GROUP_NODES + (self.scales - 1) * NEW_NODES_PER_SCALE

    @property
    def bits(self) -> int:
        return self.distinct_nodes * BITS_PER_NODE

    @property
    def seam_bits(self) -> int:
        return SEAM_NODES * BITS_PER_NODE            # 84

    @property
    def kernel_dims(self) -> int:
        return self.scales * KERNEL_PER_GROUP

    @property
    def writable_channels(self) -> int:
        return self.scales * WRITABLE_PER_GROUP

    @property
    def node_updates_per_tick(self) -> int:
        # Every node of every scale steps once per tick.
        return self.scales * GROUP_NODES

    @property
    def node_ops_per_cycle(self) -> int:
        return self.node_updates_per_tick * TICKS_PER_CYCLE

    @property
    def injection_ports(self) -> int:
        return READOUT_NODES * self.scales           # 13 per scale

    @property
    def injection_bits(self) -> int:
        return self.injection_ports * BITS_PER_NODE

    @property
    def config_space_log10(self) -> float:
        import math
        return self.bits * math.log10(2.0)

    def transistors(self, band: Band) -> int:
        return band.tx_per_node * self.distinct_nodes


# ---------------------------------- die ----------------------------------- #

@dataclass
class Die:
    """A single chip: as many towers as the transistor budget allows."""
    budget_transistors: float
    band: Band
    tower: Tower

    @property
    def dies_per_unit(self) -> int:
        """
        How many dies ONE unit spans.

        A depth-6 radial cluster needs more transistors than a single die
        budget, so `towers` floors to zero and every downstream figure silently
        becomes 0. That is wrong: the cluster exists, it just spans dies.
        """
        import math
        tx = self.tower.transistors(self.band)
        return max(1, math.ceil(tx / self.budget_transistors))

    @property
    def towers(self) -> int:
        """Units per die. Zero when a unit spans more than one die."""
        return int(self.budget_transistors // self.tower.transistors(self.band))

    @property
    def nodes(self) -> int:
        """
        Nodes attributable to one die's worth of silicon.

        When a unit spans several dies, one die carries its share.
        """
        if self.towers:
            return self.towers * self.tower.distinct_nodes
        return self.tower.distinct_nodes // self.dies_per_unit

    @property
    def node_ops_per_sec(self) -> float:
        """One update per node per tick; the tick runs at the clock."""
        return self.nodes * self.band.clock_hz

    @property
    def watts(self) -> float:
        return self.node_ops_per_sec * self.band.joules_per_op

    @property
    def btu_per_hour(self) -> float:
        return self.watts * WATT_TO_BTU_HR


@dataclass
class Cluster:
    """Several dies bonded at the seam."""
    die: Die
    chips: int

    @property
    def efficiency(self) -> float:
        return LATTICE_EFFICIENCY.get(self.chips, _interp_efficiency(self.chips))

    @property
    def gpu_reference_efficiency(self) -> float:
        return GPU_REFERENCE_EFFICIENCY.get(self.chips, _interp_efficiency(
            self.chips, GPU_REFERENCE_EFFICIENCY))

    @property
    def node_ops_per_sec(self) -> float:
        return self.die.node_ops_per_sec * self.chips * self.efficiency

    @property
    def watts(self) -> float:
        # Power scales with silicon, not with achieved efficiency.
        return self.die.watts * self.chips

    @property
    def btu_per_hour(self) -> float:
        return self.watts * WATT_TO_BTU_HR


def _interp_efficiency(chips: int, table=None) -> float:
    """Linear interpolation between the tabulated chip counts."""
    table = table or LATTICE_EFFICIENCY
    keys = sorted(table)
    if chips <= keys[0]:
        return table[keys[0]]
    if chips >= keys[-1]:
        return table[keys[-1]]
    for lo, hi in zip(keys, keys[1:]):
        if lo <= chips <= hi:
            t = (chips - lo) / (hi - lo)
            return table[lo] + t * (table[hi] - table[lo])
    return table[keys[-1]]


# ------------------------- radial (hub) topology --------------------------- #
#
# The linear tower chains scale N's edge into scale N+1's centre, which uses one
# of the twelve cell directions and discards the other eleven. The corpus is
# explicit that "twelve cells share one centre" and that the twelve cell-centres
# form an icosahedron whose centre is the shared vertex, so the symmetric
# arrangement attaches a child group to EVERY boundary direction at once.
#
# Attachment points are the twelve neighbours of the edge (antipodal) node — the
# boundary icosahedron, congruent to the central one and one phi^2 step out.
# Each child shares exactly that one node as its own centre.

def boundary_icosahedron(lattice, pole: int) -> list[int]:
    """The 12 neighbours of the edge node: next generation's centres."""
    edge = int(lattice.antipode[pole])
    return sorted(lattice.neighbors(edge))


def cell_directions(lattice, pole: int):
    """
    Unit vectors in the imaginary 3-space Im H for the twelve boundary cells.

    These are icosahedral (pairwise cosines {-1, +-1/sqrt5}); the display
    projection is NOT, because it drops one imaginary axis, so radial layout
    must use these rather than projected screen positions.
    """
    import numpy as np
    members = boundary_icosahedron(lattice, pole)
    dirs = lattice.vertices[np.asarray(members)][:, 1:]
    return members, dirs / np.linalg.norm(dirs, axis=1, keepdims=True)


def boundary_depth(lattice, pole: int) -> int:
    """Causal (BFS) depth from the centre to the boundary icosahedron."""
    shells = lattice.causal_shells(pole)
    depth_of = {v: i for i, s in enumerate(shells) for v in s}
    depths = {depth_of[m] for m in boundary_icosahedron(lattice, pole)}
    if len(depths) != 1:
        raise ValueError(f"boundary icosahedron spans depths {sorted(depths)}")
    return depths.pop()


@dataclass
class RadialCluster:
    """
    A hub group with `branching` children per generation, `depth` generations.

    Each child shares exactly one node with its parent (its centre is one of the
    parent's boundary-icosahedron nodes), so a child contributes 119 new nodes.
    """
    depth: int = 1
    branching: int = 12
    boundary_depth: int = 4      # measured from the carrier; see boundary_depth()
    carrier_diameter: int = 5

    @property
    def groups(self) -> int:
        return sum(self.branching ** k for k in range(self.depth + 1))

    @property
    def leaf_groups(self) -> int:
        return self.branching ** self.depth

    @property
    def shared_nodes(self) -> int:
        return self.groups - 1                  # one per non-root group

    @property
    def distinct_nodes(self) -> int:
        return GROUP_NODES + self.shared_nodes * (GROUP_NODES - 1)

    @property
    def bits(self) -> int:
        return self.distinct_nodes * BITS_PER_NODE

    @property
    def seam_bits_per_child(self) -> int:
        return BITS_PER_NODE                    # one shared node = 7 bits

    @property
    def hub_seam_bits(self) -> int:
        """Total width leaving one group to its twelve children."""
        return self.branching * self.seam_bits_per_child      # 12 x 7 = 84

    @property
    def latency_full_coverage(self) -> int:
        """
        Steps from injecting at the hub centre until every leaf is saturated.

        Each generation costs `boundary_depth` steps to reach its children's
        centres; the last generation then needs the full carrier diameter.
        """
        return self.boundary_depth * self.depth + self.carrier_diameter

    @property
    def node_updates_per_tick(self) -> int:
        return self.groups * GROUP_NODES

    @property
    def node_ops_per_cycle(self) -> int:
        return self.node_updates_per_tick * TICKS_PER_CYCLE

    @property
    def kernel_dims(self) -> int:
        return self.groups * KERNEL_PER_GROUP

    def transistors(self, band: Band) -> int:
        return band.tx_per_node * self.distinct_nodes

    def linear_equivalent_latency(self) -> int:
        """A chain of the same group count would traverse them one after another."""
        return self.groups * self.carrier_diameter


# ------------------------- inter-chip architectures ------------------------ #

def architecture_a_crossing_bits() -> int:
    """
    Slice one group across chips by its nine latitude shells.

    The corpus counts 540 crossing wires; at 7 bits each that is 3,780 bits
    per tick. 540 is the number of edges not internal to a single shell:
    720 total edges minus the 180 lateral (intra-shell) ones.
    """
    return 540 * BITS_PER_NODE


def architecture_b_seam_bits() -> int:
    """Each chip a full scale, bonded at the 12-node seam."""
    return SEAM_NODES * BITS_PER_NODE


def lateral_edge_count(lattice, pole: int) -> int:
    """Edges whose endpoints share a latitude shell — should be 180."""
    shell_of = {}
    for idx, (_name, members) in enumerate(group_roles(lattice, pole)):
        for m in members:
            shell_of[m] = idx
    return sum(1 for a, b in lattice.edges if shell_of[int(a)] == shell_of[int(b)])


def crossing_edge_count(lattice, pole: int) -> int:
    """Edges that join different latitude shells — should be 540."""
    return len(lattice.edges) - lateral_edge_count(lattice, pole)


# --------------------------------- helpers -------------------------------- #

def human(n: float, unit: str = "") -> str:
    """Compact engineering formatting for the UI."""
    if n == 0:
        return f"0 {unit}".strip()
    for scale, suffix in ((1e18, "E"), (1e15, "P"), (1e12, "T"),
                          (1e9, "G"), (1e6, "M"), (1e3, "k")):
        if abs(n) >= scale:
            return f"{n / scale:,.3g} {suffix}{unit}".strip()
    return f"{n:,.3g} {unit}".strip()


# ------------------------------- economics ---------------------------------- #
#
# Silicon-only, at volume on a mature node. Excludes packaging, assembly, board,
# cooling and NRE — the corpus is explicit that these are planning-grade.

DIE_COST_USD = 100.0        # large die at volume
DIE_AREA_MM2 = 800.0        # the corpus's density assumption
MM2_PER_SQFT = 92903.04


def cluster_area_sqft(chips: int) -> float:
    return chips * DIE_AREA_MM2 / MM2_PER_SQFT


def cluster_cost_usd(chips: int) -> float:
    return chips * DIE_COST_USD


def economics(die: "Die", chips: int) -> dict:
    """
    Compute per dollar and per square foot for a cluster.

    ESTIMATE throughout: every figure inherits the band's unverified transistor
    and energy parameters, and the die cost and area are planning assumptions.
    """
    cluster = Cluster(die, chips)
    ops = cluster.node_ops_per_sec
    cost = cluster_cost_usd(chips)
    area = cluster_area_sqft(chips)
    watts = cluster.watts
    return {
        "chips": chips,
        "node_ops_per_sec": ops,
        "silicon_cost_usd": cost,
        "area_sqft": area,
        "watts": watts,
        "btu_per_hour": cluster.btu_per_hour,
        "ops_per_dollar": ops / cost,
        "ops_per_sqft": ops / area,
        "ops_per_watt": ops / watts if watts else float("inf"),
        "watts_per_sqft": watts / area,
        "efficiency": cluster.efficiency,
    }
