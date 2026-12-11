"""Procedural Perlin terrain and A* pathfinding."""
import heapq
import math
import random

import pygame

CELL = 40


class Terrain:
    def __init__(self, bounds, seed=None):
        self.bounds = pygame.Rect(bounds)
        self.seed = seed if seed is not None else random.randrange(1_000_000)
        self.cols = math.ceil(self.bounds.width / CELL)
        self.rows = math.ceil(self.bounds.height / CELL)
        rng = random.Random(self.seed)
        gradients = {}

        def gradient(ix, iy):
            if (ix, iy) not in gradients:
                angle = rng.random() * math.tau
                gradients[ix, iy] = pygame.Vector2(math.cos(angle), math.sin(angle))
            return gradients[ix, iy]

        def fade(t):
            return 6 * t**5 - 15 * t**4 + 10 * t**3

        def noise(x, y):
            ix, iy = math.floor(x), math.floor(y)
            fx, fy = x - ix, y - iy
            dots = [gradient(ix + dx, iy + dy).dot((fx - dx, fy - dy))
                    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))]
            u, v = fade(fx), fade(fy)
            return (dots[0] * (1-u) * (1-v) + dots[1] * u * (1-v)
                    + dots[2] * (1-u) * v + dots[3] * u * v) * 1.55

        self.blocked = set()
        for y in range(self.rows):
            for x in range(self.cols):
                world_x, world_y = (x + .5) * CELL, (y + .5) * CELL
                center_dist = pygame.Vector2(world_x, world_y).distance_to(self.bounds.center)
                if center_dist < 115 or x < 2 or y < 2 or x >= self.cols - 2 or y >= self.rows - 2:
                    continue
                if noise(x * .19 + 11, y * .19 - 7) > .19:
                    self.blocked.add((x, y))

    def cell_at(self, pos):
        x = int((pos[0] - self.bounds.left) // CELL)
        y = int((pos[1] - self.bounds.top) // CELL)
        return max(0, min(self.cols - 1, x)), max(0, min(self.rows - 1, y))

    def is_blocked(self, cell):
        return cell in self.blocked

    def segment_hits_rock(self, start, end, radius=0):
        """Sample the entire segment so fast projectiles cannot skip rocks."""
        start, end = pygame.Vector2(start), pygame.Vector2(end)
        distance = start.distance_to(end)
        steps = max(1, math.ceil(distance / max(2, radius * .5)))
        for index in range(steps + 1):
            point = start.lerp(end, index / steps)
            cell = self.cell_at(point)
            if cell not in self.blocked:
                continue
            rect = pygame.Rect(self.bounds.left + cell[0] * CELL,
                               self.bounds.top + cell[1] * CELL, CELL, CELL)
            if rect.inflate(radius * 2, radius * 2).collidepoint(point):
                return True
        return False

    def resolve_circle(self, pos, radius):
        for x, y in self.blocked:
            rect = pygame.Rect(self.bounds.left + x * CELL,
                               self.bounds.top + y * CELL, CELL, CELL)
            nearest = pygame.Vector2(max(rect.left, min(pos.x, rect.right)),
                                     max(rect.top, min(pos.y, rect.bottom)))
            delta = pos - nearest
            if delta.length_squared() < radius * radius:
                if delta.length_squared() == 0:
                    delta = pygame.Vector2(0, -1)
                pos += delta.normalize() * (radius - delta.length() + .5)

    def draw(self, surface):
        for x, y in self.blocked:
            rect = pygame.Rect(self.bounds.left + x * CELL,
                               self.bounds.top + y * CELL, CELL, CELL)
            pygame.draw.rect(surface, (14, 24, 38), rect)
            pygame.draw.rect(surface, (35, 81, 105), rect, 1)
            pygame.draw.line(surface, (26, 54, 72), rect.topleft, rect.bottomright, 1)


def astar(terrain, start, goal):
    """Find a four-direction walkable path with the A* algorithm."""
    if start == goal:
        return [start]
    if terrain.is_blocked(goal):
        candidates = [(abs(x-goal[0]) + abs(y-goal[1]), (x, y))
                      for y in range(terrain.rows) for x in range(terrain.cols)
                      if not terrain.is_blocked((x, y))]
        if candidates:
            goal = min(candidates)[1]
    frontier = [(0, start)]
    came_from, cost = {start: None}, {start: 0}
    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = current[0] + dx, current[1] + dy
            if not (0 <= nxt[0] < terrain.cols and 0 <= nxt[1] < terrain.rows):
                continue
            if terrain.is_blocked(nxt):
                continue
            new_cost = cost[current] + 1
            if nxt not in cost or new_cost < cost[nxt]:
                cost[nxt] = new_cost
                heuristic = abs(nxt[0]-goal[0]) + abs(nxt[1]-goal[1])
                heapq.heappush(frontier, (new_cost + heuristic, nxt))
                came_from[nxt] = current
    if goal not in came_from:
        return [start]
    path, current = [], goal
    while current is not None:
        path.append(current)
        current = came_from[current]
    return list(reversed(path))
