# Visual presentation examples

These are original conventional Blender illustrations made for the Zark Animation Studio README. They show a possible character-design and camera-layout workflow. They are not finished feature-film frames, approved production assets, or proof of autonomous character creation by the installed skill.

- `character-design.png`: four camera views of the same editable courier-ant model and its palette.
- `shot-layout.png`: wide, medium and close camera studies of that model in one miniature environment.
- `scene-result.png`: a rendered scene with lighting, materials and depth of field.
- `studio-overview.svg` and `production-workflow.svg`: explanatory diagrams.
- `build_visual_demo.py`: source script that constructs and renders the scene using editable Blender meshes, curves, materials, lights and cameras. It uses no image-generation service.

Run the source with Blender 4.3.2 or a compatible version:

```text
blender -b --python docs/presentation/build_visual_demo.py -- --output /chosen/new/demo-folder
```

The script writes the original scene renders and an editable `.blend` file to the output folder. Presentation labels and contact-sheet assembly were added separately. The demo uses a simple procedurally modeled character; it has no production facial rig, animation performance, dialogue or tested lip sync. The pictures are examples created for the documentation, not a representation that the core skill supplies finished film art automatically.

The public homepage update only changes documentation and examples. v4 implementation remains on `feature/studio-v4` for review.
