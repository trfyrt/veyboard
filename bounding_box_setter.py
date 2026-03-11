import cv2
import json

OUTPUT_FILE = "bounding_boxes.json"

boxes = []
undo_stack = []

selected_index = None
drawing = False
moving = False
resizing = False

start_x, start_y = 0, 0
offset_x, offset_y = 0, 0

current_label = "?"
mode_create = False


def save_boxes():
    with open(OUTPUT_FILE, "w") as f:
        json.dump({"keys": boxes}, f, indent=4)
    print("Saved to", OUTPUT_FILE)


def push_undo():
    undo_stack.append([b.copy() for b in boxes])


def undo():
    global boxes
    if undo_stack:
        boxes = undo_stack.pop()


def point_in_box(x, y, box):
    return box["x1"] <= x <= box["x2"] and box["y1"] <= y <= box["y2"]


def mouse_callback(event, x, y, flags, param):
    global drawing, moving, resizing, start_x, start_y
    global selected_index, offset_x, offset_y

    if event == cv2.EVENT_LBUTTONDOWN:

        for i, box in enumerate(boxes):
            if point_in_box(x, y, box):
                selected_index = i
                moving = True
                offset_x = x - box["x1"]
                offset_y = y - box["y1"]
                return

        if mode_create:
            push_undo()
            drawing = True
            start_x, start_y = x, y

    elif event == cv2.EVENT_MOUSEMOVE:

        if drawing:
            if selected_index is None:
                return

        if moving and selected_index is not None:
            box = boxes[selected_index]
            w = box["x2"] - box["x1"]
            h = box["y2"] - box["y1"]

            box["x1"] = x - offset_x
            box["y1"] = y - offset_y
            box["x2"] = box["x1"] + w
            box["y2"] = box["y1"] + h

    elif event == cv2.EVENT_LBUTTONUP:

        if drawing:
            x1, y1 = start_x, start_y
            x2, y2 = x, y

            boxes.append({
                "label": current_label,
                "x1": min(x1, x2),
                "y1": min(y1, y2),
                "x2": max(x1, x2),
                "y2": max(y1, y2)
            })

        drawing = False
        moving = False

def draw_controls(frame):

    controls = [
        "CONTROLS:",
        "CTRL + N  : Toggle Create Mode",
        "CTRL + S  : Save Bounding Boxes",
        "CTRL + Z  : Undo",
        "DELETE    : Delete Selected Box",
        "Drag Mouse: Draw Box / Move Box",
        "Press Key : Change Label",
        "ESC       : Exit"
    ]

    y = 120
    for line in controls:
        draw_text_shadow(frame, line, (20, y))
        y += 30

def draw_text_shadow(frame, text, pos, scale=0.7, color=(255,255,255)):
    x, y = pos

    # bayangan
    cv2.putText(
        frame,
        text,
        (x+2, y+2),
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        (0,0,0),
        3,
        cv2.LINE_AA
    )

    # teks utama
    cv2.putText(
        frame,
        text,
        (x, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        1,
        cv2.LINE_AA
    )

def draw_boxes(frame):

    for i, box in enumerate(boxes):

        color = (0,255,0)

        if i == selected_index:
            color = (0,0,255)

        cv2.rectangle(
            frame,
            (box["x1"], box["y1"]),
            (box["x2"], box["y2"]),
            color,
            2
        )

        cv2.putText(
            frame,
            box["label"],
            (box["x1"], box["y1"] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            color,
            2
        )


def main():
    global current_label, selected_index, mode_create
    
    # Ganti kamera disini
    cap = cv2.VideoCapture(0)
    cap.set(3,1920)
    cap.set(4,1080)

    cv2.namedWindow("Bounding Box Setter")
    cv2.setMouseCallback("Bounding Box Setter", mouse_callback)

    while True:

        ret, frame = cap.read()
        frame = cv2.flip(frame,1)

        draw_boxes(frame)
        draw_controls(frame)

        status = "CREATE MODE" if mode_create else "SELECT MODE"

        draw_text_shadow(frame, f"Mode : {status}", (20,40), 0.9, (0,255,255))
        draw_text_shadow(frame, f"Label: {current_label}", (20,80), 0.9, (0,255,255))

        cv2.imshow("Bounding Box Setter", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

        elif key == 19:  # CTRL+S
            save_boxes()

        elif key == 26:  # CTRL+Z
            undo()

        elif key == 14:  # CTRL+N
            mode_create = not mode_create
            print("Create mode:", mode_create)

        elif key == 127 or key == 8:  # DELETE
            if selected_index is not None:
                push_undo()
                boxes.pop(selected_index)
                selected_index = None

        elif key != 255:
            current_label = chr(key)
            print("Label:", current_label)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()