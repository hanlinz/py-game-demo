import pyautogui
import find_img
from util import delay
import random
from ocr import screenshot_and_ocr_tesseract
import diy_win32

def open_npc_list(window):
    diy_win32.press_special(window._hWnd, 'tab')
    delay(0.8)
    diy_win32.press_special(window._hWnd, 'tab')
    delay(0.8)
    diy_win32.press_special(window._hWnd, 'tab')
    delay(0.8)
    # 打开自动寻路小窗
    is_open = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                            image_path=f'./images/router/auto-title.png',
                                            region=(window.left, window.top, window.width, window.height),
                                            max_attempts=3)
    print('是否打开了自动寻路小窗:', is_open["result"])
    if not is_open["result"]:
        diy_win32.press_special(window._hWnd, 'tab')
        delay(0.8)


def is_dali(window):
    city = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                         image_path=f'./images/router/dali.png',
                                         region=(window.left, window.top, window.width, window.height),
                                         max_attempts=3)
    print('是否在大理:', city["result"])
    return city["result"]


def is_suzhou(window):
    city = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                         image_path=f'./images/router/suzhou.png',
                                         region=(window.left, window.top, window.width, window.height),
                                         max_attempts=3)
    print('是否在苏州:', city["result"])
    return city["result"]


def is_luoyang(window):
    city = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                         image_path=f'./images/router/luoyang.png',
                                         region=(window.left, window.top, window.width, window.height),
                                         max_attempts=3)
    print('是否在洛阳:', city["result"])
    return city["result"]


def is_shuhe(window):
    city = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                         image_path=f'./images/router/shuhe.png',
                                         region=(window.left, window.top, window.width, window.height),
                                         max_attempts=3)
    print('是否在束河:', city["result"])
    return city["result"]


def is_loulan(window):
    city = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                         image_path=f'./images/router/loulan.png',
                                         region=(window.left, window.top, window.width, window.height),
                                         max_attempts=3)
    print('是否在楼兰:', city["result"])
    return city["result"]

def test_ocr(window):
    window.activate()
    delay(1)
    # city = screenshot_and_ocr_tesseract(region=(window.left + 650, window.top + 38, 114, 14))
    # city = screenshot_and_ocr_tesseract(region=(window.left + 1110, window.top + 43, 120, 17))
    # city = screenshot_and_ocr_tesseract(region=(window.left + 226, window.top + 138, 98, 22))
    city = screenshot_and_ocr_tesseract(region=(window.left + 430, window.top + 162, 109, 27))
    print(city)
    # 1313  330  1721  413   408  83

# 去大理
def go_dali(window):
    try:
        print('是否最小化：', window.isMinimized)
        if window.isMinimized:
            window.restore()
            delay(0.8)
        window.activate()
    except Exception as e:
        if e:
            print('窗口激活成功')
        else:
            print('窗口激活失败')
    delay(0.8)  # 等待窗口激活
    # 判断当前城市

    open_npc_list(window)
    # is_suzhou(window)
    # is_luoyang(window)
    # is_shuhe(window)
    # is_loulan(window)
    flag_dali = is_dali(window)
    if not flag_dali:
        pyautogui.moveTo(window.left + 700, window.top + 235)
        delay(0.8)
        pyautogui.doubleClick()
        delay(2)
        position = find_img.wait_for_image(confidence=0.9, grayscale=True,
                                           image_path=f'./images/router/trans-dali.png',
                                           region=(window.left, window.top, window.width, window.height), timeout=30,
                                           check_interval=2)
        if position is not None:
            pyautogui.moveTo(position["x"], position["y"])
            delay(2)
            pyautogui.click()
            find_img.wait_for_image(confidence=0.9, grayscale=True,
                                    image_path=f'./images/desktop/fulidating.png',
                                    region=(window.left, window.top, window.width, window.height), timeout=30,
                                    check_interval=2)
            delay(1)
            open_npc_list(window)
            delay(1)
            flag_dali = is_dali(window)
            print("再次确认是否到了大理", flag_dali)

# 找黄裳 冻结 or 解冻
def find_huangshang(window):
    # 点击自动寻路的 【功】字
    pyautogui.moveTo(window.left + 661, window.top + 193)
    delay(1)
    pyautogui.click()
    delay(1)
    x = window.left + 778 + random.randrange(0, 3)
    y = window.top + 248 + random.randrange(0, 30)
    pyautogui.moveTo(x, y)
    delay(0.5)
    pyautogui.dragTo(x=x, y=y + 105, duration=random.random() + 1)
    # 去找黄裳 685 （348  361）
    pyautogui.moveTo(window.left + random.randrange(630, 750), window.top + random.randrange(348, 361))
    delay(0.8)
    pyautogui.doubleClick()
    delay(5)

def use_huangshang(window, image_path1, image_path2):
    go_dali(window)
    find_huangshang(window)
    position = find_img.wait_for_image(confidence=0.9, grayscale=True,
                                       image_path=image_path1,
                                       region=(window.left, window.top, window.width, window.height), timeout=30,
                                       check_interval=2)
    delay(1)
    pyautogui.moveTo(position["x"], position["y"])
    delay(0.5)
    pyautogui.click()
    delay(1)
    find_img.find_and_click(confidence=0.9, region=(window.left, window.top, window.width, window.height),
                            grayscale=True, image_path=image_path2)
    delay(1)
    diy_win32.press_special(window._hWnd, 'esc')

def close_hu(window):
    use_huangshang(window, f'./images/auto-pick/freez.png', f'./images/auto-pick/confirm-f.png')

def open_hu(window):
    use_huangshang(window, f'./images/auto-pick/open.png',f'./images/auto-pick/confirm-o.png')


