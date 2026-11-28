# project
import tkinter as tk
import random

# =========================================================
#  ОБЩИЕ НАСТРОЙКИ
# =========================================================
BG_MAIN = "#222222"
BG_DARK = "#111111"
BG_OVERLAY = "#222222"

# =========================================================
#  ИГРА 1: ЗМЕЙКА
# =========================================================
SNAKE_CELL = 20
COLS = 20
ROWS = 20

SNAKE_DIFFICULTIES = {
    "Легко":     {"speed": 200, "points": 1},
    "Нормально": {"speed": 120, "points": 2},
    "Сложно":    {"speed": 80,  "points": 3},
    "Хардкор":   {"speed": 50,  "points": 4},
}

class Snake:
    def __init__(self):
        self.reset()
    def reset(self):
        self.body = [(10, 10), (9, 10), (8, 10)]
        self.dir = (1, 0)
        self.pending_dir = (1, 0)
        self.grow = 0
    def set_direction(self, dx, dy):
        if (dx, dy) == (-self.dir[0], -self.dir[1]): return
        if (dx, dy) == (-self.pending_dir[0], -self.pending_dir[1]): return
        self.pending_dir = (dx, dy)
    def move(self):
        self.dir = self.pending_dir
        hx, hy = self.body[0]
        self.body.insert(0, (hx + self.dir[0], hy + self.dir[1]))
        if self.grow > 0: self.grow -= 1
        else: self.body.pop()
    def eats(self, food): return self.body[0] == food
    def hits_wall(self):
        x, y = self.body[0]
        return x < 0 or x >= COLS or y < 0 or y >= ROWS
    def hits_self(self): return self.body[0] in self.body[1:]

