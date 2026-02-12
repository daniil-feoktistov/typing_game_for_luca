import pygame
import random
import time
import os
import string
import argparse


# ----------------------------
# Config
# ----------------------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED_FLASH = (255, 255, 255) # (240, 180, 180)
TEAL_FLASH = (180, 220, 220)

WIDTH, HEIGHT = 800, 600
FLASH_TIME = 0.25

FLASH_FADE_TIME = 0.4  # seconds

IMAGE_FOLDER = "typing_game/images"

WORDS = [
    "dog", "cat", "sun", "moon", "door", "hat", "cup", "pen", "bed", "car",
    "bus", "tree", "ball", "fish", "bird", "frog", "duck", "milk", "apple",
    "bread", "chair", "table", "house", "book", "shoe", "sock", "shirt",
    "pants", "coat", "star", "cloud", "rain", "snow", "leaf", "flower",
    "grass", "water", "fire", "cake", "cookie", "pizza", "cheese",
    "mouse", "horse", "cow", "sheep", "pig", "boat", "ship", "train",
    "plane", "road", "bridge", "river", "hill"
]

LUCA_SENTENCES = [
    "My name is Luca!",
    "I love to play Sprunki!",
    "Sometimes Sprunki is a little scary.",
    "It's okay to make mistakes!",
    "My brain grows when I work hard.",
    "I like to learn new things.",
    "Giraffes have long necks.",
    "Lions are the kings of the jungle.",
    "Music makes me want to move.",
    "How do I get better at typing?",
    "I like watching videos.",
    "Friday Night Funkin is fun but hard.",
    "I am smart and capable!",
    "I am brave and kind!"
]

LERA_SENTENCES = [
    "My name is Lera",
    "I love my ball",
    "Karina is my mom",
    "The boat is on the water",
    "The dog runs around",
    "I like to play",
    "I love my mom",
    "I love my dad",
    "I like to write",
    "The bird flies",
    "The fish swims",
    "The ball rolls",
    "I am learning",
    "I am brave",
    "I am kind"
]

class Student:
    def __init__(self, sentences, case_sensitive):
        self.sentences = sentences
        self.case_sensitive = case_sensitive

STUDENTS = {
    "luca": Student(sentences=LUCA_SENTENCES, case_sensitive=True),
    "lera":Student(sentences=LERA_SENTENCES, case_sensitive=False)
    }

parser = argparse.ArgumentParser()

parser.add_argument("-s", "--student")
parser.add_argument("-sm", "--sentences", action="store_true")
args = parser.parse_args()
student = args.student
sentence_mode = args.sentences

if student not in STUDENTS:
    raise Exception("Student not valid.")

SENTENCES = STUDENTS[student].sentences
CASE_SENSITIVE = STUDENTS[student].case_sensitive

print(sentence_mode)

PROMPTS = SENTENCES if sentence_mode else WORDS


# ----------------------------
# Init
# ----------------------------
pygame.init()
# screen = pygame.display.set_mode((WIDTH, HEIGHT))
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Type the Word")
clock = pygame.time.Clock()

PROMPT_SIZE = 100 if SENTENCES else 150

font_word = pygame.font.SysFont(None, PROMPT_SIZE)
font_typed = pygame.font.SysFont(None, 122)

flash_start = None

ding = pygame.mixer.Sound("bell3.wav")
ding.set_volume(0.4)

ding_high = pygame.mixer.Sound("bell2hi.wav")
ding.set_volume(0.4)

wrong_letter = pygame.mixer.Sound("wrong_letter.wav")
wrong_letter.set_volume(0.4)


# ----------------------------
# Helpers
# ----------------------------
def format_as_filename(text):
    # make lowercase
    text = text.lower()
    # remove punctuation
    text = text.translate(str.maketrans("", "", string.punctuation))
    # replace spaces with underscores
    text = text.replace(" ", "_")
    return text

def get_image_folder(student, sentences):
    return "typing_game/%s" % (student if sentences else "images")

def load_round(forced_word=None):
    word = forced_word if forced_word else random.choice(PROMPTS)
    typed = ""
    image_path = os.path.join(get_image_folder(student, sentence_mode), f"{format_as_filename(word)}.png")
    # print(image_path)
    # print(image_path)
    image = None
    # print(os.path.exists("typing_game/images"))
    # print(os.listdir())
    if os.path.exists(image_path):
        # print("exists")
        image = pygame.image.load(image_path).convert_alpha()
        image = pygame.transform.smoothscale(image, (300, 300))
    # else:
    #     print("DOESNOTEXIST")

    return word, typed, image

