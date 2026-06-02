
# 🤖 Delta Robot Control System

## 5-DOF Parallel Robot Control System - BMSTU Course Project

---

## 🎯 Project Overview

This project implements a complete control system for a **5-DOF parallel robot** (Delta-type mechanism). The system allows users to define trajectory waypoints through a GUI, calculates the optimal path using MATLAB, and executes the motion through an Arduino-controlled motor system with closed-loop feedback.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           SYSTEM ARCHITECTURE                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │                     UPPER LEVEL (PC)                                │     │
│  │                                                                      │     │
│  │   ┌──────────────┐      ┌──────────────┐      ┌──────────────┐     │     │
│  │   │   Python     │      │   MATLAB     │      │   Python     │     │     │
│  │   │   GUI        │ ───→ │   Engine     │ ───→ │   Sender     │     │     │
│  │   │  (tkinter)   │      │ (Calculations)│      │  (PySerial)  │     │     │
│  │   └──────────────┘      └──────────────┘      └──────────────┘     │     │
│  │         │                      │                      │            │     │
│  │         ▼                      ▼                      ▼            │     │
│  │   coordinates.txt         trajectory.json         Serial/USB         │     │
│  └────────────────────────────────────────────────────────────────────┘     │
│                                      │                                      │
│                                      ▼                                      │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │                     LOWER LEVEL (Microcontroller)                   │     │
│  │                                                                      │     │
│  │   ┌──────────────┐      ┌──────────────┐      ┌──────────────┐     │     │
│  │   │   Arduino    │ ───→ │   Motor      │ ───→ │   Encoder    │     │     │
│  │   │     Uno      │      │   Drivers    │      │   Feedback   │     │     │
│  │   └──────────────┘      └──────────────┘      └──────────────┘     │     │
│  │                                                                      │     │
│  │   Control loops: Position → Velocity → Current (PID cascade)        │     │
│  └────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete Workflow

### Stage 1: User Input (Python GUI)

- User launches tkinter-based graphical interface
- Defines N waypoints in Cartesian space (X, Y, Z coordinates + Euler angles α, β, γ)
- Specifies time between consecutive points
- Data is saved as CSV file

### Stage 2: Trajectory Calculation (MATLAB)

- Python automatically launches MATLAB via subprocess
- MATLAB reads waypoints from CSV file
- Performs Inverse Kinematics to compute joint angles (Q1-Q5)
- Creates smooth trajectory using pchip interpolation between waypoints
- Checks for singularities (positions where mechanism loses degrees of freedom)
- Calculates velocities and accelerations for each trajectory point
- Generates trajectory plot (3D visualization)
- Saves results to JSON file

### Stage 3: Result Visualization (Python)

- Python loads generated trajectory plot using Pillow library
- Opens new window within GUI showing 3D trajectory
- User can visually verify calculated path before execution

### Stage 4: Data Transfer (Python)

- Reads JSON file containing complete trajectory data
- Establishes Serial communication with Arduino
- Sends joint angle commands sequentially for each trajectory point

### Stage 5: Motion Execution (Arduino)

