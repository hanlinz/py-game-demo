from util import delay, accountList
import diy_win32
import win32con
import find_img_by_win32
import concurrent.futures
import threading


def login_all(windows, max_workers=6):
    """
    使用线程池并发执行登录

    Args:
        windows: 窗口列表
        max_workers: 最大线程数，默认None（自动设置）
    """
    # 创建线程安全的计数器（如果需要）
    counter_lock = threading.Lock()
    completed_count = 0

    def login_with_counter(window, index):
        try:
            result = login_tlbb(window, index)
            # 更新完成计数（线程安全）
            with counter_lock:
                nonlocal completed_count
                completed_count += 1
                print(f"已完成 {completed_count}/{len(windows)}")
            return result
        except Exception as e:
            print(f"窗口 {index} 登录失败: {e}")
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有任务
        future_to_window = {
            executor.submit(login_with_counter, window, i): (window, i)
            for i, window in enumerate(windows)
        }

        # 等待所有任务完成并获取结果
        results = []
        for future in concurrent.futures.as_completed(future_to_window):
            window_info = future_to_window[future]
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"任务执行异常: {e}")
                results.append(None)

    print(f"所有登录任务完成，成功: {len([r for r in results if r])}/{len(windows)}")
    return results

def login_tlbb(window, i):
    print('账号', i + 1, ': ', accountList[i])
    # 选择大区  第一大区 x 180 y 280
    is_step_1 = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.8, grayscale=True,
                                                       image_path=f'./images/login/step1.png',
                                                       region=(0, 0, window.width, window.height), max_attempts=1)
    print('\t\t是否登录第一步:', is_step_1["result"])
    delay(0.8)
    if is_step_1["result"]:
        diy_win32.double_click(window._hWnd, 180, 255)
        delay(1)
    # 如果是登录第二步，选择紫禁之巅
    is_step_2 = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                       image_path=f'./images/login/step2.png',
                                                       region=(0, 0, window.width, window.height),
                                                       max_attempts=1)
    print('\t\t是否登录第二步:', is_step_2["result"])
    if is_step_2["result"]:
        # 紫禁之巅   x 250 y 206
        diy_win32.double_click(window._hWnd, 250, 176)
        delay(0.8)
        # 点击确认选择服务器
        diy_win32.double_click(window._hWnd, 640, 300)
        delay(0.8)
    #  是否是第三步登录，要输入账号密码了
    is_step_3 = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                       image_path=f'./images/login/step3.png',
                                                       region=(0, 0, window.width, window.height),
                                                       max_attempts=1)
    print('\t\t是否登录第三步:', is_step_3["result"])
    if is_step_3["result"]:
        # 账号：390 270
        diy_win32.double_click(window._hWnd, 390, 240)
        delay(0.8)
        diy_win32.delete_text(window._hWnd, 10)
        delay(2)
        # 输入账号
        diy_win32.input_text(window._hWnd, accountList[i]["email"])
        delay(2)
        # 移动到密码：390 320
        diy_win32.click(window._hWnd, 390, 290)
        delay(0.8)
        # diy_win32.press_combo(window._hWnd, [win32con.VK_CONTROL, ord('a')])
        delay(1)
        diy_win32.delete_text(window._hWnd, 10)
        delay(1)
        # 输入密码
        diy_win32.input_text(window._hWnd, accountList[i]["password"])
        delay(2)
        # 点击进入游戏 按钮：410 420
        diy_win32.click(window._hWnd, 410, 390)
        delay(3)
        find_img_by_win32.wait_for_image(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                         image_path=f'./images/login/start.png',
                                         region=(0, 0, window.width, window.height), timeout=30,
                                         check_interval=2)
    #  是否是第三步登录，要输入账号密码了
    is_login = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                     image_path=f'./images/login/start.png',
                                                     region=(0, 0, window.width, window.height),
                                                     max_attempts=1)
    print('\t\t是否登录成功:', is_login["result"])
    if is_login["result"]:
        # 点击开始游戏 按钮：410 420
        diy_win32.click(window._hWnd, 400, 525)
        delay(3)
        find_img_by_win32.wait_for_image(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                         image_path=f'./images/desktop/fulidating.png',
                                         region=(0, 0, window.width, window.height), timeout=30,
                                         check_interval=2)
        delay(1)
    #  是否成功进入游戏
    is_success = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                        image_path=f'./images/desktop/fulidating.png',
                                                        region=(0, 0, window.width, window.height),
                                                        max_attempts=1)
    print('\t\t是否进入游戏:', is_success["result"])
    if is_success["result"]:
        diy_win32.press_special(window._hWnd, 'f11')
        delay(0.8)
        diy_win32.press_special(window._hWnd, 'f12')
    try:
        if i == 0:
            window.moveTo(10, 0)
        else:
            window.moveTo(i * 180, i * 80)
    except Exception as e:
        print('\t\t窗口移动成功')
        print(e)
        if e:
            print('\t\t窗口移动成功')
        else:
            print('\t\t窗口移动失败')
    return None
