# 🎵 Gesture Music Wheel

A real-time gesture-controlled virtual musical instrument built using **Python**, **OpenCV**, **MediaPipe**, and **FluidSynth**.

Instead of using a physical keyboard or MIDI controller, this application allows users to perform music entirely through hand gestures. One hand selects the musical note, while the other selects the chord quality, enabling expressive, touch-free chord generation in real time.

---

## 📸 Demo

> Add your demo video or GIF here after uploading.

![Demo](assets/demo.gif)

Or view the full demonstration:

https://www.linkedin.com/in/YOUR-LINKEDIN

---

## ✨ Features

- 🎹 Real-time gesture-controlled musical instrument
- ✋ Dual-hand tracking using MediaPipe
- 🎼 Left hand selects the root note
- 🎵 Right hand selects the chord type
- 🎧 Real-time MIDI playback using FluidSynth
- ⚡ Low latency audio response
- 🎯 Gesture stabilization to reduce accidental note changes
- 🎨 Interactive circular UI for note and chord selection

---

## 🎼 Supported Chords

- Major
- Minor
- Major 7
- Minor 7
- Dominant 7
- Suspended 2
- Suspended 4
- Diminished
- Augmented
- Power Chord (5)

---

## 🛠 Tech Stack

- Python
- OpenCV
- MediaPipe Tasks API
- FluidSynth
- MIDI
- Computer Vision

---

## 📂 Project Structure

```
gesture-music-wheel/
│
├── gesture_music_wheel.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
│
└── assets/
    ├── screenshot1.png
    ├── screenshot2.png
    └── demo.mp4
```

---

## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/gesture-music-wheel.git
```

Move into the project folder

```bash
cd gesture-music-wheel
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## 📥 Required Files

This project requires two external files that are **not included** in the repository due to licensing and file size.

### MediaPipe Hand Landmarker

Download:

https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker

Place the downloaded file in your project folder and update the path inside:

```python
model_asset_path = "hand_landmarker.task"
```

---

### GeneralUser GS SoundFont

Download:

https://schristiancollins.com/generaluser.php

Place the `.sf2` file in your project folder and update:

```python
sfid = fs.sfload("GeneralUser-GS.sf2")
```

---

## ▶️ Running the Project

```bash
python gesture_music_wheel.py
```

---

## 🎮 Controls

### Left Hand

Controls the **root note**.

```
C
C#
D
D#
E
F
F#
G
G#
A
A#
B
```

### Right Hand

Controls the **chord quality**.

```
Major
Minor
Maj7
m7
7
Sus2
Sus4
Dim
Aug
5
```

---

## 🧠 How It Works

1. Webcam captures live video.
2. MediaPipe detects both hands.
3. Left hand selects the musical note.
4. Right hand selects the chord type.
5. The application converts the gesture into MIDI notes.
6. FluidSynth plays the corresponding chord in real time.

---

## 🎯 Future Improvements

- Multiple instrument selection
- Recording and playback
- MIDI export
- Sustain pedal gesture
- Velocity control
- Dynamic octave shifting
- Improved graphical interface
- Web version

---

## 📷 Screenshots

### Main Interface

![Interface](assets/screenshot1.png)

### Chord Selection

![Chord](assets/screenshot2.png)

---

## 👨‍💻 Author

Kalash Jain

Computer Engineering Student

Interested in:

- Computer Vision
- Artificial Intelligence
- Human-Computer Interaction
- Music Technology

LinkedIn:

https://linkedin.com/in/YOUR-LINKEDIN

GitHub:

https://github.com/YOUR_USERNAME

---

## ⭐ If you like this project...

Please consider giving the repository a ⭐ on GitHub.
