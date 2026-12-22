# Stage 2 · Models

Fill the layout with real geometry. Keep the rough light on and judge every batch in the shot.

1. [References first](../references/gates.md#references-first): for each hero, photos from several sides, drawings and real dimensions. Compare every listing and model against them.
2. [Source](../references/assets.md#source-order) models and PBR, clear [rights](../references/rights.md) per asset and download the free choices yourself. Model only the gaps, following [modeling for the shot](../references/modeling.md).
3. Spend detail by importance from `elements.md` and the closest view.
4. Carry the Layout light and base materials. After each batch of assets render the [look frame](../references/gates.md#look-frame) again, place it beside the reference and fix its weakest area first. Refine materials and final light at Lookdev.
5. Finish UVs with even [texel density](../references/assets.md#selective-map-upgrades) for the closest view on every textured mesh. For anything that deforms, finish clean deforming topology. Topology and UVs lock at handoff.

## Review

Plan evidence with `stage.py plan "$ROOT" models --hero <IDs> --zone <IDs> --frames <key beats>`. [Zones](../references/gates.md#zones) cover every noticeable area outside the heroes. Use unique IDs from `elements.md` or `--no-heroes` for an explicitly empty inventory. Capture six fixed views and wireframe per hero. `reference_compare.png` puts each hero beside its reference from the matching side. Tile the angles with `stage.py sheets "$ROOT" models`. Write `manifest.json` with [manifest.py](../scripts/manifest.py).

[Review](../references/review.md#independent-model-review) in order. Require exact subjects before the colon: `reference`, blind `completeness`, a scored `frame`, then each planned hero and zone with its score. Verify coverage before [advancing](../references/gates.md#run-a-gate).
