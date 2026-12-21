# Body mechanics

## Anatomy and joint limits

When choosing or reusing a rig, try the same demanding transition on each candidate with its actual skin, clothing and footwear. Compare range, contact, volume and evaluation cost. Prefer the lightest rig that preserves the action in the shot.

[Review](../team.md#motion-review) critical poses and transitions at blocking, after changes and before approval, including stills. Match species, build, action and style.

1. Trace the spine and relevant joint chains through each contact. Check side, proportions, axes and bend direction. Verify palm, thumb and knuckles. Separate forearm twist from wrist flexion and lateral deviation. Check the supporting side before judging the free limb.
2. On editable rigs verify or set reversible limits per local axis from neutral. Source anatomical ranges, label estimates and separate action-specific limits. Test both sides through combined rotations, overreach and return. Move the body or target when reach runs out.
3. Check [skin weights](#skin-weights) on rig changes or suspect deformation. Inspect the deformed mesh from the shot and a second angle. After retargeting, IK and secondary motion, compare evaluated joints with targets and limits, including between keys. At bends and reversals check flips, collapse and segment lengths. Isolate unintended stretch or inherited scale before retiming.
4. Track contact patches relative to their supports through loading and release. Distinguish intended roll, slide or compression from gaps, drift and penetration. Check the entire limb and carried objects against nearby obstacles. Sample close passes more densely. Block with true-scale proxies, then verify final surfaces.

Report the worst frame and deviation. Fix and recheck the transition before proceeding.

## Skin weights

On new, imported or edited rigs, inspect bone influences and corrective masks around affected joints, including skinned clothing. Check for unweighted vertices, stray influences and abrupt falloff. Where normalization applies, run [preflight.weights](../../scripts/preflight.py) on active deform weights. Use `ranges` for measured joint angles and signed gaps against approved tolerances. Report sample coverage. Follow soft tissue transitions and preserve rigid attachments.

Compare base skinning with the final surface up close at rest, through combined bend and twist, and on release. Check both views between keys for pinching, sliding and lost volume. Isolate the responsible layer, adjust locally and recheck adjacent poses and loaded contacts.

Test [self-contact](validation.md#motion-evidence) even with normalized influences.