- Receives target angles via Serial interface
- Runs cascaded PID control loops (position → velocity → current)
- Reads encoder feedback for real-time position tracking
- Adjusts PWM signals to motor drivers
- Maintains precise positioning through closed-loop control

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            DATA FLOW                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   USER INPUT                    MATLAB                      ARDUINO         │
│   (Python GUI)                  (Calculations)              (Execution)     │
│                                                                              │
│   ┌─────────┐                  ┌─────────┐                 ┌─────────┐      │
│   │  X,Y,Z  │                  │   IK    │                 │   PID   │      │
│   │  α,β,γ  │ ───CSV──→        │ Solver  │ ───JSON──→      │ Control │      │
│   │  Time   │                  │         │                 │         │      │
│   └─────────┘                  └─────────┘                 └─────────┘      │
│                                    │                             │          │
│                                    ▼                             ▼          │
│                              ┌─────────┐                 ┌─────────┐        │
│                              │   Q1    │                 │  Motor  │        │
│                              │   Q2    │                 │  PWM    │        │
│                              │   Q3    │                 │         │        │
│                              │   Q4    │                 └─────────┘        │
│                              │   Q5    │                       │            │
│                              └─────────┘                       ▼            │
│                                    │                    ┌─────────┐        │
│                                    ▼                    │ Encoder │        │
│                              ┌─────────┐                 │Feedback│        │
│                              │  Plot   │                 └─────────┘        │
│                              │  3D     │                       │            │
│                              └─────────┘                       │            │
│                                    │                    (closed loop)      │
│                                    ▼                           │            │
│                              ┌─────────┐                       │            │
│                              │  PNG    │ ────(GUI Display)─────┘            │
│                              │  Image  │                                    │
│                              └─────────┘                                    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Technical Workflow (Step-by-Step)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         STEP-BY-STEP WORKFLOW                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  STEP 1: USER INPUT                                                         │
│  ├── User launches Python GUI                                               │
│  ├── Enters N waypoints (N = number of points)                              │
│  ├── For each point: X, Y, Z, α, β, γ                                       │
│  └── Click "Save" → coordinates.txt created                                 │
│                                                                              │
│  STEP 2: MATLAB CALCULATION                                                 │
│  ├── Python launches MATLAB via subprocess                                  │
│  ├── MATLAB reads coordinates.txt                                           │
│  ├── For each point: Inverse Kinematics (XYZ+angles → Q1-Q5)               │
│  ├── Interpolates smooth trajectory between points (pchip)                  │
│  ├── Checks for singularities (determinant of Jacobian ≠ 0)                 │
│  ├── Generates time array (t = 0:0.05:T)                                    │
│  ├── Saves results to trajectory_results.json                               │
│  └── Saves 3D trajectory plot to trajectory.png                             │
│                                                                              │
│  STEP 3: VISUALIZATION                                                      │
│  ├── Python loads trajectory.png using Pillow                               │
│  ├── Opens new window within GUI showing 3D trajectory                      │
│  └── User verifies calculated path                                          │
│                                                                              │
│  STEP 4: ARDUINO COMMUNICATION                                              │
│  ├── Python reads trajectory_results.json                                   │
│  ├── Opens Serial port (115200 baud)                                        │
│  ├── Sends Q1-Q5 commands for each trajectory point                         │
│  └── Command format: "30.0 45.0 60.0 15.0 25.0\n"                          │
│                                                                              │
│  STEP 5: MOTOR CONTROL (Arduino)                                            │
│  ├── Receives target angles via Serial                                      │
│  ├── Reads current position from encoders                                   │
│  ├── Calculates PID error = target - current                                │
│  ├── Updates PWM signals to motor drivers                                   │
│  ├── Repeats until target position reached                                  │
│  └── Sends confirmation back to Python                                      │
│                                                                              │
│  STEP 6: COMPLETE                                                           │
│  ├── All N waypoints reached                                                │
│  ├── Motors stop                                                            │
│  └── System ready for next trajectory                                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Technologies Used

| Component | Technology | Purpose |
|-----------|------------|---------|
| User Interface | Python + tkinter | GUI for waypoint input and trajectory visualization |
| Calculations | MATLAB | Inverse kinematics, trajectory planning, singularity checking |
| Process Control | Python + subprocess | Launch MATLAB from Python, manage execution |
| Visualization | Python + Pillow | Display trajectory plot within GUI |
| Data Exchange | CSV, JSON | Communication between Python and MATLAB |
| Hardware Control | Arduino + PySerial | Motor control, PID loops, encoder feedback |
| Control Algorithm | Cascaded PID | Position → Velocity → Current control |

---

## 📈 Performance Specifications

| Parameter | Value |
|-----------|-------|
| Waypoints (user input) | 3-10 points |
| Trajectory points (calculated) | 1000-2401 points |
| Time resolution | 0.05 seconds (50 Hz control loop) |
| Communication speed | 115200 baud (Serial) |
| Control architecture | Cascaded PID (position, velocity, current) |
| Positioning accuracy | ±0.1° (closed-loop with encoder feedback) |
| Visualization | 3D trajectory plot |

---

## 🔄 Input/Output Formats

### User Input (`coordinates.txt`)

Tabular format with waypoint coordinates and Euler angles

### MATLAB Output (`trajectory_results.json`)

JSON structure containing:
- Time array for each trajectory point
- Joint angles Q1-Q5 for each point
- Additional metadata (total points, time, resolution)

### Visualization Output (`trajectory.png`)

3D plot showing:
- Calculated trajectory path
- User-defined waypoints (marked)
- Start and finish positions

---

## 🎯 Key Features

| Feature | Status |
|---------|--------|
| Intuitive GUI for trajectory definition | ✅ |
| Automatic MATLAB execution from Python | ✅ |
| Real-time trajectory visualization within GUI | ✅ |
| Inverse kinematics for 5-DOF parallel robot | ✅ |
| Singularity avoidance during path planning | ✅ |
| Smooth trajectory generation using pchip interpolation | ✅ |
| Closed-loop PID control on Arduino with encoder feedback | ✅ |
| Cascaded control loops (position, velocity, current) | ✅ |

---

## 📌 Project Status

| Phase | Component | Status |
|-------|-----------|--------|
| 1 | Python GUI (tkinter) | ✅ Completed |
| 2 | MATLAB calculations | ✅ Completed |
| 3 | Trajectory visualization | ✅ Completed |
| 4 | Serial communication | ✅ Completed |
| 5 | Arduino PID control | ✅ Completed |

---
