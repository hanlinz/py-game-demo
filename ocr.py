import pyautogui
import pytesseract
import cv2
import numpy as np


def screenshot_and_ocr_tesseract(region=None, language='chi_sim', gray=True):
    """
    使用 Tesseract 进行 OCR 识别

    Args:
        region: 截图区域 (left, top, width, height)
        language: 识别语言
        gray: 是否进行灰度处理
    """
    try:
        # 截图
        screenshot = pyautogui.screenshot(region=region)

        # 将 PIL Image 转换为 OpenCV 格式
        img = np.array(screenshot)

        # 根据 gray 参数决定是否进行灰度处理
        if gray:
            # 转换为灰度图
            processed_img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

            # 可选：二值化处理
            _, processed_img = cv2.threshold(processed_img, 150, 255, cv2.THRESH_BINARY)
        else:
            # 保持彩色，但转换为BGR格式（OpenCV默认格式）
            processed_img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        # 文字识别
        text = pytesseract.image_to_string(processed_img, lang=language)

        return text.strip()

    except Exception as e:
        print(f"识别失败: {e}")
        return ""

