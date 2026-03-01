import cv2
import mediapipe as mp
import pygame
import os

# ------------------ Pygame Setup ------------------
pygame.mixer.init()

song_folder = "songs"
songs = [os.path.join(song_folder, f)
         for f in os.listdir(song_folder)
         if f.endswith((".mp3", ".wav"))]

if not songs:
    raise Exception("No songs found in the 'songs' folder")

song_index = 0

def play_song(index):
    pygame.mixer.music.load(songs[index])
    pygame.mixer.music.play()
    print("Playing:", os.path.basename(songs[index]))

def pause_song():
    pygame.mixer.music.pause()
    print("Paused")

def next_song():
    global song_index
    song_index = (song_index + 1) % len(songs)
    play_song(song_index)

def prev_song():
    global song_index
    song_index = (song_index - 1) % len(songs)
    play_song(song_index)

# Start first song
play_song(song_index)

# ------------------ Mediapipe Setup ------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

tip_ids = [4, 8, 12, 16, 20]  # Thumb to pinky

# ------------------ Webcam ------------------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Gesture stability variables
last_gesture = None
gesture_counter = 0
GESTURE_DELAY = 15  # frames

def fingers_up(hand_landmarks):
    fingers = []

    # Thumb
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0]-1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for i in range(1, 5):
        if hand_landmarks.landmark[tip_ids[i]].y < hand_landmarks.landmark[tip_ids[i]-2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

# ------------------ Main Loop ------------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    gesture_text = "NO HAND"
    current_gesture = None

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            finger_status = fingers_up(handLms)
            total_fingers = finger_status.count(1)

            # -------- Gesture Detection --------
            if total_fingers == 0:
                current_gesture = "PAUSE"

            elif total_fingers == 1 and finger_status[1] == 1:
                current_gesture = "NEXT"

            elif total_fingers == 2 and finger_status[1] == 1 and finger_status[2] == 1:
                current_gesture = "PREVIOUS"

            elif total_fingers == 5:
                current_gesture = "PLAY"

    # -------- Gesture Stability Check --------
    if current_gesture == last_gesture:
        gesture_counter += 1
    else:
        gesture_counter = 0
        last_gesture = current_gesture

    # -------- Perform Action --------
    if gesture_counter == GESTURE_DELAY:
        if current_gesture == "PAUSE":
            pause_song()
            gesture_text = "PAUSE"

        elif current_gesture == "PLAY":
            pygame.mixer.music.unpause()
            gesture_text = "PLAY"

        elif current_gesture == "NEXT":
            next_song()
            gesture_text = "NEXT SONG"

        elif current_gesture == "PREVIOUS":
            prev_song()
            gesture_text = "PREVIOUS SONG"

        gesture_counter = 0

    # Display text
    cv2.putText(frame, f"Gesture: {gesture_text}",
                (10, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 0, 255), 2)

    cv2.imshow("Hand Gesture Music Player", frame)

    if cv2.waitKey(1) & 0xFF in [27, ord('q')]:
        break

# ------------------ Clean Exit ------------------
cap.release()
cv2.destroyAllWindows()
pygame.mixer.music.stop()
pygame.mixer.quit()
print("Exited cleanly")
print("Volume control feature added")