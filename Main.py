import cv2
import numpy as np
import mss
import pyautogui
import time

mostrar_debug = True
detectar_aves = False

saltos = 0
agachadas = 0
ultimo_salto = 0
ultimo_agachar = 0

cooldown_salto = 0.20
cooldown_agachar = 0.45

inicio = time.time()
t_anterior = time.time()

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True

sct = mss.MSS()

print("Selecciona el area grande del juego")
print("Debe incluir dinosaurio, suelo y espacio hacia adelante")

monitor_full = sct.monitors[1]
img = np.array(sct.grab(monitor_full))
img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

r = cv2.selectROI("Seleccion", img, False)

if r[2] == 0 or r[3] == 0:
    print("ROI invalida")
    cv2.destroyAllWindows()
    exit()

cv2.destroyAllWindows()

monitor = {
    "top": int(r[1]),
    "left": int(r[0]),
    "width": int(r[2]),
    "height": int(r[3])
}

click_x = monitor["left"] + 80
click_y = monitor["top"] + int(monitor["height"] * 0.55)

time.sleep(1)
pyautogui.click(click_x, click_y)
time.sleep(0.5)
pyautogui.press("space")


if mostrar_debug:
    cv2.namedWindow("Original", cv2.WINDOW_NORMAL)
    cv2.namedWindow("ROI", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Binaria", cv2.WINDOW_NORMAL)

    cv2.resizeWindow("Original", 420, 250)
    cv2.resizeWindow("ROI", 420, 250)
    cv2.resizeWindow("Binaria", 420, 250)

    cv2.moveWindow("Original", 20, 20)
    cv2.moveWindow("ROI", 460, 20)
    cv2.moveWindow("Binaria", 900, 20)


while True:

    screen = np.array(sct.grab(monitor))
    frame = cv2.cvtColor(screen, cv2.COLOR_BGRA2BGR)

    alto, ancho, _ = frame.shape

    x1 = int(ancho * 0.30)
    x2 = int(ancho * 0.92)

    y1 = int(alto * 0.40)
    y2 = int(alto * 0.78)

    roi = frame[y1:y2, x1:x2].copy()

    alto_roi, ancho_roi, _ = roi.shape

    gris = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gris, (5, 5), 0)

    _, binaria = cv2.threshold(blur,150,255,cv2.THRESH_BINARY_INV)

    kernel = np.ones((3, 3), np.uint8)
    binaria = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, kernel)

    binaria[0:int(alto_roi * 0.12), :] = 0
    binaria[int(alto_roi * 0.90):, :] = 0

    limite_hacer = int(ancho_roi * 0.42)

    contornos, _ = cv2.findContours(binaria,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)

    tipo = "NINGUNO"
    accion = "NINGUNA"
    cx_final = 9999
    cy_final = 0
    detectado = False

    for c in contornos:

        area = cv2.contourArea(c)

        if area < 45:
            continue

        x, y, w, h = cv2.boundingRect(c)

        if w < 4 or h < 10:
            continue

        if w > h * 6:
            continue

        if y > alto_roi * 0.78 and h < 22:
            continue

        M = cv2.moments(c)

        if M["m00"] == 0:
            continue

        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])

        base = y + h

        if base > alto_roi * 0.48 or h > alto_roi * 0.28:
            tipo_actual = "CACTUS"

        elif detectar_aves and cy < alto_roi * 0.45 and area > 60:
            tipo_actual = "AVE"

        else:
            continue

        if cx < cx_final:
            cx_final = cx
            cy_final = cy
            tipo = tipo_actual
            detectado = True

        cv2.rectangle(roi, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.circle(roi, (cx, cy), 4, (0, 0, 255), -1)

        cv2.putText(
            roi,
            f"{tipo_actual} C({cx},{cy})",
            (x, max(y - 5, 12)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 0),
            1
        )

    if detectado and cx_final < limite_hacer:

        if tipo == "CACTUS":

            if time.time() - ultimo_salto > cooldown_salto:
                pyautogui.press("space")
                ultimo_salto = time.time()
                saltos += 1
                accion = "SALTAR"

        elif tipo == "AVE":

            if time.time() - ultimo_agachar > cooldown_agachar:
                pyautogui.keyDown("down")
                time.sleep(0.14)
                pyautogui.keyUp("down")
                ultimo_agachar = time.time()
                agachadas += 1
                accion = "AGACHAR"

    t_actual = time.time()
    fps = 1 / (t_actual - t_anterior)
    t_anterior = t_actual

    tiempo = int(time.time() - inicio)

    if mostrar_debug:

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        cv2.line(
            roi,
            (limite_hacer, 0),
            (limite_hacer, alto_roi),
            (0, 255, 255),
            2
        )

        cv2.putText(
            roi,
            "QUE HACER",
            (10, 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 255),
            2
        )

        cv2.putText(
            roi,
            "QUE VIENE",
            (limite_hacer + 10, 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 0, 0),
            2
        )

        cv2.putText(frame, f"FPS: {int(fps)}", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.putText(frame, f"Tiempo: {tiempo}", (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.putText(frame, f"Tipo: {tipo}", (20, 105),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.putText(frame, f"Accion: {accion}", (20, 140),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.putText(frame, f"Centroide X: {cx_final}", (20, 175),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.putText(frame, f"Saltos: {saltos}", (20, 210),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.imshow("Original", frame)
        cv2.imshow("ROI", roi)
        cv2.imshow("Binaria", binaria)

    key = cv2.waitKey(1) & 0xFF

    if key == 27 or key == ord("c"):
        break

cv2.destroyAllWindows()
print("Tiempo:", round(time.time() - inicio, 2))
print("Saltos:", saltos)
print("Agachadas:", agachadas)