

<img width="300" height="500" alt="2YcCKn5R" src="https://github.com/user-attachments/assets/51a64739-a0cf-4e95-a656-8642bbcc2409" />



# 5-DOF Delta Robot Control System

Control system for a **5-DOF parallel (Delta-type) robot** — BMSTU course project.
The user sets waypoints in a **Python GUI**, **MATLAB** computes inverse kinematics and a smooth
trajectory, and an **Arduino Uno** executes the motion with **closed-loop cascade PID control**
using encoder feedback.

<img width="350" src="https://github.com/user-attachments/assets/91b4216f-01c6-4b8b-a779-fcea22c47849" />
<img width="300" height="500" alt="2YcCKn5R" src="https://github.com/user-attachments/assets/51a64739-a0cf-4e95-a656-8642bbcc2409" />
<img width="320" height="500" alt="liElIqH-" src="https://github.com/user-attachments/assets/6911cf2c-9cad-48df-b292-6b80d044488c" />



**Video:** 

https://github.com/user-attachments/assets/81a3c3f3-e4e3-4b23-a534-e3cdc967f56e



> **Team project (3 people).** My role: system integration — Python GUI ↔ MATLAB ↔ Arduino,
> serial communication (PySerial, 115200 baud), end-to-end data transfer, and debugging.

## How it works

<img width="700" height="350" alt="image" src="https://github.com/user-attachments/assets/d36a6439-b289-4256-bf5a-a45db253f9bd" />

1. **Input (Python GUI, tkinter).** The user enters N waypoints — Cartesian coordinates
(X, Y, Z) + Euler angles (α, β, γ) — or joint coordinates directly, plus timing.
Data is saved to `coordinates.txt`.

<img width="650" height="400" alt="image" src="https://github.com/user-attachments/assets/b893ca4b-d704-476a-b871-c45e77988d7b" />

2. **Computation (MATLAB).** Inverse kinematics converts each waypoint into joint angles
Q1–Q5 (lower platform: Q1–Q3 absolute, upper platform: Q4–Q5 incremental).
A smooth trajectory is built with **pchip interpolation**, **singularities are checked**
(Jacobian determinant), and a 3D plot is generated for visual verification.

<img width="640" src="https://github.com/user-attachments/assets/aa2ed2c5-259e-4681-8c75-6d1e77c82a00" />

3. **Preview (Python).** The trajectory plot is shown inside the GUI, so the path can be
checked before any motor moves.
4. **Transmission (Python + PySerial).** Joint angles Q1–Q5 are sent to the Arduino over
Serial (115200 baud), one trajectory point at a time.
5. **Execution (Arduino).** Cascade PID loops (**position → velocity → current**) drive the
motors; **encoders** close the feedback loop for accurate positioning.

## Technologies

| Technology | Purpose |
| --- | --- |
| Python + tkinter | GUI for waypoint input and trajectory preview |
| MATLAB | Inverse kinematics, pchip interpolation, singularity check, 3D plot |
| Python + PySerial | MATLAB launch and data transfer to Arduino |
| Arduino (C++) | Cascade PID motor control, encoder reading |
| TXT / JSON | Data exchange between Python and MATLAB |
| Pillow | Trajectory plot display in the GUI |

## Specifications

| Parameter | Value |
| --- | --- |
| User waypoints | 3–10 |
| Computed trajectory points | 1000–2401 |
| Control rate | 50 Hz (0.05 s step) |
| Serial speed | 115200 baud |
| Control architecture | Cascade PID (position → velocity → current) |
| Positioning accuracy | ±0.1° (closed loop with encoders) |

## Repository structure

```javascript
delta-robot-control/
├── software/
│   └── main.py            # tkinter GUI: waypoint input → coordinates.txt
├── matlab/                # inverse kinematics + trajectory scripts (to be uploaded)
├── firmware/
│   └── delta-robot.ino    # Arduino sketch (in progress)
└── docs/
    ├── architecture.png   # control pipeline diagram
    └── *.pdf              # course project reports
```

### Current repository status

| Component | Status |
| --- | --- |
| Python GUI (waypoint input) | ✅ Uploaded |
| MATLAB kinematics & trajectory scripts | ⏳ To be uploaded |
| Arduino firmware (PID control) | ⏳ In progress |
| Documentation & reports | ✅ Uploaded |

## Run the GUI

Requires Python 3 with tkinter (standard library, no extra packages):

```bash
cd software
python3 main.py
```

Choose the input mode (Cartesian or joint coordinates), enter a waypoint and timing,
press **Сохранить** — the data is written to `coordinates.txt` / `generalized_coordinates.txt`.

