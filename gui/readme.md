How to run:
    Windows:
        To run the program, please execute run.bat as administrator. 
        If you don't have docker installed, this step will do so for you, and you will be prompted to restart your computer, this is a one time event
        
    Linux or Mac:
        To run the program, please give run.sh permissions by executing 'chmod +x run.sh', then execute './run.sh'. 
        If you don't have docker installed this step will do so for you, this is a one time event
        

Guide:
    - Please place any images you wish to enter into the program into the images folder contained in this folder
    - Please place any excel files you wish to enter into the program into the excel folder contained in this folder
    - Any files the program creates will output into the output folder contained in this folder





    # Oyster Seed Counter

---

## Table of Contents

- [How to Run](#how-to-run)
- [Folder Structure](#folder-structure)
- [Which Model to Use](#which-model-to-use)
- [Using the Application](#using-the-application)
- [GPU Setup](#gpu-setup)
- [Developer Setup](#developer-setup)
- [Troubleshooting](#troubleshooting)

---

## How to Run

### Windows

1. Right-click `run.bat` and select **Run as Administrator**
2. If Docker is not installed, the script will install it automatically
3. You will be prompted to **restart your computer** — this is a one-time event
4. After restarting, run `run.bat` again to launch the application

### Linux and Mac

1. Open a terminal in the project folder
2. Give the script permission to run:
```bash
chmod +x run.sh
```
3. Run the script:
```bash
./run.sh
```
4. If Docker is not installed, the script will install it automatically

Docker handles all dependencies automatically. You do not need to install Python or any packages manually.

---

## Folder Structure

Place your files in the correct folders before running the application:

| Folder | Purpose |
|---|---|
| `images/` | Place images you want to analyse here |
| `excel/` | Place any existing CSV or Excel files here |
| `output/` | All results and exports will appear here |

---

## Which Model to Use

### By Seed Size

| Seed Size | Model to Select |
|---|---|
| 0-2mm | `0-2mm` (StarDist) or `Cellpose 0-2mm` * |
| 2-4mm | `2-4mm model` |
| 4-6mm | `4-6mm model` |

* Requires model weights file — see [Cellpose Model Weights](#cellpose-model-weights)

### By Hardware

| Your Setup | Recommended Model | Speed |
|---|---|---|
| No dedicated GPU | `0-2mm`, `2-4mm model`, `4-6mm model` | ~11 minutes per image |
| NVIDIA GPU with GPU enabled | `Cellpose 0-2mm` | ~10 seconds per image |

**CPU users:** The `Cellpose 0-2mm` model takes over an hour on CPU. Use the `0-2mm` StarDist model instead — it is much faster and still produces good results.

**NVIDIA GPU users:** `Cellpose 0-2mm` with GPU enabled is the fastest and most accurate option.

---

## Using the Application

---

## Cellpose Model Weights

The `Cellpose 0-2mm` model weights file is too large to include in this repository (1.19GB). You will need to add it manually before using that model.

### Steps

1. Obtain the Cellpose weights file — contact the project team if you do not have it
2. Navigate to the `models/oyster_cellpose_0-2mm/` folder inside the project directory
3. Drag and drop **both files** into that folder:
   - `cellpose_model_weights` (the weights file)
   - `config.json` (already included — skip if present)

The folder should look like this when ready:
```
models/
└── oyster_cellpose_0-2mm/
    ├── cellpose_model_weights
    └── config.json
```

4. Restart the application if it was already running

The `Cellpose 0-2mm` option will now work normally from the Model Select dropdown.

> If the weights file is missing, the app will show an error message when you attempt to predict with `Cellpose 0-2mm`. All other models are unaffected.

### Step 1 — Load an Image

Click **Select an image** to load one or more images from the `images` folder. You can select multiple images at once.

### Step 2 — Select a Model

Use the **Model Select** dropdown to choose the appropriate model. Refer to [Which Model to Use](#which-model-to-use) above.

All built-in models (`0-2mm`, `2-4mm model`, `4-6mm model`, and `Cellpose 0-2mm`) load their settings automatically — no configuration is needed.

### Step 3 — (Optional) Custom Model Parameters

The parameter fields at the top of the application (Cellpose diameter, Flow threshold, Cellprob threshold, Min size, Cellpose device) are only relevant if you are loading **your own custom model** via the file explorer. These can be left as-is when using any of the built-in models.

### Step 4 — Predict

Click **Predict Brood Count**. A progress bar will show the status.

- The left panel shows your original image
- The right panel shows the annotated result with detected seeds highlighted
- The count appears once complete

### Step 5 — Export Results

| Button | Description |
|---|---|
| `Append to CSV File` | Add results to an existing CSV file |
| `Predict all and Export` | Run predictions on all loaded images and export |

Results are saved to the `output` folder.

### Navigation

- Use **Next** and **Prev** to move between loaded images
- Click the fullscreen button on either image for a detailed view
- Click **Clear all images** to start a fresh session

---

## GPU Setup

By default the application runs on CPU, which works well for the StarDist models. If you have an NVIDIA GPU and want to use `Cellpose 0-2mm` at full speed, GPU passthrough in Docker requires the following additional setup.

AMD GPUs on Windows and Mac are not supported — use CPU mode instead.

### Windows

1. Install the latest NVIDIA drivers:
   https://www.nvidia.com/Download/index.aspx

2. Enable WSL2 and install the NVIDIA Container Toolkit:
   https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

3. Select **GPU** from the **Cellpose device** dropdown in the app

### Linux

1. Install the NVIDIA Container Toolkit:
```bash
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```
2. Verify Docker can see your GPU:
```bash
docker run --rm --gpus all nvidia/cuda:12.1.0-base-ubuntu22.04 nvidia-smi
```
3. Select **GPU** from the **Cellpose device** dropdown in the app

### Mac

GPU acceleration is not available on Mac. Use the StarDist models (`0-2mm`, `2-4mm model`, `4-6mm model`) which run well on CPU.

---

## Developer Setup

For those who want to run or modify the code directly without Docker.

### Python Version

- Python 3.10, 3.11, or 3.12 are all supported
- Python 3.13 is not yet supported due to TensorFlow compatibility
- Download Python: https://www.python.org/downloads/
- Check **Add Python to PATH** during installation

### Setup Steps

1. Navigate to the project folder:
```bash
cd path/to/GUI-1.5
```

2. Windows only — allow scripts to run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

3. Create and activate a virtual environment:
```powershell
# Windows
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
```
```bash
# Linux and Mac
python3 -m venv .venv
source .venv/bin/activate
```
You should see `(.venv)` at the start of your terminal line.

4. Install PyTorch based on your GPU:

NVIDIA RTX 40xx or 30xx:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```
NVIDIA RTX 20xx or GTX 10xx:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```
No GPU / CPU only:
```bash
pip install torch torchvision torchaudio
```

5. Install remaining packages:
```bash
pip install -r requirements.txt
```

6. Run the application:
```bash
python src/main.py
```

Each time you open a new terminal you must activate the virtual environment again before running the app.

---

## Troubleshooting

### The app is very slow

- If using `Cellpose 0-2mm` on CPU — this is expected. Switch to the `0-2mm` StarDist model instead.
- If using any StarDist model — approximately 11 minutes per image on CPU is normal.
- Close other applications to free up memory.

### GPU selected but predictions are still slow

- Confirm your GPU is NVIDIA — AMD is not supported on Windows
- Make sure the GPU Docker setup steps have been completed
- Developer setup only — verify PyTorch can see your GPU:
```bash
python -c "import torch; print(torch.cuda.is_available())"
```
If this returns `False`, reinstall PyTorch using the correct CUDA command from the [Developer Setup](#developer-setup) section.

### Docker failed to install

- Windows: Make sure you are running `run.bat` as Administrator
- Linux and Mac: Make sure you ran `chmod +x run.sh` before `./run.sh`
- Install Docker Desktop manually: https://www.docker.com/products/docker-desktop/

---

## Support

For issues or questions, please open a GitHub Issue on this repository.