import sys
import pygame
from constants    import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from game_manager import GameManager


def main() -> None:

    pygame.init()
    pygame.mixer.init()
    pygame.display.set_caption(TITLE)
    import sys
import pygame
import os  # <-- 1. Rajja3na os l-foq ga3 hda sys w pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, TITLE  # tأkked mn had sttr
from game_manager import GameManager

def main() -> None:
    pygame.init()
    pygame.mixer.init()
    pygame.display.set_caption(TITLE)

    # 2. Had l-stora dakhil l-main hit hna fin khasshom ykounou
    # Hada l-khat automatic kay3raf fin kyn main.py exact
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    # Hada l-masar dyal l-folder assets li fih kolchi
    ASSETS_DIR = os.path.join(BASE_DIR, "assets")

    # Chargé l-music dynamic b l-beat l-wa3er!
    music_path = os.path.join(ASSETS_DIR, "main_menu_music.mp3")
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play(-1)  # looping la-tntahi
    pygame.mixer.music.set_volume(0.5)

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT),
        pygame.DOUBLEBUF,
    )

    

    icon = pygame.image.load("pseudo3d_runner/assets/icon.jpeg").convert_alpha()
    pygame.display.set_icon(icon)

    
    manager = GameManager(screen)
    manager.run()


    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()