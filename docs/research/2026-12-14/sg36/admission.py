"""Conservative admission for one audited compiler lowering."""
import re
from inspect_mir import function

def instructions(mir):
    body=function(mir,"verify_stream_preservation")
    # Keep every emitted execution and cleanup block, including terminators.
    # Type declarations and local debug labels precede the first block.
    return body[body.index("    bb0: {"):]

def admitted(candidate,reference):
    return instructions(candidate)==instructions(reference)
