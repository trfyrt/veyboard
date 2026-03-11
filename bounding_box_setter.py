import cv2
import json

OUTPUT_FILE = "bounding_boxes.json"

boxes = []
drawing = False
start_point = None
current_box = None
current_label = None


def mouse_callback(event, x, y, flags, param):
    global drawing, start_point, current_box

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_point = (x, y)

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        current_box = (start_point[0], start_point[1], x, y)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        x1, y1 = start_point
        x2, y2 = x, y
        boxes.append({
            "label": current_label,
            "x1": min(x1, x2),
            "y1": min(y1, y2),
            "x2": max(x1, x2),
            "y2": max(y1, y2)
        })
        current_box = None


def save_boxes():
    data = {"keys": boxes}
    with open(OUTPUT_FILE, "w") as f:
        json.dump(data, f, indent=4)
    print("Saved to", OUTPUT_FILE)


def main():
    global current_label
    # Ganti kamera disini
    cap = cv2.VideoCapture(0)
    cap.set(3, 1920)
    cap.set(4, 1080)

    cv2.namedWindow("Setter")
    cv2.setMouseCallback("Setter", mouse_callback)

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)

        for box in boxes:
            cv2.rectangle(frame,
                          (box["x1"], box["y1"]),
                          (box["x2"], box["y2"]),
                          (0, 255, 0), 2)
            cv2.putText(frame, box["label"],
                        (box["x1"], box["y1"] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        if current_box:
            x1, y1, x2, y2 = current_box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255,0,0), 2)

        cv2.putText(frame,
                    f"Current label: {current_label}",
                    (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,0),2)

        cv2.imshow("Setter", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

        elif key == ord('s'):
            save_boxes()

        elif key == ord('r'):
            if boxes:
                boxes.pop()

        elif key != 255:
            current_label = chr(key)
            print("Label set:", current_label)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()