import torch

print("CUDA available:", torch.cuda.is_available())
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None")

from cellpose import models

m = models.CellposeModel(
    gpu=True,
    pretrained_model=r"C:\Users\Asads\Downloads\oyster_0_2mm_cellpose 1\oyster_0_2mm_cellpose\cellpose_model_weights"
)
print("Model device:", next(m.net.parameters()).device)
