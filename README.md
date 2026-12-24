# Face Recognition Attendance System

A webcam recognises employees, records their arrival time, opens the door through an Arduino and emails an alert when someone is late. A Streamlit dashboard shows the attendance records.

Academic project, INSAT (Tunis), 2024. The code was reorganised in December 2026; the webcam, Arduino and email parts have not been re-tested on real hardware since.

## How it works

```mermaid
flowchart LR
    A[Webcam] --> B[Face detection]
    B --> C[Face embedding]
    C --> D{Known employee?}
    D -- yes --> E[(MySQL check-in)]
    D -- yes --> F[Arduino door signal]
    D -- after 08:30 --> G[Email alert]
    E --> H[Streamlit dashboard]
```

1. Employee photos are loaded from MySQL and turned into face embeddings.
2. Each face in the video is compared with these embeddings.
3. On a match, the first arrival of the day is saved and the door signal is sent.
4. After 08:30, one alert per person and per day is emailed.

## Tech stack

| Part | Tools |
|---|---|
| Face detection | dlib HOG detector, through `face_recognition` |
| Face recognition | dlib ResNet embeddings, through `face_recognition` |
| Video | OpenCV |
| Database | MySQL / MariaDB |
| Dashboard | Streamlit, Pandas |
| Door | Arduino over a serial port |

## Run it

You need Python 3, a MySQL or MariaDB server (XAMPP works), a webcam and an Arduino that listens for the `on` command.

```bash
pip install -r requirements.txt
cp env.example .env          # then fill in your own settings
mysql -u root < database/schema.sql
```

Add employees and their photos to the `personnel` table, for example with phpMyAdmin. Then:

```bash
python src/attendance.py          # press "s" to stop
streamlit run src/dashboard.py
```

## Limits

- There is no liveness check: a printed photo could pass as a real face.
- The first face under the distance threshold is accepted, not the closest one.
- Recognition accuracy has not been measured on a test set.

## Privacy

Face photos are biometric data. This repository contains no photos and no attendance records.
