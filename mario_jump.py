import tkinter as tk
import math

class UltimateCoinMario:
    def __init__(self, root):
        self.root = root
        self.root.title("Super Mario Bros - 10 Levels with COINS!")
        
        self.width = 1000
        self.height = 600
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="#5c94fc")
        self.canvas.pack()
        
        # 游戏数据栏
        self.current_level = 1
        self.score = 0
        self.coins_collected = 0  # 收集的金币总数
        self.lives = 3
        self.game_over = False
        
        # 动画计数器（让金币产生闪烁效果）
        self.animation_frame = 0
        
        # 10个复刻关卡设计：[地面坑洞], [?砖块x, y, 是否被顶过], [空中金币x, y, 是否存在], [板栗怪], 城堡x
        self.levels_data = {
            1: {"gaps": [], "bricks": [[300, 380, False], [340, 380, False], [380, 380, False]], "coins": [[340, 300], [500, 450], [550, 450]], "enemies": [600], "castle": 900},
            2: {"gaps": [[400, 500]], "bricks": [[200, 360, False], [600, 340, False]], "coins": [[200, 280], [600, 260]], "enemies": [650], "castle": 900},
            3: {"gaps": [[300, 400], [650, 750]], "bricks": [[450, 350, False], [490, 350, False]], "coins": [[450, 270], [490, 270]], "enemies": [550], "castle": 920},
            4: {"gaps": [], "bricks": [[200, 400, False], [400, 320, False], [600, 240, False]], "coins": [[400, 240], [600, 160]], "enemies": [450, 750], "castle": 900},
            5: {"gaps": [[200, 350]], "bricks": [[400, 380, False], [440, 380, False], [480, 380, False]], "coins": [[440, 300]], "enemies": [600], "castle": 900},
            6: {"gaps": [[500, 650]], "bricks": [[220, 360, False], [780, 360, False]], "coins": [[300, 420], [700, 420]], "enemies": [350, 800], "castle": 920},
            7: {"gaps": [[300, 380], [550, 630]], "bricks": [[420, 340, False], [460, 340, False]], "coins": [[440, 260]], "enemies": [480], "castle": 900},
            8: {"gaps": [[150, 250], [450, 550], [750, 850]], "bricks": [[320, 360, False], [620, 300, False]], "coins": [[320, 280], [620, 220]], "enemies": [380, 680], "castle": 930},
            9: {"gaps": [[200, 500]], "bricks": [[250, 280, False], [300, 280, False], [600, 360, False]], "coins": [[275, 200]], "enemies": [650, 750], "castle": 910},
            10: {"gaps": [[250, 350], [550, 650]], "bricks": [[150, 380, False], [450, 280, False], [750, 360, False]], "coins": [[450, 200], [200, 420]], "enemies": [200, 480, 820], "castle": 900}
        }
        
        # 顶砖块弹出的特效金币动画列表：[x, y, 向上剩余帧数]
        self.popped_coins = []
        
        # 马里奥物理参数
        self.mario_w, self.mario_h = 24, 38
        self.mario_speed = 6
        self.gravity = 0.7
        self.jump_force = -13.5
        
        # 按键
        self.keys = {"Left": False, "Right": False, "Jump": False}
        self.root.bind("<KeyPress>", self.press_key)
        self.root.bind("<KeyRelease>", self.release_key)
        
        self.load_level()
        self.game_loop()

    def load_level(self):
        if self.current_level > 10:
            self.game_over = True
            return
            
        self.mario_x = 80
        self.mario_y = 500
        self.mario_vx = 0
        self.mario_vy = 0
        self.is_grounded = False
        
        # 深度复制当前关卡的可变数据，防止重开时金币不刷新
        lvl = self.levels_data[self.current_level]
        
        # 重新初始化本关金币状态 [x, y, 是否存在]
        self.current_coins = [[c[0], c[1], True] for c in lvl["coins"]]
        # 重新初始化砖块状态 [x, y, 是否被顶过]
        self.current_bricks = [[b[0], b[1], False] for b in lvl["bricks"]]
        
        # 敌人列表
        self.enemies = []
        for ex in lvl["enemies"]:
            self.enemies.append([ex, 485, -1, 2.0 + (self.current_level * 0.3), True])
            
        self.popped_coins = []
        self.draw_scene()

    def press_key(self, event):
        if event.keysym in ['a', 'A', 'Left']: self.keys["Left"] = True
        if event.keysym in ['d', 'D', 'Right']: self.keys["Right"] = True
        if event.keysym in ['w', 'W', 'space', 'Up']: self.keys["Jump"] = True

    def release_key(self, event):
        if event.keysym in ['a', 'A', 'Left']: self.keys["Left"] = False
        if event.keysym in ['d', 'D', 'Right']: self.keys["Right"] = False
        if event.keysym in ['w', 'W', 'space', 'Up']: self.keys["Jump"] = False

    def draw_scene(self):
        self.canvas.delete("all")
        
        if self.game_over:
            if self.current_level > 10:
                self.canvas.create_text(500, 260, text="THANK YOU MARIO!", font=("Courier", 36, "bold"), fill="yellow")
                self.canvas.create_text(500, 320, text=f"YOU BEAT THE GAME! COINS: {self.coins_collected}", font=("Courier", 22), fill="white")
            else:
                self.canvas.create_text(500, 260, text="GAME OVER", font=("Courier", 40, "bold"), fill="red")
                self.canvas.create_text(500, 320, text="Close and Run again to restart", font=("Courier", 20), fill="white")
            return

        lvl = self.levels_data[self.current_level]
        
        # 1. 绘制橙红色土地
        start_x = 0
        for gap in lvl["gaps"]:
            if start_x < gap[0]:
                self.canvas.create_rectangle(start_x, 500, gap[0], 600, fill="#e45c10", outline="#c84c0c", width=3)
            start_x = gap[1]
        if start_x < 1000:
            self.canvas.create_rectangle(start_x, 500, 1000, 600, fill="#e45c10", outline="#c84c0c", width=3)
            
        # 2. 绘制金币问号砖块
        for brk in self.current_bricks:
            bx, by, popped = brk[0], brk[1], brk[2]
            if not popped: # 没被顶过，显示亮丽的黄橙色问号砖
                self.canvas.create_rectangle(bx, by, bx+36, by+36, fill="#c84c0c", outline="black")
                self.canvas.create_rectangle(bx+4, by+4, bx+32, by+32, fill="#e45c10", width=0)
                self.canvas.create_text(bx+18, by+18, text="?", font=("Courier", 18, "bold"), fill="#c84c0c")
            else: # 被顶过了，变成死沉的深灰色空砖块
                self.canvas.create_rectangle(bx, by, bx+36, by+36, fill="#707070", outline="black")
                self.canvas.create_rectangle(bx+4, by+4, bx+32, by+32, fill="#505050", width=0)

        # 3. 绘制空中悬浮的金币（带有动态闪烁金色）
        coin_color = "#fcc018" if self.animation_frame % 20 < 10 else "#fcd878"
        for cn in self.current_coins:
            if cn[2]: # 如果还没被吃掉
                cx, cy = cn[0], cn[1]
                self.canvas.create_oval(cx-8, cy-14, cx+8, cy+14, fill=coin_color, outline="#b88800", width=2)
                self.canvas.create_line(cx, cy-8, cx, cy+8, fill="#b88800", width=2)

        # 4. 绘制顶砖块飞出来的特效金币
        for pc in self.popped_coins:
            px, py = pc[0], pc[1]
            self.canvas.create_oval(px-6, py-12, px+6, py+12, fill="#fcc018", outline="#b88800", width=2)

        # 5. 绘制城堡与旗帜
        cx = lvl["castle"]
        self.canvas.create_rectangle(cx, 380, cx+80, 500, fill="#b4b4b4", outline="black", width=2) 
        self.canvas.create_rectangle(cx+25, 440, cx+55, 500, fill="#c84c0c", width=0) 
        self.canvas.create_line(cx-30, 500, cx-30, 240, fill="white", width=4) 
        self.canvas.create_polygon(cx-30, 240, cx-65, 255, cx-30, 270, fill="#b80000") 

        # 6. 完美复刻原版顶部经典 HUD 数据条（加入了 COIN 计数器）
        self.canvas.create_text(160, 30, text=f"MARIO      COIN     SCORE", font=("Courier", 20, "bold"), fill="white")
        self.canvas.create_text(160, 55, text=f" {self.lives} x ❤     x{str(self.coins_collected).zfill(2)}     {str(self.score).zfill(6)}", font=("Courier", 20, "bold"), fill="white")
        self.canvas.create_text(550, 30, text="WORLD", font=("Courier", 20, "bold"), fill="white")
        self.canvas.create_text(550, 55, text=f" 1-{self.current_level}", font=("Courier", 20, "bold"), fill="white")

        # 7. 绘制板栗怪
        for en in self.enemies:
            if en[4]:
                ex, ey = en[0], en[1]
                self.canvas.create_oval(ex-16, ey-16, ex+16, ey+16, fill="#a42800", outline="black") 
                self.canvas.create_rectangle(ex-12, ey+10, ex+12, ey+16, fill="#c84c0c", width=0)    

        # 8. 绘制经典马里奥
        mx, my = self.mario_x, self.mario_y
        self.canvas.create_rectangle(mx-10, my-24, mx+10, my, fill="#0000a8", width=0)          
        self.canvas.create_rectangle(mx-10, my-32, mx+10, my-24, fill="#b80000", width=0)       
        self.canvas.create_oval(mx-8, my-40, mx+8, my-32, fill="#fcbcc4", width=0) 
        self.canvas.create_rectangle(mx-12, my-43, mx+10, my-39, fill="#b80000", width=0)       

    def handle_physics(self):
        if self.keys["Left"]:    self.mario_vx = -self.mario_speed
        elif self.keys["Right"]: self.mario_vx = self.mario_speed
        else: self.mario_vx = 0
        
        self.mario_x += self.mario_vx
        
        # 记录头部撞击检测前的老纵向速度
        old_mario_vy = self.mario_vy
        
        self.mario_vy += self.gravity
        self.mario_y += self.mario_vy
        
        if self.mario_x < self.mario_w//2: self.mario_x = self.mario_w//2
        
        self.is_grounded = False
        lvl = self.levels_data[self.current_level]
        
        # 坑洞死区
        in_gap = False
        for gap in lvl["gaps"]:
            if gap[0] < self.mario_x < gap[1]:
                in_gap = True
                
        if self.mario_y >= 500 and not in_gap:
            self.mario_y = 500
            self.mario_vy = 0
            self.is_grounded = True
            
        # 砖块双向碰撞判定（踩上去 or 用头顶）
        for brk in self.current_bricks:
            bx, by, popped = brk[0], brk[1], brk[2]
            # 横向范围匹配
            if bx - 10 <= self.mario_x <= bx + 46:
                # 1. 从上往下：站在砖块上
                if self.mario_vy >= 0 and (by - 6 <= self.mario_y <= by + self.mario_vy + 2):
                    self.mario_y = by
                    self.mario_vy = 0
                    self.is_grounded = True
                # 2. 从下往上：用头顶撞砖块底面
                elif old_mario_vy < 0 and (by + 30 <= (self.mario_y - self.mario_h) <= by + 42):
                    self.mario_y = by + 38 + self.mario_h # 弹回
                    self.mario_vy = 1 # 变为下坠
                    if not popped: # 如果还没被顶过，爆出金币！
                        brk[2] = True # 标记为已被顶过
                        self.score += 100
                        self.coins_collected += 1
                        # 在砖块上方生成一颗向上飞的特效金币
                        self.popped_coins.append([bx+18, by-10, 15])

        if self.keys["Jump"] and self.is_grounded:
            self.mario_vy = self.jump_force
            self.is_grounded = False

        if self.mario_y > 630:
            self.mario_hurt()

    def handle_game_events(self):
        lvl = self.levels_data[self.current_level]
        
        # 1. 飞空金币动画逻辑
        for pc in self.popped_coins[:]:
            pc[1] -= 4  # 金币往上飞
            pc[2] -= 1  # 动画生命帧递减
            if pc[2] <= 0:
                self.popped_coins.remove(pc)

        # 2. 空中悬浮金币收集判定
        for cn in self.current_coins:
            if cn[2]: # 如果金币还在
                if abs(self.mario_x - cn[0]) < 20 and (cn[1]-20 <= self.mario_y - 15 <= cn[1]+20):
                    cn[2] = False # 吃掉金币
                    self.coins_collected += 1
                    self.score += 200

        # 3. 怪物巡逻与踩踩
        for en in self.enemies:
            if not en[4]: continue
            en[0] += en[2] * en[3]
            if en[0] < 120 or en[0] > 880: en[2] *= -1
                
            dist_x = abs(self.mario_x - en[0])
            if dist_x < 22 and (en[1] - 25 <= self.mario_y <= en[1] + 12):
                if self.mario_vy > 1: 
                    en[4] = False
                    self.mario_vy = -8 
                    self.score += 200
                else: 
                    self.mario_hurt()
                    return

        # 4. 抵达城堡通关
        if self.mario_x >= lvl["castle"] - 25:
            self.score += 1000
            self.current_level += 1
            self.load_level()

    def mario_hurt(self):
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
        else:
            self.load_level()

    def game_loop(self):
        if not self.game_over:
            self.animation_frame += 1 # 刷新动画帧
            self.handle_physics()
            self.handle_game_events()
            self.draw_scene()
            self.root.after(16, self.game_loop)
        else:
            self.draw_scene()

if __name__ == "__main__":
    window = tk.Tk()
    game = UltimateCoinMario(window)
    window.mainloop()
