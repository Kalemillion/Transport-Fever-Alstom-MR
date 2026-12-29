# 3D model of the MR3V, MR6V and MRV

*[Français](LISEZMOI.md) · English*

The trains of the Transport Fever 3 mod at their finest level of detail, for use in other software.

| File | Content | Length | Triangles |
|---|---|---|---|
| `MR3V.glb` | 3-car train | 54 m | 155,158 |
| `MR6V.glb` | 6-car train | 108 m | 289,198 |
| `MRV.glb` | 3-car train | 46.12 m | 140,415 |
| `mr_extremite.glb`, `mr_motrice.glb`, `mr_remorque.glb` | MR3V and MR6V cars: end, motor, trailer | 18 m | 44,146 to 55,506 |
| `mrv_extremite.glb`, `mrv_remorque.glb` | MRV cars: end, trailer | 15.64 and 14.85 m | 50,988 and 38,439 |
| `alstom_mr.blend` | Everything, one collection per train and per car | | |

- Binary glTF 2.0, textures included, in metres, scale 1. Lengths are those used in the game, couplers not counted.
- Blender: open `alstom_mr.blend` (version 5.3) and show the collection you want; only the MR6V is visible at first. Z up, top of rail at 0, front towards +X.
- Each door leaf, bogie and wheelset is a separate object with its own pivot.
- Doors closed, bellows straight, white lights at the front and red at the rear. White lights on single cars.
- Lit surfaces are emissive materials: no lamps are exported.

Left out: animations, wear, recolouring, sounds and distant levels of detail. Checked in Blender only.

To rebuild: `python outils/mod/export_3d.py`, after building the mod. Rights: see the [README](../README.en.md#rights).