class SnakeGame(tk.Frame):
    def __init__(self, master, on_exit):
        super().__init__(master, bg=BG_MAIN)
        self.on_exit = on_exit
        self.difficulty = "Нормально"
        
        top = tk.Frame(self, bg=BG_MAIN)
        top.pack(fill="x")
        tk.Button(top, text="← В меню", font=("Courier", 10), bg="#333333", fg="#eeeeee", relief="flat", command=self.quit_to_menu).pack(side="left", padx=8, pady=6)

        self.board_wrap = tk.Frame(self, bg=BG_MAIN)
        self.board_wrap.pack()
        self.canvas = tk.Canvas(self.board_wrap, width=COLS * SNAKE_CELL, height=ROWS * SNAKE_CELL, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack()

        self.score_label = tk.Label(self, text="", font=("Courier", 11), fg="#eeeeee", bg=BG_MAIN)
        self.score_label.pack(fill="x")

        panel = tk.Frame(self, bg=BG_MAIN)
        panel.pack(fill="x", pady=6)
        tk.Label(panel, text="Сложность:", font=("Courier", 10), fg="#bbbbbb", bg=BG_MAIN).pack(side="left", padx=(10, 6))
        
        self.diff_buttons = {}
        for name in SNAKE_DIFFICULTIES:
            btn = tk.Button(panel, text=name, font=("Courier", 9), command=lambda n=name: self.set_difficulty(n), relief="flat", padx=6, pady=2, bg="#333333", fg="#eeeeee")
            btn.pack(side="left", padx=3)
            self.diff_buttons[name] = btn

        self.snake = Snake()
        self.food = self.random_food()
        self.score = 0
        self.best = 0
        self.timer = None
        self.game_over = False
        self.running = True
        self.overlay = None

        self.highlight_buttons()
        self.update_score()
        self.draw()
        self.show_start_screen()

    @property
    def speed_ms(self): return SNAKE_DIFFICULTIES[self.difficulty]["speed"]
    @property
    def points_per_food(self): return SNAKE_DIFFICULTIES[self.difficulty]["points"]

    def set_difficulty(self, name):
        if name == self.difficulty and not self.overlay: return
        self.difficulty = name
        self.highlight_buttons()
        self.update_score()
        self.show_start_screen(force_show=True)
        self.prepare_level()
        self._update_overlay_text()

    def highlight_buttons(self):
        for name, btn in self.diff_buttons.items():
            btn.config(bg="#2ecc71" if name == self.difficulty else "#333333", fg="#000000" if name == self.difficulty else "#eeeeee")

    def random_food(self):
        while True:
            pos = (random.randrange(COLS), random.randrange(ROWS))
            if pos not in self.snake.body: return pos

    def prepare_level(self):
        self.stop()
        self.snake.reset()
        self.score = 0
        self.food = self.random_food()
        self.game_over = False
        self.running = True
        self.update_score()
        self.draw()

    def start(self):
        if self.timer is None and self.running and not self.game_over:
            self.timer = self.after(self.speed_ms, self.tick)

    def stop(self):
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None

    def tick(self):
        self.timer = None
        if self.game_over or not self.running: return
        self.snake.move()
        if self.snake.hits_wall() or self.snake.hits_self():
            self.end_game()
            return
        if self.snake.eats(self.food):
            self.snake.grow += 1
            self.score += self.points_per_food
            self.best = max(self.best, self.score)
            self.food = self.random_food()
            self.update_score()
        self.draw()
        self.start()

    def end_game(self):
        self.game_over = True
        self.stop()
        self.draw()
        self.show_gameover_screen()

    def update_score(self):
        self.score_label.config(text=f"  Счёт: {self.score}     Рекорд: {self.best}     Сложность: {self.difficulty}     За еду: +{self.points_per_food}  ")

    def draw(self):
        self.canvas.delete("all")
        for i in range(COLS + 1):
            self.canvas.create_line(i * SNAKE_CELL, 0, i * SNAKE_CELL, ROWS * SNAKE_CELL, fill="#1e1e1e")
        for j in range(ROWS + 1):
            self.canvas.create_line(0, j * SNAKE_CELL, COLS * SNAKE_CELL, j * SNAKE_CELL, fill="#1e1e1e")
        fx, fy = self.food
        self.canvas.create_oval(fx * SNAKE_CELL + 3, fy * SNAKE_CELL + 3, fx * SNAKE_CELL + SNAKE_CELL - 3, fy * SNAKE_CELL + SNAKE_CELL - 3, fill="#e74c3c", outline="")
        for i, (x, y) in enumerate(self.snake.body):
            color = "#2ecc71" if i == 0 else "#1e8449"
            self.canvas.create_rectangle(x * SNAKE_CELL + 1, y * SNAKE_CELL + 1, x * SNAKE_CELL + SNAKE_CELL - 1, y * SNAKE_CELL + SNAKE_CELL - 1, fill=color, outline="")

    def _make_overlay(self):
        if self.overlay: self.overlay.destroy()
        self.overlay = tk.Frame(self.board_wrap, bg=BG_OVERLAY)
        self.overlay.place(x=0, y=0, relwidth=1, relheight=1)
        return self.overlay

    def show_start_screen(self, force_show=False):
        self.running = False
        self.stop()
        if self.overlay and not force_show:
            self.overlay.lift()
            return
        overlay = self._make_overlay()
        content = tk.Frame(overlay, bg=BG_OVERLAY)
        content.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(content, text="Змейка", font=("Courier", 20, "bold"), bg=BG_OVERLAY, fg="#2ecc71").pack(pady=(0, 10))
        self.overlay_subtitle = tk.Label(content, text="", font=("Courier", 10), bg=BG_OVERLAY, fg="#bbbbbb")
        self.overlay_subtitle.pack(pady=(0, 20))
        tk.Button(content, text="Начать", font=("Courier", 12, "bold"), bg="#2ecc71", fg="#000000", relief="flat", padx=30, pady=6, command=self.start_clicked).pack()
        self._update_overlay_text()

    def _update_overlay_text(self):
        if getattr(self, "overlay_subtitle", None) and self.overlay_subtitle.winfo_exists():
            self.overlay_subtitle.config(text=f"Сложность: {self.difficulty}   •   За еду: +{self.points_per_food}")

    def show_gameover_screen(self):
        overlay = self._make_overlay()
        content = tk.Frame(overlay, bg=BG_OVERLAY)
        content.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(content, text="GAME OVER", font=("Courier", 20, "bold"), bg=BG_OVERLAY, fg="#e74c3c").pack(pady=(0, 10))
        tk.Label(content, text=f"Счёт: {self.score}", font=("Courier", 12), bg=BG_OVERLAY, fg="#ffffff").pack(pady=(0, 4))
        tk.Label(content, text=f"Сложность: {self.difficulty}", font=("Courier", 10), bg=BG_OVERLAY, fg="#2ecc71").pack(pady=(0, 18))
        tk.Button(content, text="Начать", font=("Courier", 12, "bold"), bg="#2ecc71", fg="#000000", relief="flat", padx=30, pady=6, command=self.restart).pack()

    def start_clicked(self):
        if self.overlay: self.overlay.destroy(); self.overlay = None
        self.running = True
        self.start()

    def restart(self):
        if self.overlay: self.overlay.destroy(); self.overlay = None
        self.prepare_level()
        self.running = True
        self.start()

    def handle_key(self, event):
        key = event.keysym.lower()
        if key == "escape": self.quit_to_menu(); return
        if key in ("space", "return") and self.overlay is not None: self.start_clicked(); return
        mapping = {"up": (0, -1), "w": (0, -1), "ц": (0, -1), "down": (0, 1), "s": (0, 1), "ы": (0, 1), "left": (-1, 0), "a": (-1, 0), "ф": (-1, 0), "right": (1, 0), "d": (1, 0), "в": (1, 0)}
        if key in mapping: self.snake.set_direction(*mapping[key])
        elif key in "1234": self.set_difficulty(list(SNAKE_DIFFICULTIES)[int(key)-1])

    def quit_to_menu(self):
        self.stop()
        self.running = False
        self.on_exit()

# =========================================================
#  ИГРА 2: ПОВТОРИ КАРТИНКУ
# =========================================================
PATTERN_CELL = 20
BOARD_W = 20 * PATTERN_CELL
BOARD_H = 20 * PATTERN_CELL
PALETTE = {"green": "#2ecc71", "red": "#e74c3c", "blue": "#3498db", "yellow": "#f1c40f", "purple": "#9b59b6"}
COLOR_NAMES = list(PALETTE.keys())

PATTERN_DIFFICULTIES = {
    "Легко":     {"size": 10, "time": 120, "colors": 3},
    "Нормально": {"size": 15, "time": 300, "colors": 4},
    "Сложно":    {"size": 20, "time": 420, "colors": 5},
}

class PatternGame(tk.Frame):
    def __init__(self, master, on_exit):
        super().__init__(master, bg=BG_MAIN)
        self.on_exit = on_exit
        self.difficulty = "Нормально"
        self.grid_size = PATTERN_DIFFICULTIES[self.difficulty]["size"]
        
        self.timer_id = None
        self.time_left = 0

        self.selected_color = COLOR_NAMES[0]
        self.overlay = None
        self.gameover_btn = None

        top = tk.Frame(self, bg=BG_MAIN)
        top.pack(fill="x")
        tk.Button(top, text="← В меню", font=("Courier", 10), bg="#333333", fg="#eeeeee", relief="flat", command=self.quit_to_menu).pack(side="left", padx=8, pady=6)
        tk.Button(top, text="🔄 Заново", font=("Courier", 10), bg="#333333", fg="#eeeeee", relief="flat", command=self.restart_level).pack(side="left", padx=4, pady=6)
        tk.Button(top, text="✅ Проверить", font=("Courier", 10, "bold"), bg="#2ecc71", fg="#000000", relief="flat", command=self.check_result).pack(side="left", padx=4, pady=6)
        self.timer_label = tk.Label(top, text="⏱ --", font=("Courier", 11, "bold"), fg="#2ecc71", bg=BG_MAIN)
        self.timer_label.pack(side="right", padx=10)

        self.status_label = tk.Label(self, text="", font=("Courier", 10), fg="#bbbbbb", bg=BG_MAIN)
        self.status_label.pack(fill="x", padx=10, pady=(4, 0))

        self.body = tk.Frame(self, bg=BG_MAIN)
        self.body.pack(pady=6, padx=10)

        left = tk.Frame(self.body, bg=BG_MAIN)
        left.pack(side="left", padx=10)
        self.target_title = tk.Label(left, text="ЦЕЛЬ", font=("Courier", 11, "bold"), fg="#e74c3c", bg=BG_MAIN)
        self.target_title.pack()
        self.target_container = tk.Frame(left, width=BOARD_W, height=BOARD_H, bg=BG_MAIN)
        self.target_container.pack_propagate(False)
        self.target_container.pack()
        self.target_canvas = tk.Canvas(self.target_container, bg=BG_DARK, highlightthickness=0)
        self.target_canvas.place(relx=0.5, rely=0.5, anchor="center")

        right = tk.Frame(self.body, bg=BG_MAIN)
        right.pack(side="left", padx=10)
        self.user_title = tk.Label(right, text="ВАША КАРТИНКА", font=("Courier", 11, "bold"), fg="#2ecc71", bg=BG_MAIN)
        self.user_title.pack()
        self.user_container = tk.Frame(right, width=BOARD_W, height=BOARD_H, bg=BG_MAIN)
        self.user_container.pack_propagate(False)
        self.user_container.pack()
        self.user_canvas = tk.Canvas(self.user_container, bg=BG_DARK, highlightthickness=0)
        self.user_canvas.place(relx=0.5, rely=0.5, anchor="center")
        self.user_canvas.bind("<Button-1>", self.on_click)
        self.user_canvas.bind("<B1-Motion>", self.on_drag)
        self.user_canvas.bind("<Button-3>", self.on_right_click)

        palette_bar = tk.Frame(self, bg=BG_MAIN)
        palette_bar.pack(fill="x", pady=(4, 0))
        tk.Label(palette_bar, text="Кисть:", font=("Courier", 10), fg="#bbbbbb", bg=BG_MAIN).pack(side="left", padx=(10, 6))
        self.color_buttons = {}
        for name in COLOR_NAMES:
            btn = tk.Button(palette_bar, text="", width=3, relief="flat", bg=PALETTE[name], command=lambda n=name: self.select_color(n))
            btn.pack(side="left", padx=3, ipady=5)
            self.color_buttons[name] = btn
        tk.Label(palette_bar, text="(ПКМ — Стереть)", font=("Courier", 9), fg="#777777", bg=BG_MAIN).pack(side="left", padx=10)

        diff_bar = tk.Frame(self, bg=BG_MAIN)
        diff_bar.pack(fill="x", pady=6)
        tk.Label(diff_bar, text="Сложность:", font=("Courier", 10), fg="#bbbbbb", bg=BG_MAIN).pack(side="left", padx=(10, 6))
        self.diff_buttons = {}
        for name in PATTERN_DIFFICULTIES:
            btn = tk.Button(diff_bar, text=name, font=("Courier", 9), command=lambda n=name: self.set_difficulty(n), relief="flat", padx=6, pady=2, bg="#333333", fg="#eeeeee")
            btn.pack(side="left", padx=3)
            self.diff_buttons[name] = btn

        self.highlight_buttons()
        self.highlight_color_buttons()
        self.prepare_level()
        self.show_start_screen()

    def set_difficulty(self, name):
        if name == self.difficulty and not self.overlay: return
        self.difficulty = name
        self.highlight_buttons()
        self.show_start_screen(force_show=True)
        self.prepare_level()
        self._update_overlay_text()

    def highlight_buttons(self):
        for name, btn in self.diff_buttons.items():
            btn.config(bg="#2ecc71" if name == self.difficulty else "#333333", fg="#000000" if name == self.difficulty else "#eeeeee")

    def select_color(self, name):
        self.selected_color = name
        self.highlight_color_buttons()

    def highlight_color_buttons(self):
        for name, btn in self.color_buttons.items():
            btn.config(relief="solid" if name == self.selected_color else "flat")

    def prepare_level(self):
        self._cancel_timer()
        cfg = PATTERN_DIFFICULTIES[self.difficulty]
        self.grid_size = cfg["size"]
        self.target = [[random.choice(COLOR_NAMES[:cfg["colors"]]) for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.user = [[None] * self.grid_size for _ in range(self.grid_size)]
        self.time_left = cfg["time"]
        self.game_active = False
        self.game_over = False
        self._setup_canvases()
        self.draw_target()
        self.draw_user()
        self.update_timer_label()
        self.status_label.config(text=f"Сложность: {self.difficulty}  •  Сетка: {self.grid_size}x{self.grid_size}  •  Цветов: {cfg['colors']}  •  Время: {cfg['time']} с")

    def start_game_loop(self):
        self.game_active = True
        self._tick()

    def _setup_canvases(self):
        sz = self.grid_size * PATTERN_CELL
        self.target_canvas.config(width=sz, height=sz)
        self.user_canvas.config(width=sz, height=sz)
        self.target_title.config(text=f"ЦЕЛЬ {self.grid_size}x{self.grid_size}")
        self.user_title.config(text=f"ВАША КАРТИНКА {self.grid_size}x{self.grid_size}")

    def draw_target(self):
        self.target_canvas.delete("all")
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                self.target_canvas.create_rectangle(c * PATTERN_CELL + 1, r * PATTERN_CELL + 1, c * PATTERN_CELL + PATTERN_CELL - 1, r * PATTERN_CELL + PATTERN_CELL - 1, fill=PALETTE[self.target[r][c]], outline="")

    def draw_user(self):
        self.user_canvas.delete("all")
        self.user_rects = {}
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                self.user_rects[(r, c)] = self.user_canvas.create_rectangle(c * PATTERN_CELL + 1, r * PATTERN_CELL + 1, c * PATTERN_CELL + PATTERN_CELL - 1, r * PATTERN_CELL + PATTERN_CELL - 1, fill=BG_DARK, outline="")

    def _paint_cell(self, r, c, color_name):
        self.user[r][c] = color_name
        self.user_canvas.itemconfig(self.user_rects[(r, c)], fill=PALETTE[color_name] if color_name else BG_DARK)

    def _cell_from_event(self, event):
        c, r = event.x // PATTERN_CELL, event.y // PATTERN_CELL
        if 0 <= r < self.grid_size and 0 <= c < self.grid_size: return r, c
        return None

    def on_click(self, event):
        if self.game_active and (cell := self._cell_from_event(event)): self._paint_cell(*cell, self.selected_color)

    def on_drag(self, event):
        if self.game_active and (cell := self._cell_from_event(event)): self._paint_cell(*cell, self.selected_color)

    def on_right_click(self, event):
        if self.game_active and (cell := self._cell_from_event(event)): self._paint_cell(*cell, None)

    def _cancel_timer(self):
        if self.timer_id is not None:
            self.after_cancel(self.timer_id)
            self.timer_id = None

    def _tick(self):
        if not self.game_active: return
        if self.time_left <= 0: self.check_result(timeout=True); return
        self.update_timer_label()
        self.time_left -= 1
        self.timer_id = self.after(1000, self._tick)

    def update_timer_label(self, expired=False):
        self.timer_label.config(text="⏱ Время вышло!" if expired else f"⏱ {self.time_left} с", fg="#e74c3c" if expired or self.time_left <= 10 else "#2ecc71")

    def check_result(self, timeout=False):
        if not self.game_active and not timeout: return
        self.game_active = False
        self.game_over = True
        self._cancel_timer()
        
        correct = wrong = missed = total_filled = 0
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                rect = self.user_rects[(r, c)]
                t = self.target[r][c]
                u = self.user[r][c]
                if t is not None: total_filled += 1
                if t == u: correct += 1
                elif u is not None and t is None: wrong += 1
                elif t is not None and u is None: missed += 1
                elif t != u: wrong += 1

        total_cells = self.grid_size * self.grid_size
        accuracy = (total_cells - wrong - missed) / total_cells * 100
        
        if accuracy < 50:
            verdict = "Тренируйся!"
        elif accuracy < 70:
            verdict = "Плохо :("
        elif accuracy < 85:
            verdict = "Хорошо!"
        else:
            verdict = "Супер :)"
            
        status_prefix = "Время вышло!   •" if timeout else "Результат:   •"
        self.status_label.config(text=f"{status_prefix}   Верно: {correct}  •  Лишних: {wrong}  •  Пропущено: {missed}")
        
        self.show_gameover_screen(verdict, accuracy, correct, wrong, missed)

    def show_gameover_screen(self, verdict, accuracy, correct, wrong, missed):
        if self.overlay: self.overlay.destroy()
        self.overlay = tk.Frame(self.body, bg=BG_OVERLAY)
        self.overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)
        content = tk.Frame(self.overlay, bg=BG_OVERLAY)
        content.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(content, text="РЕЗУЛЬТАТ", font=("Courier", 16, "bold"), bg=BG_OVERLAY, fg="#e74c3c").pack(pady=5)
        
        color = "#2ecc71" if accuracy >= 70 else "#f1c40f"
        tk.Label(content, text=verdict, font=("Courier", 14, "bold"), bg=BG_OVERLAY, fg=color).pack(pady=10)
        
        tk.Label(content, text=f"({accuracy:.1f}%)", font=("Courier", 10), bg=BG_OVERLAY, fg="#bbbbbb").pack(pady=(0, 10))
        
        tk.Label(content, text=f"Верно: {correct}  •  Лишних: {wrong}  •  Пропущено: {missed}", font=("Courier", 9), bg=BG_OVERLAY, fg="#777777").pack(pady=(0, 15))
        
        self.gameover_btn = tk.Button(content, text="Начать", font=("Courier", 12, "bold"), bg="#2ecc71", fg="#000000", relief="flat", padx=30, pady=6, command=self.restart_level)
        self.gameover_btn.pack()

    def restart_level(self):
        if self.overlay: self.overlay.destroy(); self.overlay = None
        self.gameover_btn = None
        self.prepare_level()
        self.start_game_loop()

    def show_start_screen(self, force_show=False):
        self.game_active = False
        if self.overlay: self.overlay.lift(); return
        self.overlay = tk.Frame(self.body, bg=BG_OVERLAY)
        self.overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)
        content = tk.Frame(self.overlay, bg=BG_OVERLAY)
        content.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(content, text="Повтори Картинку", font=("Courier", 16, "bold"), bg=BG_OVERLAY, fg="#2ecc71").pack(pady=(0, 10))
        self.overlay_subtitle = tk.Label(content, text="", font=("Courier", 10), bg=BG_OVERLAY, fg="#bbbbbb")
        self.overlay_subtitle.pack(pady=(0, 20))
        tk.Button(content, text="Начать", font=("Courier", 12, "bold"), bg="#2ecc71", fg="#000000", relief="flat", padx=30, pady=6, command=self.start_clicked).pack()
        self._update_overlay_text()

    def _update_overlay_text(self):
        if getattr(self, 'overlay_subtitle', None):
            self.overlay_subtitle.config(text=f"Сетка: {self.grid_size}x{self.grid_size}   •   Время: {PATTERN_DIFFICULTIES[self.difficulty]['time']} с")

    def start_clicked(self):
        if self.overlay: self.overlay.destroy(); self.overlay = None
        self.start_game_loop()

    def handle_key(self, event):
        key = event.keysym.lower()
        if key == "escape": self.quit_to_menu()
        elif key == "space" and self.overlay: self.start_clicked()

    def quit_to_menu(self):
        self.game_active = False
        self._cancel_timer()
        self.on_exit()


# =========================================================
#  ИГРА 3: ТЕТРИС
# =========================================================
TETRIS_CELL = 20
TETRIS_COLS = 10
TETRIS_ROWS = 20

TETRIS_DIFFICULTIES = {
    "Легко":     {"speed": 800, "points": 1},
    "Нормально": {"speed": 550, "points": 2},
    "Сложно":    {"speed": 350, "points": 3},
    "Хардкор":   {"speed": 200, "points": 4},
}

FIGURE_COLORS = {"I": "#2ecc71", "O": "#f1c40f", "T": "#9b59b6", "S": "#1e8449", "Z": "#e74c3c", "J": "#3498db", "L": "#e67e22"}
SHAPES = {
    "I": [[(0, 0), (1, 0), (2, 0), (3, 0)], [(0, 0), (0, 1), (0, 2), (0, 3)]],
    "O": [[(0, 0), (1, 0), (0, 1), (1, 1)]],
    "T": [[(1, 0), (0, 1), (1, 1), (2, 1)], [(1, 0), (1, 1), (2, 1), (1, 2)], [(0, 1), (1, 1), (2, 1), (1, 2)], [(1, 0), (0, 1), (1, 1), (1, 2)]],
    "S": [[(1, 0), (2, 0), (0, 1), (1, 1)], [(1, 0), (1, 1), (2, 1), (2, 2)]],
    "Z": [[(0, 0), (1, 0), (1, 1), (2, 1)], [(2, 0), (1, 1), (2, 1), (1, 2)]],
    "J": [[(0, 0), (0, 1), (1, 1), (2, 1)], [(1, 0), (2, 0), (1, 1), (1, 2)], [(0, 1), (1, 1), (2, 1), (2, 2)], [(1, 0), (1, 1), (0, 2), (1, 2)]],
    "L": [[(2, 0), (0, 1), (1, 1), (2, 1)], [(1, 0), (1, 1), (1, 2), (2, 2)], [(0, 1), (1, 1), (2, 1), (0, 2)], [(0, 0), (1, 0), (1, 1), (1, 2)]],
}

class Piece:
    def __init__(self, kind):
        self.kind = kind
        self.rot = 0
        self.x = TETRIS_COLS // 2 - 2
        self.y = 0
    @property
    def cells(self):
        shape = SHAPES[self.kind]
        return [(self.x + dx, self.y + dy) for dx, dy in shape[self.rot % len(shape)]]

class TetrisGame(tk.Frame):
    def __init__(self, master, on_exit):
        super().__init__(master, bg=BG_MAIN)
        self.on_exit = on_exit
        self.difficulty = "Нормально"
        self.overlay = None

        top = tk.Frame(self, bg=BG_MAIN)
        top.pack(fill="x")
        tk.Button(top, text="← В меню", font=("Courier", 10), bg="#333333", fg="#eeeeee", relief="flat", command=self.quit_to_menu).pack(side="left", padx=8, pady=6)

        self.board_frame = tk.Frame(self, bg=BG_MAIN)
        self.board_frame.pack()
        self.canvas = tk.Canvas(self.board_frame, width=TETRIS_COLS * TETRIS_CELL, height=TETRIS_ROWS * TETRIS_CELL, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(side="left")

        side = tk.Frame(self.board_frame, bg=BG_MAIN, padx=10)
        side.pack(side="left", fill="y")
        tk.Label(side, text="СЛЕДУЮЩАЯ", font=("Courier", 10, "bold"), fg="#bbbbbb", bg=BG_MAIN).pack(pady=(6, 4))
        self.next_canvas = tk.Canvas(side, width=5 * TETRIS_CELL, height=5 * TETRIS_CELL, bg=BG_DARK, highlightthickness=0)
        self.next_canvas.pack()

        self.score_label = tk.Label(self, text="", font=("Courier", 11), fg="#eeeeee", bg=BG_MAIN)
        self.score_label.pack(fill="x")

        panel = tk.Frame(self, bg=BG_MAIN)
        panel.pack(fill="x", pady=(0, 4))
        tk.Label(panel, text="Сложность:", font=("Courier", 10), fg="#bbbbbb", bg=BG_MAIN).pack(side="left", padx=(10, 6))
        self.diff_buttons = {}
        for name in TETRIS_DIFFICULTIES:
            btn = tk.Button(panel, text=name, font=("Courier", 9), command=lambda n=name: self.set_difficulty(n), relief="flat", padx=6, pady=2, bg="#333333", fg="#eeeeee")
            btn.pack(side="left", padx=3)
            self.diff_buttons[name] = btn

        self.board = [[None] * TETRIS_COLS for _ in range(TETRIS_ROWS)]
        self.piece = None
        self.next_kind = random.choice(list(SHAPES))
        self.score = 0
        self.lines = 0
        self.level = 1
        self.best = 0
        self.timer = None
        self.game_over = False
        self.running = True

        self.highlight_buttons()
        self.update_score()
        self.spawn_piece()
        self.draw()
        self.show_start_screen()

    @property
    def speed_ms(self): return max(60, TETRIS_DIFFICULTIES[self.difficulty]["speed"] - (self.level - 1) * 40)
    @property
    def points_per_line(self): return TETRIS_DIFFICULTIES[self.difficulty]["points"]

    def set_difficulty(self, name):
        if not self.game_over and not self.overlay: self.end_game()
        self.difficulty = name
        self.highlight_buttons()
        self.update_score()
        if self.overlay and hasattr(self, 'overlay_subtitle'): self._update_overlay_text()

    def highlight_buttons(self):
        for name, btn in self.diff_buttons.items():
            btn.config(bg="#2ecc71" if name == self.difficulty else "#333333", fg="#000000" if name == self.difficulty else "#eeeeee")

    def spawn_piece(self):
        self.piece = Piece(self.next_kind)
        self.next_kind = random.choice(list(SHAPES))
        self.draw_next()
        if self.collides(self.piece.cells): self.end_game()

    def collides(self, cells):
        for x, y in cells:
            if x < 0 or x >= TETRIS_COLS or y >= TETRIS_ROWS or (y >= 0 and self.board[y][x] is not None): return True
        return False

    def start(self):
        if self.timer is None and self.running and not self.game_over: self.timer = self.after(self.speed_ms, self.tick)

    def stop(self):
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None

    def tick(self):
        self.timer = None
        if self.game_over or not self.running: return
        self.piece.y += 1
        if self.collides(self.piece.cells):
            self.piece.y -= 1
            self.lock_piece()
            if self.game_over: return
        self.draw()
        self.start()

    def lock_piece(self):
        for x, y in self.piece.cells:
            if 0 <= y < TETRIS_ROWS: self.board[y][x] = FIGURE_COLORS[self.piece.kind]
        cleared = sum(all(c is not None for c in self.board[y]) for y in range(TETRIS_ROWS))
        if cleared:
            self.lines += cleared
            self.score += self.points_per_line * cleared * 10
            self.best = max(self.best, self.score)
            self.level = 1 + self.lines // 10
            self.update_score()
            self.board = [[None] * TETRIS_COLS for _ in range(cleared)] + [row for row in self.board if None in row]
        self.spawn_piece()

    def end_game(self):
        self.game_over = True
        self.stop()
        self.draw()
        self.show_gameover_screen()

    def update_score(self):
        self.score_label.config(text=f"  Счёт: {self.score}     Рекорд: {self.best}     Линии: {self.lines}     Уровень: {self.level}     Сложность: {self.difficulty}  ")

    def draw(self):
        self.canvas.delete("all")
        for y in range(TETRIS_ROWS):
            for x in range(TETRIS_COLS):
                if self.board[y][x]:
                    self.canvas.create_rectangle(x * TETRIS_CELL + 1, y * TETRIS_CELL + 1, x * TETRIS_CELL + TETRIS_CELL - 1, y * TETRIS_CELL + TETRIS_CELL - 1, fill=self.board[y][x], outline="")
        if self.piece and not self.game_over:
            for x, y in self.piece.cells:
                if y >= 0: self.canvas.create_rectangle(x * TETRIS_CELL + 1, y * TETRIS_CELL + 1, x * TETRIS_CELL + TETRIS_CELL - 1, y * TETRIS_CELL + TETRIS_CELL - 1, fill=FIGURE_COLORS[self.piece.kind], outline="")

    def draw_next(self):
        self.next_canvas.delete("all")
        cells = SHAPES[self.next_kind][0]
        min_x, min_y = min(x for x, y in cells), min(y for x, y in cells)
        max_x, max_y = max(x for x, y in cells), max(y for x, y in cells)
        off_x, off_y = (5 - (max_x - min_x + 1)) // 2 - min_x, (5 - (max_y - min_y + 1)) // 2 - min_y
        for x, y in cells:
            self.next_canvas.create_rectangle((x + off_x) * TETRIS_CELL + 1, (y + off_y) * TETRIS_CELL + 1, (x + off_x) * TETRIS_CELL + TETRIS_CELL - 1, (y + off_y) * TETRIS_CELL + TETRIS_CELL - 1, fill=FIGURE_COLORS[self.next_kind], outline="")

    def show_gameover_screen(self):
        if self.overlay: self.overlay.destroy()
        self.overlay = tk.Frame(self.board_frame, bg=BG_OVERLAY)
        self.overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)
        content = tk.Frame(self.overlay, bg=BG_OVERLAY)
        content.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(content, text="GAME OVER", font=("Courier", 18, "bold"), bg=BG_OVERLAY, fg="#e74c3c").pack(pady=5)
        tk.Label(content, text=f"Счёт: {self.score}", font=("Courier", 14, "bold"), bg=BG_OVERLAY, fg="#ffffff").pack(pady=8)
        tk.Button(content, text="Начать заново", font=("Courier", 12, "bold"), bg="#2ecc71", fg="#000000", relief="flat", padx=25, pady=6, command=self.restart).pack()

    def show_start_screen(self):
        self.stop()
        self.running = False
        if self.overlay: self.overlay.destroy()
        self.overlay = tk.Frame(self.board_frame, bg=BG_OVERLAY)
        self.overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)
        content = tk.Frame(self.overlay, bg=BG_OVERLAY)
        content.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(content, text="ТЕТРИС", font=("Courier", 18, "bold"), bg=BG_OVERLAY, fg="#2ecc71").pack(pady=(0, 10))
        self.overlay_subtitle = tk.Label(content, text="", font=("Courier", 10), bg=BG_OVERLAY, fg="#bbbbbb")
        self.overlay_subtitle.pack(pady=(0, 20))
        tk.Button(content, text="Начать", font=("Courier", 12, "bold"), bg="#2ecc71", fg="#000000", relief="flat", padx=30, pady=6, command=self.start_clicked).pack()
        self._update_overlay_text()

    def _update_overlay_text(self):
        if hasattr(self, 'overlay_subtitle') and self.overlay_subtitle:
            self.overlay_subtitle.config(text=f"Сложность: {self.difficulty}")

    def start_clicked(self):
        if self.overlay: self.overlay.destroy(); self.overlay = None
        self.running = True
        self.start()

    def handle_key(self, event):
        key = event.keysym.lower()
        if key == "escape": self.quit_to_menu(); return
        if key == "space":
            if self.game_over: self.restart()
            elif self.overlay: self.start_clicked()
            else: self.hard_drop()
            return
        if self.overlay or self.game_over or not self.piece: return
        
        if key in ("left", "a", "ф"):
            self.piece.x -= 1
            if self.collides(self.piece.cells): self.piece.x += 1
        elif key in ("right", "d", "в"):
            self.piece.x += 1
            if self.collides(self.piece.cells): self.piece.x -= 1
        elif key in ("down", "s", "ы"):
            self.piece.y += 1
            if self.collides(self.piece.cells): self.piece.y -= 1; self.lock_piece()
        elif key in ("up", "w", "ц"):
            old_rot = self.piece.rot
            self.piece.rot = (self.piece.rot + 1) % len(SHAPES[self.piece.kind])
            if self.collides(self.piece.cells): self.piece.rot = old_rot
        self.draw()

    def hard_drop(self):
        if not self.piece: return
        while not self.collides(self.piece.cells): self.piece.y += 1
        self.piece.y -= 1
        self.lock_piece()
        self.draw()

    def restart(self):
        if self.overlay: self.overlay.destroy(); self.overlay = None
        self.stop()
        self.board = [[None] * TETRIS_COLS for _ in range(TETRIS_ROWS)]
        self.score = self.lines = 0
        self.level = 1
        self.game_over = False
        self.running = True
        self.next_kind = random.choice(list(SHAPES))
        self.spawn_piece()
        self.update_score()
        self.draw()
        self.start()

    def quit_to_menu(self):
        self.stop()
        self.running = False
        self.on_exit()