def wrap_text(text, max_len):
    """
    Wrap text into lines of at most max_len characters, breaking on spaces.
    """
    words = text.split(" ")
    lines = []
    current_line = ""

    for w in words:
        if not current_line:
            current_line = w
        elif len(current_line) + 1 + len(w) <= max_len:
            current_line += " " + w
        else:
            lines.append(current_line + " ")
            current_line = w

    if current_line:
        lines.append(current_line)

    return lines

# ----------------------------
# Game state
# ----------------------------
used = []
current_word, typed_letters, image = load_round(forced_word=PROMPTS[0])
flash_until = 0

# ----------------------------
# Main loop
# ----------------------------
running = True
flash_done = True
correct = 0
first_time = True
while running:
    now = time.time()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                typed_letters = typed_letters[:-1]

            # elif event.unicode.isalpha():
            elif event.unicode:
                next_index = len(typed_letters)
                if next_index < len(current_word): # and event.unicode.lower() == current_word[next_index]:
                    expected = current_word[next_index]
                    typed = event.unicode

                    if not CASE_SENSITIVE:
                        typed = typed.lower()
                        expected = expected.lower()

                    if expected == typed:
                        typed_letters += typed
                        # print(typed_letters)

                        if len(typed_letters) == len(current_word):
                            # print("done")
                            ding.play()
                            correct += 1
                            correct %= 4
                            if correct == 0:
                                ding_high.play()
                            flash_start = now
                            flash_type = TEAL_FLASH
                            # pygame.time.delay(300)
                            if flash_done:
                                used.append(current_word)
                                print(used)
                                if len(used) == len(PROMPTS):
                                    used = []
                                current_word, typed_letters, image = load_round()
                                
                                while current_word in used:
                                    current_word, typed_letters, image = load_round()

                    else:
                        wrong_letter.play()
                        flash_start = now
                        flash_type = RED_FLASH

    # ----------------------------
    # Flash
    # ----------------------------
    # if now < flash_until:
    #     screen.fill(RED_FLASH)
    # else:
    #     screen.fill(WHITE)
        # ----------------------------
    # Background with fade
    # ----------------------------
    if flash_start is not None:
        flash_done = False
        elapsed = now - flash_start
        if elapsed < FLASH_FADE_TIME:
            t = 1 - (elapsed / FLASH_FADE_TIME)
            bg = (
                int(WHITE[0] * (1 - t) + flash_type[0] * t),
                int(WHITE[1] * (1 - t) + flash_type[1] * t),
                int(WHITE[2] * (1 - t) + flash_type[2] * t),
            )
            screen.fill(bg)
        else:
            flash_done = True
            flash_start = None
            screen.fill(WHITE)
    else:
        screen.fill(WHITE)

    # ----------------------------
    # Draw image
    # ----------------------------
    if image:
        img_rect = image.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
        screen.blit(image, img_rect)

    # ----------------------------
    # Draw word prompt
    # ----------------------------
    word_surface = font_word.render(current_word, True, BLACK)
    screen.blit(word_surface, (WIDTH // 2 - word_surface.get_width() // 2, 100))

    # ----------------------------
    # Draw typed letters
    # ----------------------------
    # word_filled_in_with_blanks = ""
    # for letter in typed_letters:
    #     word_filled_in_with_blanks += letter + " "
    # for letter in current_word[len(typed_letters):]:
    #     word_filled_in_with_blanks += "_ "
    # typed_surface = font_typed.render(word_filled_in_with_blanks, True, BLACK)
    # screen.blit(
    #     typed_surface,
    #     (WIDTH // 2 - typed_surface.get_width() // 2, HEIGHT - 400)
    # )
    display_text = ""
    prompt_lines = wrap_text(current_word, max_len=20)
    display_lines = []
    letter_count = len(typed_letters)
    for line in prompt_lines:
        display_line = ""
        for char in line:
            if letter_count > 0:
                display_line += char
            else:
                display_line += "_ " # "-" if char == " " else "_"
            letter_count -= 1
        display_lines.append(display_line)
    # lines = wrap_text(display_text, max_len=20)
    line_height = font_typed.get_linesize()
    start_y = HEIGHT - 400
    for line_number, line in enumerate(display_lines):
        typed_surface = font_typed.render(line, True, BLACK)
        screen.blit(
            typed_surface,
            (
                WIDTH // 2 - typed_surface.get_width() // 2,
                start_y + line_number * line_height
            )
        )


    pygame.display.flip()
    clock.tick(60)

pygame.quit()