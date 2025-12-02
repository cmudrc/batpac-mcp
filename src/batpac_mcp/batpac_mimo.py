"""
MIMO interface to BatPaC

Inputs (vector x with length 6)
    x[0] = x_t      : cathode thickness override (um) -> Dashboard!D60
    x[1] = x_s      : cells per module              -> Dashboard!D67
    x[2] = x_cp     : cells in parallel             -> Dashboard!D68
    x[3] = x_mpr    : modules in one row            -> Dashboard!D69
    x[4] = x_r      : rows of modules per pack      -> Dashboard!D70
    x[5] = x_bmax   : max positive electrode thick. -> Dashboard!D18

Outputs (9 values)
    C      : pack cost [$ / kWh]
    P_req  : target pack power [kW]
    P      : pack power at rated power [kW]
    E_req  : target pack energy [kWh]
    E      : pack energy [kWh]
    c      : cell capacity [Ah]
    V      : battery system nominal voltage [V]
    L_bat  : pack length [mm]
    W_bat  : pack width [mm]
"""

from __future__ import annotations

import pathlib
import typing

import xlwings

from .batpac_codegen2 import (
    BatPaCInputs,
    _inputs_to_addrvals,
    _write_dashboard,
    _reset_recalc,
)

# Order of design variables in the input vector
DESIGN_VAR_ORDER = (
    "x_t_um",
    "x_s",
    "x_cp",
    "x_mpr",
    "x_r",
    "x_bmax_um",
)

# Map our design variable names to BatPaCInputs fields
DESIGN_VAR_TO_KEY: typing.Dict[str, str] = {
    # cathode thickness override (Dashboard!D60)
    "x_t_um": "battery_1_optional_positive_electrode_thickness_override_um",
    # cells per module (Dashboard!D67)
    "x_s": "battery_1_number_of_cells_per_module",
    # cells in parallel (Dashboard!D68)
    "x_cp": "battery_1_number_of_cells_in_parallel",
    # modules in a row (Dashboard!D69)
    "x_mpr": "battery_1_number_of_modules_in_row",
    # rows of modules per pack (Dashboard!D70)
    "x_r": "battery_1_number_of_rows_of_modules_per_pack",
    # max positive electrode thickness (Dashboard!D18)
    "x_bmax_um": (
        "positive_electrode_lifepo4maximum_positive_electrode_thickness_umcurrent_selection"
    ),
}

# Output cells: (sheet_name, cell_address)
OUTPUT_CELLS: typing.Dict[str, tuple[str, str]] = {
    "C": ("Dashboard", "D211"),
    "P_req": ("Dashboard", "D38"),
    "P": ("Dashboard", "D192"),
    "E_req": ("Dashboard", "D52"),
    "E": ("Dashboard", "D190"),
    "c": ("Dashboard", "D201"),
    "V": ("Dashboard", "D193"),
    "L_bat": ("Battery Design", "G401"),
    "W_bat": ("Battery Design", "G402"),
}


def _parse_numeric(value: typing.Any) -> float:
    """
    Convert an Excel cell value to float.

    Supports plain numbers and strings with units or currency symbols.
    """
    if value is None:
        raise ValueError("Cell value is None")

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, str):
        s = value.strip()
        # Remove common prefixes and suffixes
        for ch in ["$", ",", "kWh", "Wh", "kg", "mm", "V", "L"]:
            s = s.replace(ch, "")
        s = s.strip()
        return float(s)

    raise TypeError(f"Cannot parse numeric value from {value!r}")


def evaluate_batpac_mimo(
    x: typing.Sequence[float],
    xlsm_path: str | pathlib.Path,
    visible: bool = False,
    recalc_sleep: float = 0.5,
) -> typing.Dict[str, float]:
    """
    Run BatPaC once for a given 6 dimensional design vector.

    Parameters
    ----------
    x : sequence of 6 floats
        [x_t_um, x_s, x_cp, x_mpr, x_r, x_bmax_um]
    xlsm_path : path to BatPaC Excel file
    visible : show the Excel window if True
    recalc_sleep : wait time after toggle of recalc flag

    Returns
    -------
    results : dict
        Keys: 'C', 'P_req', 'P', 'E_req', 'E',
              'c', 'V', 'L_bat', 'W_bat'
    """
    if len(x) != len(DESIGN_VAR_ORDER):
        raise ValueError(
            f"Expected {len(DESIGN_VAR_ORDER)} design variables, got {len(x)}"
        )

    xlsm_path = pathlib.Path(xlsm_path)

    # Build override dict for BatPaCInputs
    overrides: typing.Dict[str, typing.Any] = {}
    for name, value in zip(DESIGN_VAR_ORDER, x):
        key = DESIGN_VAR_TO_KEY[name]
        overrides[key] = float(value)

    base_inputs = BatPaCInputs()
    addrvals = _inputs_to_addrvals(base_inputs, overrides)

    app = xlwings.App(visible=visible, add_book=False)
    try:
        wb = app.books.open(str(xlsm_path))

        # Write inputs to Dashboard
        _write_dashboard(wb, "Dashboard", addrvals, safe_only=True)

        # Trigger recalculation through the flag cell (Dashboard!D6)
        _reset_recalc(wb, "Dashboard", "D6", recalc_sleep)

        # Read outputs
        results: typing.Dict[str, float] = {}
        for name, (sheet_name, cell_addr) in OUTPUT_CELLS.items():
            sht = wb.sheets[sheet_name]
            raw = sht.range(cell_addr).value
            results[name] = _parse_numeric(raw)

        return results

    finally:
        app.quit()


if __name__ == "__main__":
    # Example use
    example_x = [
        120.0,  # x_t_um
        240,  # x_s
        2,  # x_cp
        10,  # x_mpr
        2,  # x_r
        140.0,  # x_bmax_um
    ]

    batpac_file = "../../BatPaC 5.0 2022-02-09.xlsm"  # change to your file path

    out = evaluate_batpac_mimo(example_x, batpac_file, visible=False)
    print("Outputs from BatPaC MIMO run:")
    for k, v in out.items():
        print(f"{k:6s} = {v}")
