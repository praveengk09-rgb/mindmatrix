# settings.py

GRID_SIZE = 3
SHOW_DELAY = 600
GAP_DELAY = 300

def set_grid(choice):
    global GRID_SIZE
    if choice == 1:
        GRID_SIZE = 3
    elif choice == 2:
        GRID_SIZE = 5
    elif choice == 3:
        GRID_SIZE = 7   # better than 10

def set_speed(speed):
    global SHOW_DELAY, GAP_DELAY
    if speed == "slow":
        SHOW_DELAY = 900
        GAP_DELAY = 400
    elif speed == "medium":
        SHOW_DELAY = 600
        GAP_DELAY = 300
    elif speed == "fast":
        SHOW_DELAY = 300
        GAP_DELAY = 150
