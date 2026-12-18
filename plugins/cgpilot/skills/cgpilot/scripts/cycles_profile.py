"""Inspect or apply Balanced v1 in Blender. Never render or save a file."""
from render_profile import compare


BALANCED = {
    "cycles.samples": 64,
    "cycles.use_adaptive_sampling": True,
    "cycles.adaptive_min_samples": 8,
    "cycles.adaptive_threshold": 0.02,
    "cycles.use_denoising": True,
    "cycles.denoiser": "OPENIMAGEDENOISE",
    "cycles.denoising_prefilter": "ACCURATE",
    "cycles.denoising_input_passes": "RGB_ALBEDO_NORMAL",
    "cycles.tile_size": 512,
    "render.use_persistent_data": False,
}


def audit(scene, *, constrained=False):
    """Report differences as property names mapped to (current, target) pairs."""
    if scene.render.engine != "CYCLES":
        raise ValueError(f"Expected CYCLES, found {scene.render.engine}. Use its native baseline.")
    targets = {"renderer": "CYCLES", **BALANCED}
    if constrained:
        threads = scene.render.threads if scene.render.threads_mode == "FIXED" else 2
        targets.update({
            "cycles.device": "CPU",
            "cycles.denoising_use_gpu": False,
            "render.threads_mode": "FIXED",
            "render.threads": min(threads, 2),
        })
    actual = {"renderer": scene.render.engine}
    for key in targets.keys() - {"renderer"}:
        group, name = key.split(".")
        actual[key] = getattr(getattr(scene, group), name)
    return compare(targets, actual)


def apply(scene, *, status=None, constrained=False):
    """Apply the reported changes to one editable scene in memory."""
    if status != "editable" or scene.get("cgpilot_locked") or not scene.is_editable:
        raise PermissionError("This shot is locked or unconfirmed. Use audit() only.")
    changes = audit(scene, constrained=constrained)
    for key, (_, value) in changes.items():
        group, name = key.split(".")
        setattr(getattr(scene, group), name, value)
    return changes
