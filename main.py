import cv2
import mediapipe as mp
import keyboard
import json
import time

CONFIG_FILE = "bounding_boxes.json"


def load_boxes():
    with open(CONFIG_FILE, "r") as f:
        data = json.load(f)
    return data["keys"]


class EfficientHandDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6
        )
        self.tip_ids = [8, 12]

    def detect(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return self.hands.process(rgb)

    def get_fingertips(self, frame, hand_landmarks):
        h, w, _ = frame.shape
        points = []
        for tid in self.tip_ids:
            lm = hand_landmarks.landmark[tid]
            points.append((int(lm.x * w), int(lm.y * h)))
        return points


def draw_boxes(frame, boxes):
    for box in boxes:
        cv2.rectangle(frame,
                      (box["x1"], box["y1"]),
                      (box["x2"], box["y2"]),
                      (0,255,0),2)
        cv2.putText(frame, box["label"],
                    (box["x1"], box["y1"] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)


def detect_key(x, y, boxes):
    for box in boxes:
        if box["x1"] <= x <= box["x2"] and box["y1"] <= y <= box["y2"]:
            return box["label"]
    return None


def main():
    # Ganti kamera disini
    cap = cv2.VideoCapture(0)
    cap.set(3,1920)
    cap.set(4,1080)

    boxes = load_boxes()
    detector = EfficientHandDetector()

    key_state = {b["label"]: False for b in boxes}
    key_temp = key_state.copy()

    pTime = 0

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame,1)

        result = detector.detect(frame)

        draw_boxes(frame, boxes)

        touched = set()

        if result.multi_hand_landmarks:
            for hand in result.multi_hand_landmarks:
                for cx,cy in detector.get_fingertips(frame, hand):

                    cv2.circle(frame,(cx,cy),10,(0,255,0),cv2.FILLED)

                    key = detect_key(cx,cy,boxes)
                    if key:
                        touched.add(key)

        for key in key_temp:
            state = key in touched

            if state != key_temp[key]:
                if state:
                    keyboard.press(key)
                else:
                    keyboard.release(key)

                key_temp[key] = state

        cTime = time.time()
        fps = 1/(cTime - pTime + 1e-5)
        pTime = cTime

        cv2.putText(frame,f"FPS: {int(fps)}",(10,30),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),2)

        cv2.imshow("Hand Piano", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()