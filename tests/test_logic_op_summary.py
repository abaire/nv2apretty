from __future__ import annotations

import io
from contextlib import redirect_stdout

from nv2apretty.prettify import _process_file


def _summarize(trace: str) -> list[str]:
    output = io.StringIO()
    with redirect_stdout(output):
        _process_file(
            trace.splitlines(),
            elide_draw_contents=False,
            add_blank_after_end=False,
            add_blanks_after_flip=False,
            decompile_shaders=False,
            explain_combiners=False,
            tracer_mode=False,
            summarize=True,
            summary_output_stream=output,
        )
    return output.getvalue().splitlines()


def _draw_summaries(lines: list[str]) -> list[list[str]]:
    summaries: list[list[str]] = []
    for line in lines:
        if line.startswith("== Draw "):
            summaries.append([])
        elif summaries:
            summaries[-1].append(line)
    return summaries


_DRAW = """nv2a_pgraph_method 0: 0x97 -> 0x17fc NV097_SET_BEGIN_END 0x6
nv2a_pgraph_method 0: 0x97 -> 0x17fc NV097_SET_BEGIN_END 0x0
"""


def test_logic_op_line_present_only_while_enabled():
    trace = (
        "nv2a_pgraph_method 0: 0x97 -> 0x17bc NV097_SET_LOGIC_OP_ENABLE 0x1\n"
        "nv2a_pgraph_method 0: 0x97 -> 0x17c0 NV097_SET_LOGIC_OP 0x1505\n"
        + _DRAW
        + "nv2a_pgraph_method 0: 0x97 -> 0x17bc NV097_SET_LOGIC_OP_ENABLE 0x0\n"
        + _DRAW
    )

    summaries = _draw_summaries(_summarize(trace))

    assert len(summaries) == 2
    assert any("Logic op: 0x1505 NOOP" in line for line in summaries[0])
    assert not any("Logic op" in line for line in summaries[1])


def test_logic_op_line_absent_when_never_enabled():
    summaries = _draw_summaries(_summarize(_DRAW))

    assert len(summaries) == 1
    assert not any("Logic op" in line for line in summaries[0])


def test_logic_op_method_lines_are_decoded():
    trace = (
        "nv2a_pgraph_method 0: 0x97 -> 0x17bc NV097_SET_LOGIC_OP_ENABLE 0x1\n"
        "nv2a_pgraph_method 0: 0x97 -> 0x17c0 NV097_SET_LOGIC_OP 0x1506\n"
    )

    lines = _summarize(trace)

    assert any("NV097_SET_LOGIC_OP_ENABLE" in line and "TRUE" in line for line in lines)
    assert any("NV097_SET_LOGIC_OP<" in line and "0x1506 XOR" in line for line in lines)
