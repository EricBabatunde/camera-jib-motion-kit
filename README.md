# Camera Jib Motion Kit

Reverse-engineered parametric CAD (CadQuery → STEP AP214 for SolidWorks) of a church camera jib, built from video footage, plus a bolt-on motion-control kit that motorises the boom's pan and tilt.

- **`BLUEPRINT.md`**: the binding system architecture, phase plan and living state (decisions, open items, risks, results). Start here.
- **`CLAUDE.md`**: standing instructions for the AI assistant working on the project.
- **`build description.md`**: the original sub-assembly brief.

Source videos (`camera jib videos/`) and derived frames are deliberately not in git; see `.gitignore`.

## Layout (grows by phase)

```
cad/       params (dimensions.yaml, skeleton), lib, parts, assemblies, build_all.py
out/       STEP parts and assemblies, dimension log, SolidWorks Motion notes, sizing
work/      measurement tools and evidence (frames, proxies and COLMAP data are ignored)
control/   firmware and host software (Phase 8 onward)
docs/      phase and stage packages
```
