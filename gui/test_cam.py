import cv2

for index in [0, 1]:
    for backend, name in [(cv2.CAP_DSHOW, "DSHOW"), (cv2.CAP_FFMPEG, "FFMPEG"), (0, "默认")]:
        cap = cv2.VideoCapture(index, backend) if backend != 0 else cv2.VideoCapture(index)
        if cap.isOpened():
            ret, frame = cap.read()
            print(f"编号{index} {name}: opened=True, read={ret}")
            if ret:
                cv2.imwrite(f"test_{index}_{name}.jpg", frame)
                print(f"  ★ 成功！保存为 test_{index}_{name}.jpg")
        else:
            print(f"编号{index} {name}: opened=False")
        cap.release()