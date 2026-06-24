import torch

print("Loading model...")

obj = torch.load(
    "./models/best_text_model.pth",
    map_location="cpu",
    weights_only=False
)

print("SUCCESS")
print(type(obj))