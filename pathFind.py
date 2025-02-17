import tkinter as tk
from tkinter import ttk, messagebox
import time
from collections import deque
import heapq

# UI Configuration
CELL_SIZE = 25
GRID_SIZE = 25
DELAY = 0.01  # Default animation speed

COLORS = {
    "bg": "#1e1e2e",         # Deep Navy
    "grid": "#313244",       # Slate
    "start": "#a6e3a1",      # Pastel Green
    "target": "#f38ba8",     # Pastel Red
    "wall": "#45475a",       # Soft Grey
    "frontier": "#f9e2af",   # Soft Yellow
    "explored": "#89b4fa",   # Sky Blue
    "path": "#cba6f7",       # Lavender
    "empty": "#181825"       # Darker Navy
}

# Clockwise Movement Order: Up, Right, Bottom, Bottom Right, Left, Top Left
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (1, 1), (0, -1), (-1, -1)]

# Just the basic window and grid setup
class PathfinderApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Grid Search Visualizer")
        self.master.configure(bg=COLORS["bg"])
        
        # State: 0=Select Start, 1=Select Target, 2=Draw Walls
        self.edit_mode = 0 
        self.start_node = None
        self.target_node = None
        self.walls = set()
        self.running = False

        self._build_ui()
        self._init_grid()

    def _build_ui(self):
        """Creates a clean, professional sidebar and canvas layout."""
        self.sidebar = tk.Frame(self.master, bg=COLORS["bg"], padx=15, pady=15)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        # Title
        tk.Label(self.sidebar, text="CONTROLS", fg="white", bg=COLORS["bg"], font=("Verdana", 12, "bold")).pack(pady=10)

        # Algorithm Selection
        self.algo_label = tk.Label(self.sidebar, text="Select Algorithm:", fg="#bac2de", bg=COLORS["bg"])
        self.algo_label.pack(anchor="w")
        
        self.algo_list = ["BFS", "DFS", "UCS", "DLS", "IDDFS", "Bidirectional"]
        self.algo_selector = ttk.Combobox(self.sidebar, values=self.algo_list, state="readonly")
        self.algo_selector.current(0)
        self.algo_selector.pack(fill=tk.X, pady=5)

        # Instructions Label
        self.inst_var = tk.StringVar(value="Step 1: Click to place START")
        self.inst_label = tk.Label(self.sidebar, textvariable=self.inst_var, fg="#fab387", bg=COLORS["bg"], wraplength=120)
        self.inst_label.pack(pady=20)

        # Buttons
        self.btn_run = tk.Button(self.sidebar, text="Run Search", command=self.execute_search, bg="#a6e3a1", relief="flat")
        self.btn_run.pack(fill=tk.X, pady=5)

        self.btn_clear = tk.Button(self.sidebar, text="Reset Map", command=self.reset_map, bg="#f38ba8", relief="flat")
        self.btn_clear.pack(fill=tk.X, pady=5)

        # Speed Slider
        tk.Label(self.sidebar, text="Speed:", fg="white", bg=COLORS["bg"]).pack(pady=(15, 0))
        self.speed_slider = tk.Scale(self.sidebar, from_=0.0, to=0.1, resolution=0.005, orient="horizontal", bg=COLORS["bg"], fg="white", highlightthickness=0)
        self.speed_slider.set(0.01)
        self.speed_slider.pack(fill=tk.X)

        # Canvas
        self.canvas = tk.Canvas(self.master, width=GRID_SIZE*CELL_SIZE, height=GRID_SIZE*CELL_SIZE, 
                               bg=COLORS["empty"], highlightthickness=1, highlightbackground=COLORS["grid"])
        self.canvas.pack(side=tk.RIGHT, padx=20, pady=20)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)

    def _init_grid(self):
        self.rects = {}
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1, y1 = c * CELL_SIZE, r * CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill=COLORS["empty"], outline=COLORS["grid"])
                self.rects[(r, c)] = rect
                
     def on_canvas_click(self, event):
        if self.running: return
        r, c = event.y // CELL_SIZE, event.x // CELL_SIZE
        if not (0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE): return

        if self.edit_mode == 0:  # Placing Start
            self.start_node = (r, c)
            self.paint_cell(r, c, COLORS["start"])
            self.edit_mode = 1
            self.inst_var.set("Step 2: Click to place TARGET")
        
        elif self.edit_mode == 1: # Placing Target
            if (r, c) == self.start_node: return
            self.target_node = (r, c)
            self.paint_cell(r, c, COLORS["target"])
            self.edit_mode = 2
            self.inst_var.set("Step 3: Draw WALLS, then Run")
        
        elif self.edit_mode == 2: # Toggling Walls
            if (r, c) in [self.start_node, self.target_node]: return
            if (r, c) in self.walls:
                self.walls.remove((r, c))
                self.paint_cell(r, c, COLORS["empty"])
            else:
                self.walls.add((r, c))
                self.paint_cell(r, c, COLORS["wall"])

    def on_canvas_drag(self, event):
        if self.edit_mode == 2:
            self.on_canvas_click(event)

    def paint_cell(self, r, c, color):
        self.canvas.itemconfig(self.rects[(r, c)], fill=color)

    def get_neighbors(self, node):
        r, c = node
        results = []
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if (nr, nc) not in self.walls:
                    results.append((nr, nc))
        return results

    def animate_step(self, node, type="explored"):
        if node != self.start_node and node != self.target_node:
            self.paint_cell(node[0], node[1], COLORS[type])
            self.master.update()
            time.sleep(self.speed_slider.get())

    def reset_map(self):
        self.edit_mode = 0
        self.start_node = None
        self.target_node = None
        self.walls.clear()
        self.running = False
        self.inst_var.set("Step 1: Click to place START")
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                self.paint_cell(r, c, COLORS["empty"])

    def draw_final_path(self, path):
        if not path: return
        for node in path:
            if node != self.start_node and node != self.target_node:
                self.paint_cell(node[0], node[1], COLORS["path"])
                self.master.update()
                time.sleep(0.02)

    # Search Logic

    def execute_search(self):
        if not self.start_node or not self.target_node:
            messagebox.showwarning("Missing Data", "Please select Start and Target first!")
            return
        
        self.running = True
        algo = self.algo_selector.get()
        path = []

        if algo == "BFS": path = self.run_bfs()
        elif algo == "DFS": path = self.run_dfs()
        elif algo == "UCS": path = self.run_ucs()
        elif algo == "DLS": path = self.run_dls(limit=25)
        elif algo == "IDDFS": path = self.run_iddfs()
        elif algo == "Bidirectional": path = self.run_bidirectional()

        if path:
            self.draw_final_path(path)
        else:
            messagebox.showinfo("Result", "No path found!")
        self.running = False

    def run_bfs(self):
        queue = deque([self.start_node])
        came_from = {self.start_node: None}
        
        while queue:
            curr = queue.popleft()
            if curr == self.target_node: return self.reconstruct(came_from)
            
            self.animate_step(curr, "explored")
            for neighbor in self.get_neighbors(curr):
                if neighbor not in came_from:
                    came_from[neighbor] = curr
                    queue.append(neighbor)
                    self.animate_step(neighbor, "frontier")
        return None

    def run_dfs(self):
        stack = [self.start_node]
        came_from = {self.start_node: None}
        visited = set()

        while stack:
            curr = stack.pop()
            if curr == self.target_node: return self.reconstruct(came_from)
            
            if curr not in visited:
                visited.add(curr)
                self.animate_step(curr, "explored")
                # Reversed neighbors to maintain clockwise priority in a LIFO stack
                for n in reversed(self.get_neighbors(curr)):
                    if n not in visited:
                        came_from[n] = curr
                        stack.append(n)
                        self.animate_step(n, "frontier")
        return None
                
    def run_ucs(self):
        pq = [(0, self.start_node)]
        came_from = {self.start_node: None}
        cost_so_far = {self.start_node: 0}

        while pq:
            _, curr = heapq.heappop(pq)
            if curr == self.target_node: return self.reconstruct(came_from)
            
            self.animate_step(curr, "explored")
            for n in self.get_neighbors(curr):
                new_cost = cost_so_far[curr] + 1
                if n not in cost_so_far or new_cost < cost_so_far[n]:
                    cost_so_far[n] = new_cost
                    came_from[n] = curr
                    heapq.heappush(pq, (new_cost, n))
                    self.animate_step(n, "frontier")
        return None

    def run_dls(self, limit, draw=True):
        parent = {self.start_node: None}
        return self._dls_recursion(self.start_node, limit, parent, set(), draw)

    def _dls_recursion(self, curr, limit, parent, visited, draw):
        if curr == self.target_node: return self.reconstruct(parent)
        if limit <= 0: return None
        
        visited.add(curr)
        if draw: self.animate_step(curr, "explored")
        
        for n in self.get_neighbors(curr):
            if n not in visited:
                parent[n] = curr
                if draw: self.animate_step(n, "frontier")
                res = self._dls_recursion(n, limit-1, parent, visited, draw)
                if res: return res
        return None

    def run_iddfs(self):
        for depth in range(GRID_SIZE * 2):
            # Refresh grid visuals for each depth iteration
            for r, c in self.rects:
                if (r,c) not in self.walls and (r,c) != self.start_node and (r,c) != self.target_node:
                    self.paint_cell(r, c, COLORS["empty"])
            
            res = self.run_dls(depth, draw=True)
            if res: return res
        return None

    def run_bidirectional(self):
        f_q, b_q = deque([self.start_node]), deque([self.target_node])
        f_parent, b_parent = {self.start_node: None}, {self.target_node: None}

        while f_q and b_q:
            # Forward step
            curr_f = f_q.popleft()
            self.animate_step(curr_f, "explored")
            for n in self.get_neighbors(curr_f):
                if n in b_parent:
                    f_parent[n] = curr_f
                    return self.reconstruct_bidir(f_parent, b_parent, n)
                if n not in f_parent:
                    f_parent[n] = curr_f
                    f_q.append(n)
                    self.animate_step(n, "frontier")
            
            # Backward step
            curr_b = b_q.popleft()
            self.animate_step(curr_b, "explored")
            for n in self.get_neighbors(curr_b):
                if n in f_parent:
                    b_parent[n] = curr_b
                    return self.reconstruct_bidir(f_parent, b_parent, n)
                if n not in b_parent:
                    b_parent[n] = curr_b
                    b_q.append(n)
                    self.animate_step(n, "frontier")
        return None

    def reconstruct(self, parent_map):
        path = []
        curr = self.target_node
        while curr:
            path.append(curr)
            curr = parent_map.get(curr)
        return path[::-1]

    def reconstruct_bidir(self, f_map, b_map, meet):
        path_f, path_b = [], []
        curr = meet
        while curr:
            path_f.append(curr)
            curr = f_map.get(curr)
        curr = b_map.get(meet)
        while curr:
            path_b.append(curr)
            curr = b_map.get(curr)
        return path_f[::-1] + path_b

if __name__ == "__main__":
    root = tk.Tk()
    app = PathfinderApp(root)
    root.mainloop()