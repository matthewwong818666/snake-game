import random
import tkinter as tk


CELL_SIZE = 24
GRID_WIDTH = 24
GRID_HEIGHT = 20
START_SPEED_MS = 120
MIN_SPEED_MS = 55


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("贪吃蛇")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=GRID_WIDTH * CELL_SIZE,
            height=GRID_HEIGHT * CELL_SIZE,
            bg="#111827",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.status = tk.Label(
            root,
            text="方向键/WASD 移动  空格暂停  Enter 重开",
            bg="#0f172a",
            fg="#e5e7eb",
            padx=12,
            pady=8,
            font=("Microsoft YaHei UI", 10),
        )
        self.status.pack(fill="x")

        self.root.bind("<KeyPress>", self.on_key_press)
        self.reset()

    def reset(self):
        center_x = GRID_WIDTH // 2
        center_y = GRID_HEIGHT // 2
        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y),
        ]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.speed_ms = START_SPEED_MS
        self.paused = False
        self.game_over = False
        self.food = self.spawn_food()
        self.draw()
        self.schedule_next_tick()

    def spawn_food(self):
        empty_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        return random.choice(empty_cells)

    def schedule_next_tick(self):
        if hasattr(self, "after_id"):
            self.root.after_cancel(self.after_id)
        self.after_id = self.root.after(self.speed_ms, self.tick)

    def tick(self):
        if self.paused or self.game_over:
            self.schedule_next_tick()
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        move_x, move_y = self.direction
        new_head = (head_x + move_x, head_y + move_y)

        if self.hit_wall(new_head) or new_head in self.snake:
            self.game_over = True
            self.draw()
            self.schedule_next_tick()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.speed_ms = max(MIN_SPEED_MS, START_SPEED_MS - self.score * 3)
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        self.draw()
        self.schedule_next_tick()

    def hit_wall(self, position):
        x, y = position
        return x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT

    def on_key_press(self, event):
        key = event.keysym.lower()
        directions = {
            "up": (0, -1),
            "w": (0, -1),
            "down": (0, 1),
            "s": (0, 1),
            "left": (-1, 0),
            "a": (-1, 0),
            "right": (1, 0),
            "d": (1, 0),
        }

        if key in ("return", "kp_enter"):
            self.reset()
            return

        if key == "space":
            if not self.game_over:
                self.paused = not self.paused
                self.draw()
            return

        if key not in directions or self.game_over:
            return

        new_direction = directions[key]
        if not self.is_reverse(new_direction):
            self.next_direction = new_direction

    def is_reverse(self, new_direction):
        return (
            self.direction[0] + new_direction[0] == 0
            and self.direction[1] + new_direction[1] == 0
        )

    def draw(self):
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_food()
        self.draw_snake()
        self.draw_overlay()
        self.status.config(text=self.status_text())

    def draw_grid(self):
        for x in range(0, GRID_WIDTH * CELL_SIZE, CELL_SIZE):
            self.canvas.create_line(x, 0, x, GRID_HEIGHT * CELL_SIZE, fill="#1f2937")
        for y in range(0, GRID_HEIGHT * CELL_SIZE, CELL_SIZE):
            self.canvas.create_line(0, y, GRID_WIDTH * CELL_SIZE, y, fill="#1f2937")

    def draw_food(self):
        x, y = self.food
        pad = 4
        self.canvas.create_oval(
            x * CELL_SIZE + pad,
            y * CELL_SIZE + pad,
            (x + 1) * CELL_SIZE - pad,
            (y + 1) * CELL_SIZE - pad,
            fill="#ef4444",
            outline="",
        )

    def draw_snake(self):
        for index, (x, y) in enumerate(self.snake):
            pad = 2
            color = "#22c55e" if index == 0 else "#16a34a"
            self.canvas.create_rectangle(
                x * CELL_SIZE + pad,
                y * CELL_SIZE + pad,
                (x + 1) * CELL_SIZE - pad,
                (y + 1) * CELL_SIZE - pad,
                fill=color,
                outline="",
            )

    def draw_overlay(self):
        if not self.paused and not self.game_over:
            return

        message = "暂停中" if self.paused else "游戏结束"
        hint = "按空格继续" if self.paused else "按 Enter 重新开始"
        width = GRID_WIDTH * CELL_SIZE
        height = GRID_HEIGHT * CELL_SIZE

        self.canvas.create_rectangle(0, 0, width, height, fill="#020617", stipple="gray50")
        self.canvas.create_text(
            width // 2,
            height // 2 - 20,
            text=message,
            fill="#f8fafc",
            font=("Microsoft YaHei UI", 28, "bold"),
        )
        self.canvas.create_text(
            width // 2,
            height // 2 + 20,
            text=hint,
            fill="#cbd5e1",
            font=("Microsoft YaHei UI", 13),
        )

    def status_text(self):
        state = "暂停" if self.paused else "进行中"
        if self.game_over:
            state = "结束"
        return f"分数：{self.score}    状态：{state}    方向键/WASD 移动  空格暂停  Enter 重开"


def main():
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
