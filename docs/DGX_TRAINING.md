# Train SkinDiseaseAI on DGX through SSH

Prepared 2026-12-05 after the user selected SSH/terminal access. GPU model, driver, host, scheduler, assigned GPU and persistent-storage path are not yet supplied. No DGX connection, installation or training has been executed. This guide continues the previously approved E1-E4 training scope; it does not approve Phase 8, deployment or mobile work.

## 1. Confirm access and GPU allocation

Ask the college for its SSH hostname, username, VPN/SSH-port instructions, persistent project-storage location and GPU allocation procedure. Use its provided login command. For a standard SSH connection from Windows PowerShell:

```powershell
ssh YOUR_USERNAME@DGX_HOST
```

Replace the uppercase placeholders. Enter passwords privately at the terminal prompt. In the SSH terminal, collect:

```bash
hostname
uname -m
python3 --version
nvidia-smi
command -v sbatch
```

A missing `sbatch` alone does not prove that unrestricted GPU use is allowed. Confirm whether this is a login node, an allocated compute node or a directly assigned DGX. Run GPU checks/training only where the college permits GPU use. If the login node has no `nvidia-smi`, run it within the college's GPU allocation instead.

The current trainer uses one CUDA GPU and trains E1, E2, E3 and E4 sequentially. Multiple-GPU/distributed training is not implemented. Preserve scheduler-assigned GPU visibility. For direct access, use only the GPU assigned by the administrator; do not assume GPU 0 is free.

## 2. Transfer the complete training package

On your Windows computer, the required file is:

```text
C:\Users\ATUL KUMAR AGRAHARI\OneDrive\Desktop\Major Project\SkinDiseaseAI\artifacts\training-package\SkinDiseaseAI-all-models-training.zip
```

It is about 2.97 GB and contains original dataset archives, frozen manifests, ImageNet initialization, code/configs and resumable launchers. The separate account-handover source ZIP and a GitHub clone do not contain these private training assets.

In Windows PowerShell, replace the destination with the existing persistent directory assigned to you:

```powershell
cd "C:\Users\ATUL KUMAR AGRAHARI\OneDrive\Desktop\Major Project\SkinDiseaseAI"
scp ".\artifacts\training-package\SkinDiseaseAI-all-models-training.zip" YOUR_USERNAME@DGX_HOST:/ASSIGNED/PERSISTENT/DIRECTORY/
scp ".\artifacts\training-package\transfer-receipt.json" YOUR_USERNAME@DGX_HOST:/ASSIGNED/PERSISTENT/DIRECTORY/
```

Use the college's transfer host/port/VPN instructions if they differ from ordinary SSH. For unreliable transfers, an administrator-supported SFTP client with resume support is an alternative.

In the SSH terminal, enter that directory, check space, compare the ZIP hash with the receipt, and extract once into a new directory:

```bash
cd /ASSIGNED/PERSISTENT/DIRECTORY
df -h .
sha256sum SkinDiseaseAI-all-models-training.zip
cat transfer-receipt.json
mkdir SkinDiseaseAI-dgx-run
cd SkinDiseaseAI-dgx-run
python3 -m zipfile -e ../SkinDiseaseAI-all-models-training.zip .
cd SkinDiseaseAI
python3 train.py --check-package
```

Stop if the hash differs, files are missing or the package check fails. Keep at least 20 GiB free after extraction for images/checkpoints/results; more space is preferable. Do not extract again over an existing run or modify shipped source/configs during resume.

## 3. Set up a compatible Python environment

The bundled setup targets Linux x86-64, with Python 3.11 recommended, torch 2.9.1 and torchvision 0.24.1. Its default CUDA wheel index is CUDA 12.6:

```bash
bash setup_training.sh
```

Run that only after confirming the default build supports the actual GPU and driver, on a node permitted to install packages. PyTorch also publishes CUDA 12.8 and 13.0 builds for these same versions. For example, if the administrator confirms CUDA 12.8 is appropriate, select it without editing the hash-checked setup script:

```bash
TORCH_INDEX_URL=https://download.pytorch.org/whl/cu128 bash setup_training.sh
```

Choose one compatible environment before the first experiment. Do not install all variants or change packages during resume. A CUDA label in `nvidia-smi` alone does not verify that the installed PyTorch supports the GPU.

