"""Run inside a GPU-enabled PyTorch runtime. This never falls back to CPU."""
import torch
if not torch.cuda.is_available():
    raise RuntimeError("No CUDA-compatible GPU exposed")
x=torch.ones((256,256),device="cuda",dtype=torch.float32)
answer=int((x@x).sum().item())
if answer!=16777216:
    raise RuntimeError("incorrect matrix result")
print(torch.cuda.get_device_name(0),flush=True)
print(f"MS_GPU_RESULT={answer}",flush=True)
