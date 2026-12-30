<div align="center">

# 🔐 SVD-Vault
### Image Encryption, Cryptographic Signing & Integrity Verification Suite

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-Dark_UI-1F6AA5?style=for-the-badge)
![Event](https://img.shields.io/badge/Research_Day_15-Cairo_University-0A66C2?style=for-the-badge)

*Built for **Research Day 15** — Faculty of Engineering, Cairo University (CUFE)*

</div>

---

## 📖 Overview

**SVD-Vault** is a desktop image security and integrity verification suite built in Python. By combining **Singular Value Decomposition (SVD)** from Linear Algebra with **SHA-256 cryptographic hashing** and **Quantization Index Modulation (QIM)**, SVD-Vault lets a sender simultaneously **scramble (encrypt)** an image and **embed a tamper-evident signature** bound to a secret passphrase.

On the receiving end, only a holder of the exact passphrase can verify the image's authenticity, detect any unauthorized modification, and mathematically restore the original photo.

---

## ✨ Key Features

- **Visual Image Scrambling via SVD Sign-Flipping:** Scrambles color (RGB/BGR) and grayscale images in the singular-value domain using a key-derived pseudorandom sign matrix.
- **Tamper-Evident QIM Signature:** Embeds a deterministic SHA-256 signature directly into the dominant singular value ($\sigma_1$) of each channel.
- **Automatic Tamper & Wrong-Key Detection:** Recomputes the embedded checksum on verification and flags tampered files or incorrect passphrases immediately.
- **Lossless 32-bit Float TIFF Export:** Preserves exact floating-point singular values during transport so decryption restores the original image cleanly.
- **Modern Dark-Mode Desktop GUI:** Clean two-tab interface (**Sender / Encrypt** & **Receiver / Verify**) built with `CustomTkinter`, complete with live image previews and execution-time reporting.
- **Full Format & Path Support:** Handles PNG, JPEG, and TIFF images (including alpha-channel conversion and Unicode file paths).

---

## 🧮 Mathematical Foundation

For each color channel matrix $A \in \mathbb{R}^{m \times n}$, SVD-Vault computes the reduced Singular Value Decomposition:

$$A = U \Sigma V^T$$

### 1. Sender — Signing & Scrambling
1. **Key-Derived QIM Signature:** A passphrase $k$ is hashed with SHA-256 to produce a remainder signature in $[50, 450)$:
   $$s(k) = \left(\text{SHA-256}(k) \bmod 400\right) + 50$$
   The dominant singular value $\sigma_1$ is quantized with step $\Delta = 500$ to embed $s(k)$:
   $$\sigma_1' = \left\lfloor \frac{\sigma_1}{\Delta} \right\rfloor \cdot \Delta + s(k)$$
2. **Cryptographic Sign-Flipping ($C$-Matrix):** A deterministic pseudorandom vector $C \in \{-1, +1\}^r$ is generated from $\text{SHA-256}(k)$ and applied element-wise to the singular values:
   $$\Sigma_{\text{enc}} = \Sigma' \odot C, \qquad A_{\text{enc}} = U \operatorname{diag}(\Sigma_{\text{enc}}) V^T$$
3. The resulting floating-point matrix $A_{\text{enc}}$ is saved as a lossless 32-bit float `.tiff` file.

### 2. Receiver — Verification & Restoration
1. Recomputing SVD on the received image $A_{\text{enc}}$ yields non-negative singular values $\tilde{\Sigma}$, naturally stripping the sign flips while keeping $\sigma_1'$ intact.
2. **Integrity Check:** Extracts $\hat{s} = \tilde{\sigma}_1 \bmod \Delta$ across all channels and compares $|\hat{s} - s(k)|$. If the mean error is below the tolerance threshold (`2.5`), the image is verified as authentic; otherwise, tampering or a wrong key is reported.
3. **Decryption:** Re-applying the key-derived $C$-matrix restores the original sign alignment and reconstructs the original image, ready to export as `.tiff`, `.png`, or `.jpg`.

---

## 🔄 Workflow

```mermaid
flowchart LR
    A["Original Image"] --> B["Channel Split + SVD"]
    K["Secret Passphrase"] --> H["SHA-256"]
    H --> Q["QIM Signature on σ₁"]
    H --> C["Sign-Flip Matrix C ∈ {-1, +1}"]
    B --> Q --> C --> E["Encrypted 32-bit TIFF"]
    E --> V["Receiver SVD + Checksum"]
    K --> V
    V -- "Valid (err < 2.5)" --> R["Restored Original Image"]
    V -- "Invalid" --> X["Denied: Tampered / Wrong Key"]
```

---

## 🛠️ Tech Stack

| Component | Technology |
| :--- | :--- |
| Language | Python 3.8+ |
| Linear Algebra | NumPy (`numpy.linalg.svd`) |
| Image Processing | OpenCV (`cv2`), Pillow (`PIL`) |
| Cryptography | `hashlib` (SHA-256) |
| Desktop UI | `CustomTkinter` + `tkinter` |

---

## 🚀 Getting Started

### Prerequisites
Make sure you have **Python 3.8+** installed.

### Installation

```bash
git clone https://github.com/Youssef9151/SVD-Vault.git
cd SVD-Vault
pip install customtkinter pillow numpy opencv-python
```

### Run the Application

```bash
python Research_day.py
```

---

## 📌 How to Use

### 1. Sender (`1. Sender (Encrypt)` Tab)
1. Enter your secret passphrase in **Enter Key**.
2. Click **Upload Image** and select any image (`.png`, `.jpg`, `.tiff`).
3. Click **Sign Color Image** to embed the signature and scramble the image.
4. Click **Download Signed Image** to export the encrypted `.tiff` file.

### 2. Receiver (`2. Receiver (Verify)` Tab)
1. Enter the shared passphrase in **Enter Key**.
2. Click **Upload Received Image** and select the received `.tiff` file.
3. Click **Verify Color Image**:
   - **✅ Valid Signature:** Click **Download Original Photo** to save the restored image (`.tiff`, `.png`, or `.jpg`).
   - **❌ Tampered or Wrong Key:** Verification is rejected and download stays locked.

---

## 📂 Project Structure

```text
SVD-Vault/
├── Research_day.py                     # Main CustomTkinter GUI & SVD encryption/verification engine
├── docs/
│   ├── SVD-Vault-Report.docx           # Full Research Day 15 technical report (EigenSec / SVD-Vault)
│   └── SVD-Vault-Presentation.pptx     # Research Day 15 presentation slides
└── README.md                           # Project documentation
```

---

## 📄 Documentation & Presentation

- 📘 **Technical Report:** [SVD-Vault-Report.docx](docs/SVD-Vault-Report.docx) — Full literature review, mathematical formulation, tampering simulation, and quantitative evaluation (PSNR, SSIM, NPCR, UACI, execution latency).
- 📊 **Presentation Slides:** [SVD-Vault-Presentation.pptx](docs/SVD-Vault-Presentation.pptx) — Research Day 15 presentation deck.

---

## 🏆 Competition & Team

Developed for **Research Day 15** — **Faculty of Engineering, Cairo University (CUFE)**.

- **Supervisor:** Dr. Samah El-Shafiey El-Tantawy
- **Team Members:** Anton Azer Nemr, Fatma Eid Abd Eltawab, Karen Adel Reyad, Mostafa Hany Mohamed, Moaz Amr Mohamed, Yassen Mohamed Abdelaty, Yehia Mahmoud Yehia, Youssef Hesham Mohamed