# =========================================================
#  ГЛАВНОЕ МЕНЮ
# =========================================================
class MainMenu(tk.Frame):
    def __init__(self, master, on_choose):
        super().__init__(master, bg=BG_MAIN)
        self.on_choose = on_choose

        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=20)

        tk.Label(container, text="ГЛАВНОЕ МЕНЮ", font=("Courier", 22, "bold"), fg="#2ecc71", bg=BG_MAIN).pack(pady=(30, 20))
        tk.Label(container, text="Выбери игру:", font=("Courier", 12), fg="#bbbbbb", bg=BG_MAIN).pack(pady=(0, 12))

        games = {"Змейка": SnakeGame, "Повтори Картинку": PatternGame, "Тетрис": TetrisGame}
        for name in games:
            tk.Button(container, text=name, font=("Courier", 14, "bold"), width=18, pady=6, bg="#333333", fg="#eeeeee", relief="flat", activebackground="#2ecc71", activeforeground="#000", command=lambda n=name: self.on_choose(n)).pack(pady=8)

        # ДОБАВЛЕНИЕ ОТСТУПА ПОСЛЕ КНОПКИ ТЕТРИС
        tk.Frame(container, bg=BG_MAIN, height=40).pack()

# =========================================================
#  ЗАСТАВКА
# =========================================================
class Splash(tk.Frame):
    def __init__(self, master, on_finish, duration=2000):
        super().__init__(master, bg=BG_DARK)
        self.on_finish = on_finish
        self.config(width=420, height=420)
        self.pack_propagate(False)
        center_frame = tk.Frame(self, bg=BG_DARK)
        center_frame.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(center_frame, text="🎮", font=("Courier", 64), fg="#2ecc71", bg=BG_DARK).pack(pady=(0, 10))
        tk.Label(center_frame, text="LEQUBAE GAMES", font=("Courier", 24, "bold"), fg="#ffffff", bg=BG_DARK).pack()
        self.after(duration, self.on_finish)

# =========================================================
#  ПРИЛОЖЕНИЕ
# =========================================================
class App:
    def __init__(self, root):
        self.root = root
        self.current = None
        self.show_splash()

    def _swap(self, widget):
        if self.current is not None:
            self.current.destroy()
        self.current = widget
        widget.pack(fill="both", expand=True)
        self.root.geometry("")
        if isinstance(widget, Splash):
            self.root.geometry("420x420")

    def show_splash(self):
        self._swap(Splash(self.root, on_finish=self.show_menu))

    def show_menu(self):
        self._swap(MainMenu(self.root, on_choose=self.start_game))
        self.root.unbind("<Key>")

    def start_game(self, name):
        games = {"Змейка": SnakeGame, "Повтори Картинку": PatternGame, "Тетрис": TetrisGame}
        game = games[name](self.root, on_exit=self.show_menu)
        self._swap(game)
        self.root.bind("<Key>", game.handle_key)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Python Games")
    root.configure(bg=BG_MAIN)
    root.resizable(False, False)
    App(root)
    root.mainloop()