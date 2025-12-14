import time
import random
import pyautogui
import find_img
import configparser
import json
import diy_win32

config = configparser.ConfigParser()
config.read('config.ini', encoding='utf-8')
accountList = json.loads(config.get('account', 'list'))

def clear_screen(window):
    has_esc = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                           image_path=f'./images/esc.png',
                                           region=(window.left, window.top, window.width, window.height),
                                           max_attempts=3)
    if has_esc:
        diy_win32.press_special(window._hWnd, 'esc')
        delay(0.8)
    else:
        diy_win32.press_special(window._hWnd, 'esc')
        delay(0.8)
        has_esc = find_img.verify_image_present(confidence=0.9, grayscale=True,
                                                image_path=f'./images/esc.png',
                                                region=(window.left, window.top, window.width, window.height),
                                                max_attempts=3)
        if has_esc:
            diy_win32.press_special(window._hWnd, 'esc')
            delay(0.8)

def delay(num):
    time.sleep(random.random() + num)
