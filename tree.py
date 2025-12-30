import math
import utils
import random


class Tree:
    BRANCH_COLOUR = ((200, 220), (100, 140), (0, 0))  #range of rgb values
    ANGLE_STD_DEV = math.radians(4)
    LEN_SCALE = 0.4
    MAX_INITIAL_WIDTH = 6
    MEAN_BRANCHES = 2
    BRANCHES_STD_DEV = 0.5

    def __init__(self, window, root_pos, options):
        self.window = window
        self.root_x, self.root_y = root_pos
        self.options = options

class Leaves:
    NUM_LEAVES = 2

    def __init__(self, window, branch_end, options):
        self.window = window
        self.branch_x, self.branch_y = branch_end
        self.options = options
        self.num_leaves = int(self.branch_y // 10 + 3)

    def draw(self, colour):
        for _ in range(self.num_leaves):
            vel = utils.Vector(random.uniform(-2, 2), random.uniform(0, 1))  #random starting velocity for the leaves to step along
            vel.normalise()
            pos = utils.Vector(self.branch_x, self.branch_y)

            for i in range(self.options.leaf_len):
                pos += vel
                
                char = random.choice(self.options.leaf_chars)

                if self.options.instant:
                    self.window.set_char_instant(pos.x, pos.y, char, colour, False)
                else:
                    self.window.set_char_wait(pos.x, pos.y, char, colour, False, self.options.wait_time)


class XmasTree(Tree):

    def __init__(self, window, root_pos, options):
        super().__init__(window, root_pos, options)
        self.colour = random.choice([
                    (random.randint(40, 125), 170, 255),
                    (random.randint(0, 30), random.randint(80, 120), random.randint(0, 30)),
                    (random.randint(120, 180), random.randint(60, 120), random.randint(180, 255)),
                    (random.randint(200, 230), random.randint(220, 240), random.randint(240, 255)),
                    (random.randint(0, 60), random.randint(180, 220), random.randint(180, 220)),
                    (random.randint(0, 50), random.randint(130, 180), random.randint(150, 200))
        ])

    def get_end_coords(self, start_x, start_y, length, theta):
        x = start_x + length * math.sin(theta)
        y = start_y + length * math.cos(theta)

        return x, y
    
    def get_initial_params(self):
        initial_width = self.options.initial_len // 5
        initial_angle = random.normalvariate(0, XmasTree.ANGLE_STD_DEV)

        #ensure the width is in a suitable range
        initial_width = max(0, initial_width)
        initial_width = min(XmasTree.MAX_INITIAL_WIDTH, initial_width)

        return initial_width, initial_angle
    
    def draw_branch(self, x, y, layer, length, width, theta, max_layer, x_dev, direction):
        if layer >= max_layer:
            # если закомментировать следующие две строчки, можно увидеть дерево без хвои
            leaves = Leaves(self.window, (x, y), self.options)
            leaves.draw(self.colour)
            return
        
        end_x, end_y = self.get_end_coords(x, y, length, theta)
        self.window.draw_line((x + x_dev, y), (end_x, end_y), XmasTree.BRANCH_COLOUR, round(width))
        x_dev = 0
        self.draw_end_branches(x, y, layer, length, width, theta, max_layer, x_dev, direction=direction)

    def draw_end_branches(self, start_x, start_y, layer, length, width, theta, max_layer, x_dev, direction):
        sign = 1
        num_branches = max(0, round(random.normalvariate(XmasTree.MEAN_BRANCHES, XmasTree.BRANCHES_STD_DEV)))

        step = length / num_branches if num_branches != 0 else 0

        new_width = max(1, width - 1)
        new_length = length * XmasTree.LEN_SCALE

        for i in range(num_branches):
            dist_up_branch = (i + 1) * step
            match direction: # обожаю эту фишку нового питона
                case "right":
                    new_theta = theta + sign * random.normalvariate(self.options.angle_mean, XmasTree.ANGLE_STD_DEV)
                case "left":
                    new_theta = theta - sign * random.normalvariate(self.options.angle_mean, XmasTree.ANGLE_STD_DEV) 

            x, y = self.get_end_coords(start_x, start_y, dist_up_branch, theta)  #start point of new branch

            self.draw_branch(x, y, layer + 1, new_length, new_width, new_theta, max_layer, x_dev, direction=direction)

            sign *= 0.35  #ensure next branch is on opposite side of the parent

    def x_draw_parent_branch(self, x, y, direction, max_layer):
        height = int(44 - y if y < 44 else 0)
        max_layer = max (2, max_layer)
        lenghth = int(2*max_layer + 2 + random.randint(0, 2))
        widght = int(height // 30 + 1)
        # print(f"height={height}, layer={max_layer}, lenghth={lenghth}, widght={widght}")
        match direction:
            case "right":
                rads = 140 - max_layer * 8
                x_dev = 1
            case "left":
                rads = 220 + max_layer * 8
                x_dev = -1
        theta = math.radians(rads)
        self.draw_branch(x=x, y=y, layer=1, length=lenghth, width=widght, theta=theta, max_layer=max_layer, x_dev=x_dev, direction=direction)
            

    def draw(self):
        initial_width, initial_angle = self.get_initial_params()

        # generating trunc of the tree
        end_x, end_y = self.get_end_coords(self.root_x, self.root_y, 10, math.radians(0))
        self.window.draw_line((self.root_x, self.root_y), (end_x, end_y), XmasTree.BRANCH_COLOUR, round(initial_width))
        leaves = Leaves(self.window, (end_x, end_y), self.options)
        leaves.draw(self.colour)
        x2, y2 = self.get_end_coords(end_x, end_y, 15, math.radians(0)) # да, я слегка подзабил на названия переменных здес
        self.window.draw_line((end_x, end_y), (x2, y2), XmasTree.BRANCH_COLOUR, 2)
        leaves = Leaves(self.window, (x2, y2), self.options)
        leaves.draw(self.colour)
        x1, y1 = x2, y2
        x2, y2 = self.get_end_coords(x1, y1, 15, math.radians(0))
        self.window.draw_line((x1, y1), (x2, y2), XmasTree.BRANCH_COLOUR, 1)
        leaves = Leaves(self.window, (x2, y2), self.options)
        leaves.draw(self.colour)
        

        # smart generating branch
        sides = ["right", "left"]
        for side in sides:
            l = 2
            branch_dev = random.randint(3, 4)
            for i in range (5):
                self.x_draw_parent_branch(x2, y2 - branch_dev, side, max_layer=l)
                l += 1
                branch_dev += random.randint(6, 7)
