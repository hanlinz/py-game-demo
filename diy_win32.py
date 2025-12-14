import win32gui
import win32ui
import win32con
import win32api
from PIL import Image
import time


def click(hwnd, window_x, window_y, button='left', click_count=1):
    """
    在后台点击窗口的特定坐标位置（不需要激活窗口）

    Args:
        hwnd: 窗口句柄
        window_x: 窗口内的X坐标（相对于窗口客户区）
        window_y: 窗口内的Y坐标（相对于窗口客户区）
        button: 点击按钮 'left', 'right', 'middle'（默认'left'）
        click_count: 点击次数（默认1次）

    Returns:
        bool: 是否成功
    """
    try:
        # 将坐标转换为LParam格式 (y << 16 | x)
        lparam = win32api.MAKELONG(window_x, window_y)

        if button == 'left':
            # 左键点击
            for i in range(click_count):
                print(window_x, window_y)
                # 发送鼠标按下消息
                win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lparam)
                # 发送鼠标释放消息
                win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, 0, lparam)

        elif button == 'right':
            # 右键点击
            for i in range(click_count):
                win32gui.SendMessage(hwnd, win32con.WM_RBUTTONDOWN, win32con.MK_RBUTTON, lparam)
                win32gui.SendMessage(hwnd, win32con.WM_RBUTTONUP, 0, lparam)

        elif button == 'middle':
            # 中键点击
            for i in range(click_count):
                win32gui.SendMessage(hwnd, win32con.WM_MBUTTONDOWN, win32con.MK_MBUTTON, lparam)
                win32gui.SendMessage(hwnd, win32con.WM_MBUTTONUP, 0, lparam)

        print(f"后台点击成功: 窗口{hwnd} 位置({window_x}, {window_y}) 按钮:{button} 次数:{click_count}")
        return True

    except Exception as e:
        print(f"后台点击失败: {e}")
        return False


def double_click(hwnd, window_x, window_y, button='left'):
    """
    在后台双击窗口的特定坐标位置

    Args:
        hwnd: 窗口句柄
        window_x: 窗口内的X坐标
        window_y: 窗口内的Y坐标
        button: 点击按钮 'left', 'right'（默认'left'）

    Returns:
        bool: 是否成功
    """
    try:
        lparam = win32api.MAKELONG(window_x, window_y)

        if button == 'left':
            # 左键双击
            win32gui.SendMessage(hwnd, win32con.WM_LBUTTONDBLCLK, win32con.MK_LBUTTON, lparam)
            win32gui.SendMessage(hwnd, win32con.WM_LBUTTONUP, 0, lparam)
        elif button == 'right':
            # 右键双击
            win32gui.SendMessage(hwnd, win32con.WM_RBUTTONDBLCLK, win32con.MK_RBUTTON, lparam)
            win32gui.SendMessage(hwnd, win32con.WM_RBUTTONUP, 0, lparam)

        print(f"后台双击成功: 窗口{hwnd} 位置({window_x}, {window_y}) 按钮:{button}")
        return True

    except Exception as e:
        print(f"后台双击失败: {e}")
        return False


def press(hwnd, key, key_down=True, key_up=True, delay=0.05):
    """
    向后台窗口发送单个按键

    Args:
        hwnd: 窗口句柄
        key: 按键代码（win32con.VK_* 或 字符）
        key_down: 是否发送按下事件
        key_up: 是否发送释放事件
        delay: 按键间的延迟（秒）

    Returns:
        bool: 是否成功
    """
    try:
        # 如果是字符，转换为虚拟键码
        if isinstance(key, str) and len(key) == 1:
            key_code = win32api.VkKeyScan(key)
            if key_code == -1:
                print(f"错误: 无法识别的字符 '{key}'")
                return False
        else:
            key_code = key


        # 发送按键事件
        if key_down:
            win32gui.PostMessage(hwnd, win32con.WM_KEYDOWN, key_code, 0)
            if delay > 0:
                time.sleep(delay)

        if key_up:
            win32gui.PostMessage(hwnd, win32con.WM_KEYUP, key_code, 0)
            if delay > 0:
                time.sleep(delay)

        print(f"按键发送成功: {key_code} (0x{key_code:02X})")
        return True

    except Exception as e:
        print(f"按键发送失败: {e}, key: {key}")
        return False


def input_text(hwnd, text, delay=0.05):
    """
    通过模拟按键发送文本
    """
    try:
        print(f"通过按键发送文本: '{text}'")

        for char in text:
            # 直接发送WM_CHAR消息
            win32gui.PostMessage(hwnd, win32con.WM_CHAR, ord(char), 0)

            if delay > 0:
                time.sleep(delay)

        print(f"按键文本发送完成")
        return True

    except Exception as e:
        print(f"按键文本发送失败: {e}")
        return False


