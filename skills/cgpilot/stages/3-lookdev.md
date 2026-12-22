# Stage 3 · Lookdev

Materials and final light together. Runs alongside Rig once Models passes.

1. [References first](../references/gates.md#references-first): photos of each hero material in similar light, and light for the time of day, weather and practical sources.
2. Fix the [view transform and exposure](../references/rendering.md#color) first. They stay the same through Finish.
3. Build materials for the [final renderer](../references/rendering.md) from [downloaded PBR](../references/assets.md#source-order) and HDRIs where they fit. Check maps, scale and color spaces from [sourcing](../references/assets.md#import-and-validate).
4. Light with motivation from [camera and light](../references/cinematography.md). For references, follow [light and atmosphere](../references/direction.md#light-and-atmosphere).
5. Render a beauty per key frame in the final renderer and [asset stills](../references/review.md#standalone-asset-stills) for hero surfaces.

## Gate · full depth

Plan evidence with `stage.py plan "$ROOT" lookdev --hero <hero names> --zone <IDs> --frames <key beats>`, with the [zones](../references/gates.md#zones) from Models plus atmosphere where it reads. Crops are full-density at delivery size. `reference_compare.png` puts each beauty and material crop beside its reference.

Review: Reviewer, the reference first, then separate scored decisions on `frame`, `light`, `materials` and each zone. Show the artist the comparison. Geometry decisions carry forward unless the beauty reveals a new defect; route that to Models. Then [the gate](../references/gates.md#run-a-gate).
