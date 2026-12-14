============================================================
 FACE GESTURE-CONTROLLED SPACE SHOOTER
 Python + Pygame + OpenCV + MediaPipe
============================================================

1. WHAT IT IS
------------------------------------------------------------
A 2D space shooter you steer with your face: move left/right in
front of the webcam and the ship follows. It shoots automatically.
Enemies, bosses, multi-shot power-ups and heal drops keep the run
going while the speed rises with your score.

2. WHAT YOU NEED (only two things)
------------------------------------------------------------
- Python 3.10, 3.11 or 3.12 (3.11 is the safest choice).
  MediaPipe does not work on Python 3.13+ yet.
- A webcam (laptop camera or USB camera).

All Python libraries install automatically from requirements.txt:
pip uninstall -y mediapipe
pip install mediapipe==0.10.21 "numpy<2"
OR 
pygame, opencv-python, mediapipe, numpy.

3. QUICK START
------------------------------------------------------------
WINDOWS (easiest):
  1. Double-click  setup.bat   (installs the libraries once)
  2. Double-click  run.bat     (starts the game)

MAC / LINUX:
  1. In the folder, run:   bash setup.sh
  2. Then run:             bash run.sh

MANUAL (any system):
  python -m pip install -r requirements.txt
  python main.py

Allow webcam access if your OS asks for it.

4. CONTROLS
------------------------------------------------------------
  Move your face left / right  -> steer the ship
  SPACE                        -> manual extra shot
  R                            -> restart after Game Over
  Close the window             -> quit (camera releases itself)

5. FILES IN THIS FOLDER
------------------------------------------------------------
  main.py              runnable game source
  SPACE.PY             original untouched backup copy
  requirements.txt     libraries the game needs
  setup.bat / run.bat  Windows one-click install and launch
  setup.sh / run.sh    Mac/Linux install and launch
  VIDEO_SCRIPT.txt     YouTube narration + shot script
  docs/explanation.pdf    short written explanation
  docs/presentation.pptx  5-slide deck

6. TROUBLESHOOTING (short)
------------------------------------------------------------
- "mediapipe has no attribute 'solutions'": you have a too-new
  MediaPipe. Fix:  pip uninstall -y mediapipe
                  pip install mediapipe==0.10.21 "numpy<2"
- Camera does not open: close other apps using the camera and
  check OS camera permission for Python.
- Ship ignores you: face must be lit and centered in frame; the
  game tracks the nose tip (landmark index 1).
- 'python is not recognized' on Windows: use the  py  launcher
  instead, or add Python to PATH during installation.

7. CODE MAP
------------------------------------------------------------
  reset_game()              restore player, lists, score, stars
  draw_player/enemy/boss    shapes drawn with pygame primitives
  spawn_enemy/boss/powerup/heal_drop  create falling objects
  fire_bullet()             spread pattern by multi-shot level
  collision() / circle_rect_collision()  hit detection
  Main loop                 webcam read -> face tracking ->
                            update objects -> collisions -> HUD
