# 🔩 Screw Defect Instance Segmentation Dataset
A high-quality, polygon-annotated dataset specifically curated for training instance segmentation (YOLOv8-Seg/YOLO11-Seg) models to identify manufacturing defects in screws.

---

## 📌 Official GitHub Repository (Working Model)
> [!IMPORTANT]
> **🚀 Working Model, Real-Time Tracking, and HMI deployment:**
> Access the complete project source code, inference pipeline, Kalman-filter trackers, and the industrial HMI web application here:
> **🔗 [GitHub Repository](https://github.com/MahboobXworld/screw-defect-detection-hmi)**

---

## 📖 Overview
In automated manufacturing and smart factory assembly lines, micro-defects in fastening hardware (like screws) can lead to catastrophic structural failures. This dataset provides high-fidelity, industrial-grade screw inspection images complete with **polygon-based instance segmentation masks**. 

Unlike simple bounding box datasets, polygon annotations map the exact contour of defects (head deformations, thread wear, neck cracks, tip damage) and the normal parts of the screw. This allows computer vision engineers to train models for **defect localization, classification, and precise area calculation**.

- **Total Images**: 737
- **Annotations**: YOLO Segmentation format (polygon vertices)
- **Annotation Tool**: Label Studio
- **Domain**: Smart Manufacturing, Quality Assurance, Industrial Automation

---

## 📂 Dataset Split Statistics
The dataset is pre-split into standard training, validation, and test partitions (80/10/10 split ratio) to ensure reproducible benchmarks:

| Split | Number of Images | Percentage | Annotation Format |
|---|---|---|---|
| 📁 **Train** | **515** | 70% | YOLO Segmentation (`.txt`) |
| 📁 **Validation** | **147** | 20% | YOLO Segmentation (`.txt`) |
| 📁 **Test** | **75** | 10% | YOLO Segmentation (`.txt`) |
| 📦 **Total** | **737** | **100%** | |

---

## 🏷️ Class Definitions & Labels
There are **5 classes** annotated in this dataset:

| Class ID | Class Name | Description | Key Features / Look-for |
| :---: | :--- | :--- | :--- |
| **0** | `defect_screw` | Structural or cosmetic defects on the screw head. | Cracks, wear, deformation, or off-center drive holes. |
| **1** | `defect_screw` | Defects in the neck region. | Micro-fractures, thinning, or burrs where the head meets the shank. |
| **2** | `screw` | Healthy / Defect-free screw. | Baseline for normal screw geometry. |
| **3** | `defect_screw` | Damage to the helical thread. | Worn, flattened, or stripped threads, thread pitch errors. |
| **4** | `defect_screw` | Damage or malformations at the screw tip. | Blunt tips, broken ends, or deformed entry threads. |

---

## 🛠️ Dataset Directory Structure
```text
dataset/
├── data.yaml            # YOLO dataset configuration
├── classes.txt          # Class names list
├── notes.json           # Detailed category metadata (Label Studio export)
├── split_dataset.py     # Script to split raw images and labels (80/10/10)
├── images/
│   ├── train/           # 499 training images
│   ├── val/             # 62 validation images
│   └── test/            # 63 test images
├── labels/
│   ├── train/           # 499 training polygon labels
│   ├── val/             # 62 validation polygon labels
│   └── test/            # 63 test polygon labels
├── videos/              # Conveyor-belt validation videos for HMI testing
│   ├── VID_1.mp4
│   ├── VID_2.mp4
│   ├── VID_3.mp4
│   ├── VID_4.mp4
│   └── VID_5.mp4
└── YOLOv8_Edge_Deployment/ # Pre-trained models and training artifact run
    ├── best_yolov8s_seg.onnx  # FP32 ONNX model for standard inference
    ├── best_int8.onnx         # Quantized INT8 ONNX model for edge CPUs
    └── runs/segment/Edge_Defect_Inspection/yolov8s_seg_run/
        ├── weights/
        │   ├── best.pt  # PyTorch best weights
        │   └── last.pt  # PyTorch last weights
        ├── confusion_matrix.png
        ├── results.csv  # Detailed training log per epoch
        └── ...          # Precision-recall curves, batch predictions
```

---

## 🚀 Pre-trained Edge Models & Deployment
To facilitate immediate deployment and testing, the dataset includes pre-trained model weights and deployment-ready formats in the `YOLOv8_Edge_Deployment/` directory.

### 📊 Training Run Summary
A YOLOv8s-seg (small size, balanced for edge device speed & accuracy) model was trained on this dataset with the following configuration:
* **Input Image Size**: 640x640 pixels
* **Total Epochs**: 146 (early stopping triggered at patience 30)
* **Optimizer**: AdamW
* **LR Schedule**: Cosine annealing

### 📈 Validation Metrics (Epoch 146)
The model achieves high precision and localization accuracy, suitable for industrial quality control:

| Task Type | Precision | Recall | mAP50 | mAP50-95 |
| :--- | :---: | :---: | :---: | :---: |
| 📦 **Box (Detection)** | **90.43%** | **85.92%** | **88.99%** | **61.91%** |
| 🪡 **Mask (Segmentation)** | **88.74%** | **85.23%** | **88.23%** | **51.95%** |

### 📦 Available Formats
1. **PyTorch weights (`best.pt`, `last.pt`)**: Located inside `runs/segment/.../weights/`, ideal for fine-tuning or running Python evaluation pipelines.
2. **Standard ONNX (`best_yolov8s_seg.onnx`)**: Exported FP32 ONNX model compatible with OpenCV DNN, TensorRT, and other standard runtimes.
3. **Quantized INT8 ONNX (`best_int8.onnx`)**: Edge-optimized ONNX model quantized to 8-bit integer precision. It significantly reduces latency and memory usage on CPU-only hardware, Raspberry Pi, and edge accelerators.

---

## 📹 Test & Validation Videos
The `videos/` directory contains **5 raw conveyor-belt inspection videos** (`VID_1.mp4` to `VID_5.mp4`).

* **Purpose**: These videos represent realistic, high-throughput manufacturing feeds of screws moving across camera frames.
* **Use Cases**:
  - Testing real-time inference speed.
  - Verifying object tracking algorithms (e.g., Kalman Filter, BoT-SORT) to ensure screws are tracked across frames and not double-counted.
  - Feeding live simulation streams to an industrial HMI/dashboard.

---

## 🎯 Annotation Format (YOLO Segmentation)
Annotations follow the standard Ultralytics YOLO Segmentation coordinate format:
```text
<class_id> <x1> <y1> <x2> <y2> ... <xn> <yn>
```
- Each row represents a single object instance.
- Coordinates are normalized between `0.0` and `1.0` relative to the width and height of the image.
- Example snippet:
  ```text
  1 0.6404 0.4307 0.6428 0.4584 0.6284 0.4626 0.5996 0.4648
  ```

---

## ⚙️ How to Train Your Model

### 1. Configuration (`data.yaml`)
Create or reference the `data.yaml` file:
```yaml
path: /kaggle/input/your-dataset-name-here # Update to your Kaggle input path
train: images/train
val: images/val
test: images/test

nc: 5

names:
  0: defect_screw
  1: defect_screw
  2: screw
  3: defect_screw
  4: defect_screw
```

### 2. Training with Ultralytics YOLO (Python)
Install Ultralytics:
```bash
pip install ultralytics
```
Then train using the Python API:
```python
from ultralytics import YOLO

# Load a pre-trained instance segmentation model (e.g. YOLO11n-seg or YOLOv8n-seg)
model = YOLO("yolo8n-seg.pt")

# Train the model
results = model.train(
    data="data.yaml",
    epochs=150,
    imgsz=640,
    batch=16,
    device=0  # Use 0 for GPU, or 'cpu'
)
```

### 3. Command Line Interface (CLI)
Or train directly from the terminal/Kaggle notebook cell:
```bash
yolo segment train model=yolo11n-seg.pt data=data.yaml epochs=100 imgsz=640 batch=16 device=0
```

---

## 💡 Key Applications
1. **Quality Inspection & Automation**: Real-time integration with conveyor belts and industrial HMIs.
2. **Defect Area Estimation**: Using polygon masks to calculate the exact percentage of defect area on a fastener.
3. **Active Learning**: Setting up edge pipelines that log low-confidence predictions to continually expand training datasets.

---

## 📜 Citation & License
If you use this dataset in a research paper, article, or academic project, please cite it:
```text
Screw Defect Detection Dataset (2026). 
YOLO Instance Segmentation Dataset for Smart Manufacturing and Quality Assurance.
```

**License**: Provided for research, educational, and developer validation purposes.