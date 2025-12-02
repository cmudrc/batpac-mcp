"""Factory for the FastMCP server exposing BatPaC tools."""

from __future__ import annotations

from typing import Dict

from mcp.server.fastmcp import FastMCP

from .batpac_mimo import evaluate_batpac_mimo


def build_server(
    batpac_file: str,
) -> FastMCP:
    """Construct a FastMCP server with all BatPaC tools registered."""
    server = FastMCP(name="batpac-mcp")

    @server.tool()
    def run_batpac_mimo(
        x_t_um: float,
        x_s: int,
        x_cp: int,
        x_mpr: int,
        x_r: int,
        x_bmax_um: float,
        visible: bool = False,
    ) -> Dict[str, float]:
        """Run a BatPaC MIMO evaluation for a single design point.

        Parameters
        ----------
        x_t_um : float
            Electrode coating thickness in micrometers.
        x_s : int
            Separator thickness (model-specific units).
        x_cp : int
            Cell parameter index (BatPaC code).
        x_mpr : int
            Mass-per-area or related process parameter (BatPaC code).
        x_r : int
            Resistance-related parameter (BatPaC code).
        x_bmax_um : float
            Maximum electrode thickness in micrometers.
        visible : bool, optional
            Whether to run Excel visibly, by default False.

        Returns
        -------
        dict[str, float]
            A multiobjective dictionary of evaluated metrics
        """
        x = [
            x_t_um,  # electrolyte thickness (µm)
            x_s,  # separator thickness
            x_cp,  # ? (cell parameter)
            x_mpr,  # ? (maybe mass per layer)
            x_r,  # ? (resistance param)
            x_bmax_um,  # max electrode thickness (µm)
        ]
        return evaluate_batpac_mimo(x, batpac_file, visible=visible)

    return server
