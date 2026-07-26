# What's Changed

- Add Cellpose 0-2mm model using PyTorch + SAM2 (Meta's Segment Anything Model 2)
  - Model weights not included due to file size (1.19GB exceeds GitHub limit)
  - Place cellpose_model_weights and config.json into models/oyster_cellpose_0-2mm/ manually
  - See README for instructions
- Add StarDist 0-2mm model for CPU users
- All 4 built-in models now load automatically – no file browsing required
- Add full NVIDIA CUDA GPU support with CPU/GPU switching via dropdown
- Add live GUI progress bar during prediction
- Add terminal progress bar (tqdm) for developer monitoring
- Fix GPU/CPU model cache bug – switching devices no longer loads stale model
- Model settings and parameters now persist when switching between images
- CPU thread optimisation using all available cores
- Update README with model selection guide, GPU setup, Cellpose weights instructions