def press_combo(hwnd, keys, delay=0.1):
    """
    向后台窗口发送组合键

    Args:
        hwnd: 窗口句柄
        keys: 按键列表，如 [win32con.VK_CONTROL, ord('A')]
        delay: 按键间的延迟（秒）
    """
    try:
        # 先按下所有修饰键（Ctrl、Shift、Alt等）
        for key in keys[:-1]:
            # 发送KEYDOWN消息
            win32gui.PostMessage(hwnd, win32con.WM_KEYDOWN, key, 0)
            print(f'修饰键{key}')
            if delay > 0:
                time.sleep(delay)

        # 按下主键
        main_key = keys[-1]
        win32gui.PostMessage(hwnd, win32con.WM_KEYDOWN, main_key, 0)
        print(f'主键{main_key}')
        if delay > 0:
            time.sleep(delay)

        # 释放主键
        win32gui.PostMessage(hwnd, win32con.WM_KEYUP, main_key, 0)
        if delay > 0:
            time.sleep(delay)

        # 释放所有修饰键（顺序与按下时相反）
        for key in reversed(keys[:-1]):
            win32gui.PostMessage(hwnd, win32con.WM_KEYUP, key, 0)
            if delay > 0:
                time.sleep(delay)

        print(f"组合键发送成功: {keys}")
        return True

    except Exception as e:
        print(f"组合键发送失败: {e}")
        return False


def press_special(hwnd, key_name, delay=0.05):
    """
    发送特殊功能键

    Args:
        hwnd: 窗口句柄
        key_name: 按键名称
        delay: 延迟（秒）

    Returns:
        bool: 是否成功
    """
    key_map = {
        '.': win32con.VK_DECIMAL,
        'enter': win32con.VK_RETURN,
        'tab': win32con.VK_TAB,
        'space': win32con.VK_SPACE,
        'backspace': win32con.VK_BACK,
        'delete': win32con.VK_DELETE,
        'esc': win32con.VK_ESCAPE,
        'home': win32con.VK_HOME,
        'end': win32con.VK_END,
        'pageup': win32con.VK_PRIOR,
        'pagedown': win32con.VK_NEXT,
        'left': win32con.VK_LEFT,
        'right': win32con.VK_RIGHT,
        'up': win32con.VK_UP,
        'down': win32con.VK_DOWN,
        'f1': win32con.VK_F1,
        'f2': win32con.VK_F2,
        'f3': win32con.VK_F3,
        'f4': win32con.VK_F4,
        'f5': win32con.VK_F5,
        'f6': win32con.VK_F6,
        'f7': win32con.VK_F7,
        'f8': win32con.VK_F8,
        'f9': win32con.VK_F9,
        'f10': win32con.VK_F10,
        'f11': win32con.VK_F11,
        'f12': win32con.VK_F12,
    }

    if key_name.lower() in key_map:
        return press(hwnd, key_map[key_name.lower()], delay=delay)
    else:
        print(f"错误: 未知的特殊键 '{key_name}'")
        return False

def delete_text(hwnd, length=30):
    for i in range(length):
        press(hwnd, win32con.VK_BACK)
        press(hwnd, win32con.VK_DELETE)


def capture_window_region(hwnd, region=None):
    """
    截图指定窗口的特定区域

    Args:
        hwnd: 窗口句柄
        region: 截图区域 (left, top, width, height)，默认为整个窗口

    Returns:
        PIL Image 对象或 None（如果失败）
    """
    if region is None:
        return None
    screenshot = None
    mem_dc = None
    img_dc = None
    window_dc = None
    try:
        # 获取窗口DC
        window_dc = win32gui.GetWindowDC(hwnd)
        if not window_dc:
            print("无法获取窗口DC")
            return None

        # 创建兼容DC
        img_dc = win32ui.CreateDCFromHandle(window_dc)
        mem_dc = img_dc.CreateCompatibleDC()

        # 获取窗口尺寸
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
        window_width = right - left
        window_height = bottom - top

        # 设置截图区域
        capture_left, capture_top, capture_width, capture_height = region
        # 确保不超出窗口边界
        capture_width = min(capture_width, window_width - capture_left)
        capture_height = min(capture_height, window_height - capture_top)

        # 创建位图
        screenshot = win32ui.CreateBitmap()
        screenshot.CreateCompatibleBitmap(img_dc, capture_width, capture_height)
        mem_dc.SelectObject(screenshot)

        # 复制指定区域的图像数据
        mem_dc.BitBlt(
            (0, 0),
            (capture_width, capture_height),
            img_dc,
            (capture_left, capture_top),
            win32con.SRCCOPY
        )

        # 转换为PIL图像
        bmpinfo = screenshot.GetInfo()
        bmpstr = screenshot.GetBitmapBits(True)
        im = Image.frombuffer(
            'RGB',
            (bmpinfo['bmWidth'], bmpinfo['bmHeight']),
            bmpstr, 'raw', 'BGRX', 0, 1
        )

        return im

    except Exception as e:
        print(f"截图失败: {e}")
        return None

    finally:
        # 清理资源
        try:
            mem_dc.DeleteDC()
            win32gui.DeleteObject(screenshot.GetHandle())
            img_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, window_dc)
        except:
            pass


def quick_capture(hwnd, save_path, region=None):
    """
    快速截图并保存

    Args:
        hwnd: 窗口句柄
        save_path: 保存路径
        region: 可选，截图区域 (left, top, width, height)
    """
    image = capture_window_region(hwnd, region)
    if image:
        image.save(save_path)
        print(f"截图已保存: {save_path}")
        return True
    else:
        print("截图失败")
        return False
