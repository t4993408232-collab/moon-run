import json
import os
from obstacle import Obstacle


# Level definitions — each level has a list of obstacles with positions
LEVEL_DATA = {
    # CHAPTER 1 — Moon Surface (easy, 2.0s reaction)
    1: {
        "name": "First Steps",
        "chapter": "Moon Surface",
        "chapter_num": 1,
        "time_limit": 2.0,
        "scroll_speed": 4,
        "bg_color": (10, 10, 40),
        "ground_color": (90, 85, 80),
        "obstacles": [
            ("crater", 600),
            ("rock", 1100),
            ("crater", 1700),
            ("rock", 2200),
            ("crater", 2800),
        ]
    },
    2: {
        "name": "Lunar Plains",
        "chapter": "Moon Surface",
        "chapter_num": 1,
        "time_limit": 2.0,
        "scroll_speed": 4.5,
        "bg_color": (10, 10, 40),
        "ground_color": (90, 85, 80),
        "obstacles": [
            ("rock", 500),
            ("crater", 900),
            ("rock", 1300),
            ("crater", 1600),
            ("rock", 2000),
            ("crater", 2400),
            ("rock", 2900),
        ]
    },
    3: {
        "name": "Crater Field",
        "chapter": "Moon Surface",
        "chapter_num": 1,
        "time_limit": 2.0,
        "scroll_speed": 5,
        "bg_color": (10, 10, 40),
        "ground_color": (90, 85, 80),
        "obstacles": [
            ("crater", 500),
            ("rock", 800),
            ("crater", 1100),
            ("rock", 1400),
            ("crater", 1700),
            ("rock", 2000),
            ("crater", 2300),
            ("rock", 2600),
            ("crater", 3000),
        ]
    },

    # CHAPTER 2 — Moon Caves (medium, 1.5s reaction)
    4: {
        "name": "Into the Dark",
        "chapter": "Moon Caves",
        "chapter_num": 2,
        "time_limit": 1.5,
        "scroll_speed": 5,
        "bg_color": (5, 5, 20),
        "ground_color": (60, 55, 65),
        "obstacles": [
            ("rock", 500),
            ("low_ceiling", 900),
            ("crater", 1300),
            ("low_ceiling", 1700),
            ("rock", 2100),
            ("low_ceiling", 2500),
            ("crater", 2900),
        ]
    },
    5: {
        "name": "Crystal Tunnels",
        "chapter": "Moon Caves",
        "chapter_num": 2,
        "time_limit": 1.5,
        "scroll_speed": 5.5,
        "bg_color": (5, 5, 25),
        "ground_color": (55, 50, 65),
        "obstacles": [
            ("low_ceiling", 500),
            ("rock", 800),
            ("low_ceiling", 1100),
            ("crater", 1400),
            ("rock", 1700),
            ("low_ceiling", 2000),
            ("crater", 2300),
            ("low_ceiling", 2700),
            ("rock", 3100),
        ]
    },
    6: {
        "name": "Deep Below",
        "chapter": "Moon Caves",
        "chapter_num": 2,
        "time_limit": 1.5,
        "scroll_speed": 5.5,
        "bg_color": (3, 3, 15),
        "ground_color": (50, 45, 55),
        "obstacles": [
            ("rock", 450),
            ("low_ceiling", 750),
            ("crater", 1050),
            ("low_ceiling", 1350),
            ("rock", 1600),
            ("crater", 1850),
            ("low_ceiling", 2100),
            ("rock", 2400),
            ("crater", 2700),
            ("low_ceiling", 3000),
        ]
    },

    # CHAPTER 3 — Alien Base (hard, 1.0s reaction)
    7: {
        "name": "First Contact",
        "chapter": "Alien Base",
        "chapter_num": 3,
        "time_limit": 1.0,
        "scroll_speed": 6,
        "bg_color": (10, 5, 20),
        "ground_color": (70, 60, 80),
        "obstacles": [
            ("alien", 500),
            ("laser", 850),
            ("rock", 1200),
            ("alien", 1550),
            ("laser", 1900),
            ("alien", 2250),
            ("rock", 2600),
            ("laser", 3000),
        ]
    },
    8: {
        "name": "Neon Corridors",
        "chapter": "Alien Base",
        "chapter_num": 3,
        "time_limit": 1.0,
        "scroll_speed": 6.5,
        "bg_color": (15, 5, 25),
        "ground_color": (65, 55, 75),
        "obstacles": [
            ("laser", 450),
            ("alien", 750),
            ("laser", 1050),
            ("rock", 1300),
            ("alien", 1550),
            ("laser", 1800),
            ("alien", 2100),
            ("rock", 2400),
            ("laser", 2700),
            ("alien", 3000),
        ]
    },
    9: {
        "name": "The Gauntlet",
        "chapter": "Alien Base",
        "chapter_num": 3,
        "time_limit": 1.0,
        "scroll_speed": 7,
        "bg_color": (20, 5, 30),
        "ground_color": (60, 50, 70),
        "obstacles": [
            ("alien", 400),
            ("laser", 650),
            ("alien", 900),
            ("low_ceiling", 1150),
            ("laser", 1400),
            ("rock", 1650),
            ("alien", 1900),
            ("laser", 2150),
            ("low_ceiling", 2400),
            ("alien", 2650),
            ("laser", 2900),
        ]
    },

    # FINAL — Escape (challenging but fair, 1.2s reaction)
    10: {
        "name": "ESCAPE FROM THE MOON",
        "chapter": "Final Escape",
        "chapter_num": 4,
        "time_limit": 1.2,
        "scroll_speed": 5.5,
        "bg_color": (25, 5, 5),
        "ground_color": (80, 40, 40),
        "has_countdown": True,
        "obstacles": [
            ("alien", 500),
            ("laser", 900),
            ("rock", 1300),
            ("alien", 1700),
            ("low_ceiling", 2100),
            ("laser", 2500),
            ("crater", 2900),
            ("alien", 3300),
            ("laser", 3700),
            ("rock", 4100),
        ]
    }
}


class Level:
    def __init__(self, level_num, ground_y):
        self.level_num = level_num
        data = LEVEL_DATA[level_num]
        self.name = data["name"]
        self.chapter = data["chapter"]
        self.chapter_num = data["chapter_num"]
        self.time_limit = data["time_limit"]
        self.scroll_speed = data["scroll_speed"]
        self.bg_color = data["bg_color"]
        self.ground_color = data["ground_color"]
        self.has_countdown = data.get("has_countdown", False)

        # Create obstacles
        self.obstacles = []
        for obs_type, x_pos in data["obstacles"]:
            self.obstacles.append(Obstacle(obs_type, x_pos, ground_y))

        self.total_obstacles = len(self.obstacles)
        self.ground_y = ground_y

    def get_level_end_x(self):
        """X position where level ends (past last obstacle)."""
        if not self.obstacles:
            return 800
        return max(o.x for o in self.obstacles) + 400

    @staticmethod
    def get_total_levels():
        return len(LEVEL_DATA)