For Blackwell GPUs, DGX Spark/ARM (`aarch64`), or a required container environment, first confirm the supported environment with the administrator. Do not assume the default x86-64/CUDA 12.6 recipe applies. NVIDIA supplies GPU-enabled PyTorch containers, but container access, tag, host driver, architecture and project dependencies must match. Avoid changing shared system Python or drivers. If the college supplies a compatible environment, pass its Python via `PYTHON_BIN=/absolute/path/to/python bash run_training.sh ...` rather than running the bundled installer. Use the same environment for every stage and resumed job.

Setup requires permitted package-network access or an administrator-provided wheelhouse/environment. Dataset and ImageNet downloads are included in the package, so those do not need network access during training.

## 4. Verify, save one epoch, then finish

Inside your assigned GPU allocation, using the bundled environment:

```bash
.venv-hpc/bin/python -c "import torch, torchvision; print('torch:', torch.__version__, 'torchvision:', torchvision.__version__, 'CUDA runtime:', torch.version.cuda); assert torch.cuda.is_available(), 'CUDA is unavailable'; print('GPU:', torch.cuda.get_device_name(0)); x=torch.ones(1, device='cuda'); print(x + x)"
bash run_training.sh --smoke-only
```

Stop and share the error if either fails. Smoke testing checks all four architectures, real input batches and checkpoint reload; it does not establish research accuracy.

When smoke testing passes, verify one saved E1 epoch:

```bash
bash run_training.sh --epochs-this-session 1
```

Review `artifacts/training/E1-seed42/` for `last.pt`, history/status and the log. Then resume the same output directory and environment:

```bash
bash run_training.sh
```

The workflow resumes saved epochs, finishes E1-E4, fixes validation-based selection, evaluates held-out test data and exports the selected hybrid. An interrupted epoch may repeat. Do not launch concurrent workflows against the same output directory. Use the scheduler, or an approved `tmux` session on a directly assigned DGX, for long jobs; closing an ordinary SSH session can interrupt a foreground process.

If the college uses Slurm, submit from the extracted project directory with its actual account/partition settings. The template requests one GPU, four CPUs, 32 GiB host RAM and 24 hours; the college may require different requests. With required site options supplied before the script name:

```bash
sbatch submit_slurm.sh --smoke-only
```

Wait for completion and review its scheduler log before submitting:

```bash
sbatch submit_slurm.sh --epochs-this-session 1
```

After that job completes successfully, submit the full continuation:

```bash
sbatch submit_slurm.sh
```

Do not run direct training on a login node or submit these jobs concurrently. Use the college's Slurm wrapper if it requires modules/containers or different resource syntax.

## 5. Keep and return the results

Keep the complete `artifacts/training/` directory, including logs, GPU/software evidence, E1-E4 checkpoints and evaluations, `comparison.json`, `validation_selection.json`, `suite_status.json` and `selected-hybrid/`. A completed run must be checked from actual outputs; upload or elapsed time alone is not evidence.

After training has stopped, from the extracted project directory:

```bash
tar -czf SkinDiseaseAI-training-results.tar.gz artifacts/training
sha256sum SkinDiseaseAI-training-results.tar.gz
```

Download that private archive using SFTP or `scp` from Windows. Preserve the server copy until local integrity and artifact review pass. Do not publish data-bearing archives, model weights or image-level results to the public repository. Real-model application acceptance and scoped Grad-CAM validation remain later evidence checks; the training package does not include Grad-CAM.

Further project instructions: `TRAINING_PACKAGE.md`, `TRAINING_VALIDATION.md` and `SUPERCOMPUTER_BEGINNER_GUIDE.md`.

Official sources checked 2026-12-05:

- [PyTorch version-specific installation commands](https://pytorch.org/get-started/previous-versions/#v291)
- [NVIDIA: running PyTorch containers](https://docs.nvidia.com/deeplearning/frameworks/pytorch-release-notes/running.html)
- [NVIDIA: container hardware and driver compatibility notes](https://docs.nvidia.com/deeplearning/frameworks/pytorch-release-notes/rel-26-11.html)
- [Slurm sbatch arguments and options](https://slurm.schedmd.com/sbatch.html)
