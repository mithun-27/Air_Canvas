---

# 📌 Air Canvas

Air Canvas is a **Python-based real-time drawing application** that lets you draw in the air using **hand gestures**. Powered by **OpenCV** and **MediaPipe**, this project tracks your hand via webcam and converts your finger movements into digital strokes on a virtual canvas.

---

## 🖼️ Project Screenshot

<img width="1918" height="1079" alt="image" src="https://github.com/user-attachments/assets/fd0e9198-03b4-40d7-83cb-bdf6b9b39704" />

---

<img width="1919" height="1069" alt="image" src="https://github.com/user-attachments/assets/7691c727-b851-473c-bea0-a28263c2e844" />


---

## 🚀 Features

✔ Draw in real-time using your **index finger**.
  
✔ Use gesture controls:

  * ✋ Index finger → draw
  * ✌️ Two fingers → move without drawing
  * ✊ Fist → stop drawing
    
✔ Multiple colors
  
✔ Eraser tool
  
✔ Split-view display with both camera feed and canvas


---

## 🧠 How It Works

Air Canvas uses computer vision techniques to:

1. Capture video frames from your webcam.
2. Detect your hand and track the movement of specific landmarks using **MediaPipe**.
3. Translate hand positions into *drawing points* on a virtual canvas.

This allows you to create drawings mid-air without touching your mouse, touchscreen, or stylus. ([GitHub][1])

---

## 🛠️ Installation

### ✅ Clone the repository

```bash
git clone https://github.com/mithun-27/Air_Canvas.git
cd Air_Canvas
```

---

### 📦 Install Dependencies

```bash
pip install -r requirements.txt
```

Or install libraries manually:

```bash
pip install opencv-python mediapipe numpy
```

---

## ▶️ How to Run

Launch the application with:

```bash
python air_canvas.py
```

---

## 📁 File Structure

```
Air_Canvas/
├── air_canvas.py
├── requirements.txt
└── README.md
```



---

## 🎨 Usage Tips

  ✔ Ensure your webcam is enabled.
  
  ✔ Draw with a **distinctive color marker** (hand with clear background).
  
  ✔ Good lighting improves accuracy.

---

## 📌 Requirements

* Python 3.x
* Webcam/Cam
* OpenCV
* MediaPipe
* NumPy

---

## 📌 Contributions

Want to add new features, improve performance, or fix bugs?
Feel free to **fork** the repo and submit a **Pull Request**!

---
