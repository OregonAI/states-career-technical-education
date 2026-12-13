type: Added

`.github/workflows/image.yml` builds this corpus's `Dockerfile` in CI and pushes `ghcr.io/oregonai/states-career-technical-education-mcp:<full sha>` for the home k3s cluster, as the other corpora do (issue #22). It calls `OregonAI/.github`'s `build-image.yml` after `ci` passes on a push to main, or by hand for a given commit. `tests/test_image_workflow.py` pins the trigger to `ci.yml`'s name, the image name and the promotable tag. No image has been built yet.
