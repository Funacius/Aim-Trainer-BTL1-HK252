# Aim Trainer - SEM252 Assignment 1

A minimalist reflex-training mini-game built with Python and Pygame. This project focuses on implementing a core game loop, state machine, precise time management, and dynamic difficulty progression.

**Student Name:** [Your Name]  
**Student ID:** [Your Student ID]  
**University:** Ho Chi Minh City University of Technology (HCMUT)  

---

## ✨ Key Features
- **Dynamic Difficulty Progression:** The game automatically scales up the challenge. Targets gradually become smaller (reduced radius) and disappear faster (reduced Time-To-Live) as the session time runs out.
- **Customizable Gameplay:** A fully interactive Settings menu allows players to tweak the session duration, target radius, and TTL. It also includes 3 quick presets: **Easy**, **Normal**, and **Hard**.
- **Reflex-Based Scoring:** A custom scoring algorithm that rewards players with bonus points for exceptionally fast reaction times.
- **Detailed Analytics:** The Results screen provides a comprehensive summary of the session, calculating total Score, Hits, Misses, Accuracy (%), and Average Reaction Time (ms).
- **Robust State Machine:** Seamless UI transitions between Main Menu, Instructions, Settings, Active Gameplay, Pause Overlay, and Results screens.

---

## 🚀 How to Run

### Prerequisites
Make sure you have **Python 3.8+** installed on your computer.

### Installation & Running

**1. Install Pygame**
Open your terminal or command prompt and install the required library:
```bash
pip install pygame
python run_game.py