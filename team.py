import diy_win32
from util import delay
import find_img_by_win32


# 判断当前是否已经有了队伍
def has_team(window):
    # 判断当前是否已经打开了队伍信息
    is_open = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                     image_path=f'./images/team/break.png',
                                                     region=(0, 0, window.width, window.height),
                                                     max_attempts=3)
    print('是否打开了队伍信息:', is_open["result"])
    if is_open["result"]:
        return True
    else:
        diy_win32.press(window._hWnd, 't')
        delay(0.8)
        is_open = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                         image_path=f'./images/team/break.png',
                                                         region=(0, 0, window.width, window.height),
                                                         max_attempts=3)
        print('是否打开了队伍信息:', is_open["result"])
        if is_open["result"]:
            diy_win32.press_special(window._hWnd, 'esc')
            delay(0.8)
            return True
        else:
            return False


# 创建队伍
def create_team(window):
    window.activate()
    delay(2)
    # 判断当前是否已经有了队伍
    if has_team(window):
        # 有队伍直接返回 不需要走后面的代码
        return True
    # 没有队伍
    # 判断当前是否已经打开了自建队伍
    is_open = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                            image_path=f'./images/team/step2.png',
                                            region=(0, 0, window.width, window.height),
                                            max_attempts=3)
    print('是否打开了自建队伍:', is_open["result"])
    if not is_open["result"]:
        diy_win32.press(window._hWnd, 't')
        delay(0.8)
    diy_win32.click(window._hWnd, 720, 418)
    delay(1)
    return True


# 解散队伍
def break_team(window):
    if has_team(window):
        diy_win32.press(window._hWnd, 't')
        delay(0.8)
        diy_win32.click(window._hWnd, 450, 420)
        delay(0.8)


# 打开好友列表
def open_friend_list(window):
    # 判断当前是否已经打开了好友列表
    is_open = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                            image_path=f'./images/team/friend.png',
                                            region=(0, 0, window.width, window.height),
                                            max_attempts=3)
    print('是否打开了好友列表:', is_open["result"])
    if is_open["result"]:
        return True
    else:
        diy_win32.press(window._hWnd, 'f')
        delay(0.8)
        return open_friend_list(window)


# 邀请队友
def invite_member(window, length):
    if length < 1:
        return
    # 打开好友列表
    open_friend_list(window)
    delay(1)
    # 点击好友栏
    diy_win32.click(window._hWnd, 580, 180)
    delay(0.8)
    # 判断固定位置的好友分组是否展开
    is_expand = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                              image_path='./images/team/expand.png',
                                              region=(617, 237, 14, 12),
                                              max_attempts=3)
    print('是否需要展开好友列表:', is_expand["result"])
    if is_expand["result"]:
        # 如果没展开，点击展开
        diy_win32.click(window._hWnd, 640, 212)
        delay(0.8)
    # # 邀请好友
    for i in range(length):
        diy_win32.click(window._hWnd, 681, 235 + i * 39, 'right')
        delay(0.8)
        find_img_by_win32.find_and_click(hwnd=window._hWnd, confidence=0.9, region=(0, 0, window.width, window.height),
                                grayscale=True, image_path='./images/team/invite.png')
        delay(0.8)
    delay(1)


def accept_invite(window):
    delay(0.8)  # 等待窗口激活
    # 判断当前是否已经打开了队伍信息
    is_open = find_img_by_win32.verify_image_present(hwnd=window._hWnd,confidence=0.9, grayscale=True,
                                            image_path=f'./images/team/accept.png',
                                            region=(0, 0, window.width, window.height),
                                            max_attempts=3)
    print('是否打开了队伍信息:', is_open["result"])
    if is_open["result"]:
        # 如果打开了 点击同意
        diy_win32.click(window._hWnd, is_open["x"], is_open["y"] - 30)
    else:
        diy_win32.press(window._hWnd, 't')
        delay(0.8)
        is_open = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                image_path=f'./images/team/accept.png',
                                                region=(0, 0, window.width, window.height),
                                                max_attempts=3)
        print('是否打开了队伍信息:', is_open["result"])
        if is_open["result"]:
            # 如果打开了 点击同意
            diy_win32.click(window._hWnd, is_open["x"], is_open["y"] - 30)
