import pygame
import math
from constants import (
    PLAYER_BASE_W, PLAYER_BASE_H, PLAYER_ROLL_H,
    JUMP_VELOCITY, GRAVITY,
    LANE_LEFT, LANE_RIGHT,
    SCREEN_WIDTH, PLAYER_Y,
    WHITE, BLACK,
)
from renderer import lane_x_at_bottom


class Player:

    def __init__(self):
        self.lane:       int  = 0
        self.alive:      bool = True
        self.is_jumping: bool = False
        self.is_rolling: bool = False

        self._jump_vel: float = 0.0
        self._jump_y:   float = 0.0

        self._visual_x: float = float(lane_x_at_bottom(0))
        self._target_x: float = self._visual_x
        _LERP_SPEED_ATTR      = 12.0

        self._anim_t: float = 0.0

        self._LERP_SPEED = 12.0

    def move_left(self):
        if self.lane > LANE_LEFT:
            self.lane   -= 0.66
            self._target_x = float(lane_x_at_bottom(self.lane))

    def move_right(self):
        if self.lane < LANE_RIGHT:  
            self.lane   += 0.66
            self._target_x = float(lane_x_at_bottom(self.lane))

    def jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.is_rolling = False
            self._jump_vel  = JUMP_VELOCITY

    def start_roll(self):
        if not self.is_jumping:
            self.is_rolling = True

    def end_roll(self):
        self.is_rolling = False

    def update(self, dt: float):
        self._anim_t += dt

        dx             = self._target_x - self._visual_x
        self._visual_x += dx * min(1.0, self._LERP_SPEED * dt)

        if self.is_jumping:
            self._jump_vel += GRAVITY
            self._jump_y   -= self._jump_vel
            if self._jump_y <= 0.0:
                self._jump_y    = 0.0
                self._jump_vel  = 0.0
                self.is_jumping = False

    @staticmethod
    def _rotated_point(pivot, length, angle_deg):
        """Point at `length` from `pivot`, rotated `angle_deg` off straight-down."""
        rad = math.radians(angle_deg)
        return (pivot[0] + length * math.sin(rad),
                pivot[1] + length * math.cos(rad))

    def draw(self, surface: pygame.Surface, char_data: dict):
        w = PLAYER_BASE_W
        h = PLAYER_ROLL_H if self.is_rolling else PLAYER_BASE_H

        bounce = 0
        if not self.is_jumping and not self.is_rolling:
            bounce = int(abs(math.sin(self._anim_t * 8.0)) * 3)

        cx       = int(self._visual_x)
        bottom_y = int(PLAYER_Y - self._jump_y) - bounce

        body_color   = char_data["body_color"]
        accent_color = char_data["accent_color"]
        head_color   = char_data["head_color"]

        if self.is_rolling:
            # Tucked / rolling pose: a squashed capsule, no visible limbs.
            body_rect = pygame.Rect(cx - w // 2, bottom_y - h, w, h)
            pygame.draw.ellipse(surface, body_color, body_rect)
            pygame.draw.ellipse(surface, accent_color, body_rect, 2)
            return

        leg_len   = int(h * 0.40)
        torso_h   = int(h * 0.62)
        limb_w    = max(5, int(w * 0.20))
        hip       = (cx, bottom_y - leg_len)
        shoulder  = (cx, hip[1] - torso_h + int(torso_h * 0.12))
        head_r    = int(w * 0.30)
        head_cy   = shoulder[1] - int(torso_h * 0.12) - head_r

        if self.is_jumping:
            # Legs tucked up, arms thrown back, mid-air pose.
            left_leg_end  = self._rotated_point(hip, leg_len, -35)
            right_leg_end = self._rotated_point(hip, leg_len, 15)
            left_arm_end  = self._rotated_point(shoulder, torso_h * 0.55, 150)
            right_arm_end = self._rotated_point(shoulder, torso_h * 0.55, -100)
        else:
            swing = math.sin(self._anim_t * 10.0) * 38.0
            left_leg_end  = self._rotated_point(hip, leg_len, swing)
            right_leg_end = self._rotated_point(hip, leg_len, -swing)
            left_arm_end  = self._rotated_point(shoulder, torso_h * 0.55, -swing * 0.8)
            right_arm_end = self._rotated_point(shoulder, torso_h * 0.55, swing * 0.8)

        # Back limbs first (drawn behind the torso).
        pygame.draw.line(surface, accent_color, shoulder, right_arm_end, limb_w - 1)
        pygame.draw.line(surface, body_color, hip, right_leg_end, limb_w)

        # Torso.
        torso_rect = pygame.Rect(cx - w // 2, shoulder[1], w, torso_h)
        pygame.draw.rect(surface, body_color, torso_rect, border_radius=10)
        chest_stripe = pygame.Rect(cx - limb_w // 2, shoulder[1] + 6, limb_w, torso_h - 12)
        pygame.draw.rect(surface, accent_color, chest_stripe, border_radius=4)
        pygame.draw.rect(surface, accent_color, torso_rect, 2, border_radius=10)

        # Front limbs.
        pygame.draw.line(surface, accent_color, shoulder, left_arm_end, limb_w - 1)
        pygame.draw.line(surface, body_color, hip, left_leg_end, limb_w)

        # Head.
        pygame.draw.circle(surface, head_color, (cx, head_cy), head_r)
        pygame.draw.circle(surface, accent_color, (cx, head_cy), head_r, 2)

        # Visor / eye, tilted slightly forward to sell the running motion.
        visor_rect = pygame.Rect(cx - head_r + 3, head_cy - 3, head_r * 2 - 6, 7)
        pygame.draw.rect(surface, accent_color, visor_rect, border_radius=3)

    @property
    def hitbox(self) -> pygame.Rect:
        w  = PLAYER_BASE_W - 12
        h  = PLAYER_ROLL_H - 4 if self.is_rolling else PLAYER_BASE_H - 12
        cx = int(self._visual_x)
        cy = int(PLAYER_Y - self._jump_y)
        return pygame.Rect(cx - w // 2, cy - h, w, h)

    @property
    def jump_height(self) -> float:
        return self._jump_y