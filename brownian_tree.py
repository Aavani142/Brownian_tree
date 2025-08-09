import numpy as np
import matplotlib.pyplot as plt
import random
import math
import os


N_PARTICLES = 2000       
STEP_LIMIT = 20000        
R_SPAWN = 40              
R_KILL = 2 * R_SPAWN + 10 
GRID_SIZE = 801           
CENTER = GRID_SIZE // 2
SAVE_FILE = "brownian_tree.png"

BG_COLOR = (37/255, 52/255, 79/255)   
POINT_COLOR = (213/255, 184/255, 147/255) 


def random_spawn(radius):
   
    theta = random.random() * 2 * math.pi
    x = CENTER + int(round(radius * math.cos(theta)))
    y = CENTER + int(round(radius * math.sin(theta)))
    return x, y

# 4-neighborhood moves (N, S, E, W); using 8-neighborhood can change shape
moves = [(1,0),(-1,0),(0,1),(0,-1)]

def is_adjacent_occupied(grid, x, y):
    # check 8 neighbors so cluster sticks more organically
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE and grid[nx, ny]:
                return True
    return False


def generate_tree():
    grid = np.zeros((GRID_SIZE, GRID_SIZE), dtype=bool)

    # Seed at center
    grid[CENTER, CENTER] = True
    cluster_radius = 1.0

    # Keep a list of active particle coordinates for plotting later
    xs = [CENTER]
    ys = [CENTER]

    for i in range(N_PARTICLES):
        # spawn radius a little bigger than cluster radius
        spawn_r = int(math.ceil(cluster_radius + R_SPAWN * 0.02)) + R_SPAWN
        x, y = random_spawn(spawn_r)
        steps = 0
        stuck = False

        while steps < STEP_LIMIT:
            # random walk step
            dx, dy = random.choice(moves)
            x += dx
            y += dy
            steps += 1

            # bounds check
            if x <= 1 or x >= GRID_SIZE-2 or y <= 1 or y >= GRID_SIZE-2:
                # respawn if hit border
                x, y = random_spawn(spawn_r)
                continue

            # kill if wandered too far
            dx_c = x - CENTER
            dy_c = y - CENTER
            if dx_c*dx_c + dy_c*dy_c > R_KILL*R_KILL:
                x, y = random_spawn(spawn_r)
                continue

            # if touches cluster -> stick
            if is_adjacent_occupied(grid, x, y):
                grid[x, y] = True
                xs.append(x)
                ys.append(y)
                # update cluster radius
                r = math.hypot(x - CENTER, y - CENTER)
                if r > cluster_radius:
                    cluster_radius = r
                stuck = True
                break

        if (i+1) % 100 == 0 or i == N_PARTICLES-1:
            print(f"Particles placed: {i+1}/{N_PARTICLES}  cluster_radius={cluster_radius:.1f}")

    return np.array(xs), np.array(ys)

def plot_and_save(xs, ys):
    fig, ax = plt.subplots(figsize=(8,8), dpi=150)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # scatter points with slight alpha and small size for organic look
    ax.scatter(xs, ys, s=2.2, color=POINT_COLOR, alpha=0.95, linewidths=0)
    ax.set_xlim(0, GRID_SIZE)
    ax.set_ylim(0, GRID_SIZE)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect('equal')
    plt.tight_layout()
    plt.savefig(SAVE_FILE, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close(fig)
    print(f"Saved image to {os.path.abspath(SAVE_FILE)}")

if __name__ == "__main__":
    xs, ys = generate_tree()
    plot_and_save(xs, ys)
