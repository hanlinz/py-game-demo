import cv2
import numpy as np
from PIL import Image
import win32gui
import win32ui
import win32con
import time
import os
import diy_win32


def capture_window(hwnd, region=None):
    """截图指定窗口"""
    try:
        window_dc = win32gui.GetWindowDC(hwnd)
        img_dc = win32ui.CreateDCFromHandle(window_dc)
        mem_dc = img_dc.CreateCompatibleDC()

        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        window_width = right - left
        window_height = bottom - top

        if region is None:
            capture_left, capture_top = 0, 0
            capture_width, capture_height = window_width, window_height
        else:
            capture_left, capture_top, capture_width, capture_height = region

        screenshot = win32ui.CreateBitmap()
        screenshot.CreateCompatibleBitmap(img_dc, capture_width, capture_height)
        mem_dc.SelectObject(screenshot)
        mem_dc.BitBlt((0, 0), (capture_width, capture_height), img_dc, (capture_left, capture_top), win32con.SRCCOPY)

        bmpinfo = screenshot.GetInfo()
        bmpstr = screenshot.GetBitmapBits(True)
        im = Image.frombuffer('RGB', (bmpinfo['bmWidth'], bmpinfo['bmHeight']), bmpstr, 'raw', 'BGRX', 0, 1)

        mem_dc.DeleteDC()
        win32gui.DeleteObject(screenshot.GetHandle())
        img_dc.DeleteDC()
        win32gui.ReleaseDC(hwnd, window_dc)

        return im
    except Exception as e:
        print(f"截图失败: {e}")
        return None


def find_and_click(hwnd, confidence, grayscale, image_path, region=None, clicks=1, interval=0.1, timeout=10):
    """查找图片并点击"""
    start_time = time.time()

    while time.time() - start_time < timeout:
        location = _locate_on_window(hwnd, image_path, region, confidence, grayscale)

        if location:
            window_x = location['x'] - location['region_left']
            window_y = location['y'] - location['region_top']

            for i in range(clicks):
                # 窗口titlebar 高度是30 点击的时候不是从窗口左上角计算坐标，而是内容区左上角计算坐标，所以x不变，y要-30
                diy_win32.click(hwnd, window_x, window_y - 30)
                if i < clicks - 1 and interval > 0:
                    time.sleep(interval)

            print(f"已点击图片 '{os.path.basename(image_path)}'")
            return True

        time.sleep(0.5)

    print(f"超时: 在 {timeout} 秒内未找到图片 '{image_path}'")
    return False


def find_all_occurrences(hwnd, confidence, grayscale, image_path, region=None):
    """查找图片的所有出现位置"""
    try:
        screenshot = capture_window(hwnd, region)
        if screenshot is None:
            return []

        template = cv2.imread(image_path)
        if template is None:
            return []

        if grayscale:
            template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
        else:
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

        result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= confidence)

        positions = []
        for x, y in zip(locations[1], locations[0]):
            abs_x = x + template.shape[1] // 2 + (region[0] if region else 0)
            abs_y = y + template.shape[0] // 2 + (region[1] if region else 0)
            positions.append((abs_x, abs_y))

        print(f"找到 {len(positions)} 个匹配项")
        return positions

    except Exception as e:
        print(f"查找所有出现位置时出错: {e}")
        return []


def wait_for_image(hwnd, confidence, grayscale, image_path, region=None, timeout=30, check_interval=0.5):
    """等待图片出现"""
    if not os.path.exists(image_path):
        print(f"❌ 错误：图片文件不存在 - {image_path}")
        return None

    start_time = time.time()

    while time.time() - start_time < timeout:
        location = _locate_on_window(hwnd, image_path, region, confidence, grayscale)

        if location:
            print(f"✅ 图片出现，位置: ({location['x']}, {location['y']})")
            return {"x": location['x'], "y": location['y']}

        print(f"⏳ 等待图片出现... ({int(time.time() - start_time)}/{timeout}秒)")
        time.sleep(check_interval)

    print(f"⏰ 等待超时: {timeout} 秒内图片未出现")
    return None


def verify_image_present(hwnd, confidence, grayscale, image_path, region=None, max_attempts=3):
    """验证图片是否存在"""
    for attempt in range(max_attempts):
        location = _locate_on_window(hwnd, image_path, region, confidence, grayscale)

        if location:
            return {
                "result": True,
                "x": location['x'],
                "y": location['y'],
                "confidence": location['confidence']
            }

        time.sleep(0.5)

    return {"result": False}


def _locate_on_window(hwnd, image_path, region=None, confidence=0.8, grayscale=False):
    """在窗口图像中查找模板"""
    try:
        if not os.path.exists(image_path):
            return None

        template = cv2.imread(image_path)
        if template is None:
            return None

        screenshot = capture_window(hwnd, region)
        if screenshot is None:
            return None

        if grayscale:
            template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
        else:
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

        result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val >= confidence:
            best_x, best_y = max_loc
            center_x = best_x + template.shape[1] // 2
            center_y = best_y + template.shape[0] // 2

            if region:
                abs_x = region[0] + center_x
                abs_y = region[1] + center_y
                region_left, region_top = region[0], region[1]
            else:
                abs_x, abs_y = center_x, center_y
                region_left, region_top = 0, 0

            return {
                'x': abs_x,
                'y': abs_y,
                'confidence': max_val,
                'region_left': region_left,
                'region_top': region_top
            }

        return None

    except Exception as e:
        print(f"图像识别失败: {e}")
        return None