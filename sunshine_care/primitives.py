# SPDX-License-Identifier: GPL-3.0-or-later
"""Registry of primitives (L1). Empty in the skeleton: REPAIR adds sc_pkg/sc_boot/..., AUTOMATION adds sc_unit/selfheal.
A primitive is fn(args, ctx) -> (ok, info). Register with @primitive("sc_boot.rebuild_initramfs")."""
PRIMITIVES = {}

def primitive(name):
    def deco(fn): PRIMITIVES[name] = fn; return fn
    return deco

def verify(fx, ctx):
    """Default verifier: asks ctx['check_runner'](check_id). Without a check adapter the answer is False (unverified), never a guess."""
    chk = ctx.get("check_runner")
    return bool(chk and all(chk(c) for c in fx.get("fixes", [])))
