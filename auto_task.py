import find_img
from util import delay, clear_screen
from ocr import screenshot_and_ocr_tesseract
from answer import get_question
import keda_ocr
import diy_win32
import concurrent.futures
import threading
import random
import find_img_by_win32


def click_xiuxingshu(window):
    delay(3)
    # 点击修行书
    diy_win32.click(window._hWnd, 562, 24)
    delay(1)


def answer_all(windows, max_workers=6):
    """
    使用线程池并发执行登录

    Args:
        windows: 窗口列表
        max_workers: 最大线程数，默认None（自动设置）
    """
    # 创建线程安全的计数器（如果需要）
    counter_lock = threading.Lock()
    completed_count = 0

    def answer_with_counter(window, index):
        try:
            result = auto_answer(window)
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
            executor.submit(answer_with_counter, window, i): (window, i)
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


def get_region(window):
    return [
        {
            "width": 800,
            "height": 600,
            "question": (202, 212, 302, 66),
            "all-answer": (207, 284, 294, 90),
            "answer1": (207, 289, 140, 29),
            "answer2": (359, 289, 140, 29),
            "answer3": (207, 340, 140, 29),
            "answer4": (359, 340, 140, 29),
            "finish": './images/keju/finish-0.png',
            "baoxiang": [598, 322]
        },
        {
            # 1024  768
            "width": 1024,
            "height": 768,
            "question": (257, 268, 389, 84),
            "all-answer": (262, 363, 380, 112),
            "answer1": (263, 364, 183, 44),
            "answer2": (457, 364, 183, 44),
            "answer3": (263, 430, 183, 44),
            "answer4": (457, 430, 183, 44),
            "finish": './images/keju/finish-1.png',
            "baoxiang": [770, 382]
        }
    ]


def count_common_chars_with_duplicates(str1, str2):
    """计算两个字符串中相同字符的数量（考虑重复字符）"""
    from collections import Counter

    counter1 = Counter(str1)
    counter2 = Counter(str2)

    common_count = 0
    for char in set(str1) & set(str2):
        common_count += min(counter1[char], counter2[char])

    return common_count


def auto_answer(window):
    clear_screen(window)
    delay(1)
    click_xiuxingshu(window)
    has_begin = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.95, grayscale=True,
                                                       image_path=f'./images/keju/begin.png',
                                                       region=(0, 0, window.width, window.height), max_attempts=1)
    print('\t\t找到科举乡试:', has_begin)
    delay(0.8)
    if has_begin["result"] and has_begin["y"] < 240:
        diy_win32.click(window._hWnd, 695, 146)
    else:
        print('未找到科举入口或者答题已完成,结束任务')
        return None
    # 点击科举
    diy_win32.click(window._hWnd, 683, 147)
    delay(1)
    # 图像识别
    region_list = get_region(window)
    config = region_list[0]
    if window.width != config["width"] or window.height != config["height"]:
        window.resizeTo(newWidth=config["width"], newHeight=config["height"])
        delay(3)
    # dati_by_tesseract(window, config)
    dati_by_keda(window, config)
    return None


def finisth_dati(window, config):
    is_finish = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.9, grayscale=True,
                                                       image_path=config["finish"],
                                                       region=(0, 0, window.width, window.height),
                                                       max_attempts=3)
    if is_finish["result"]:
        # 答题结束，领取宝箱
        diy_win32.click(window._hWnd, config["baoxiang"][0], config["baoxiang"][1] - 30)
        delay(1)
        diy_win32.press_special(window._hWnd, 'esc')
        delay(1)
        if window.width != 800 or window.height != 600:
            window.resizeTo(newWidth=800, newHeight=600)
            delay(3)
        return True
    return False


def dati_by_tesseract(window, config):
    is_finish = finisth_dati(window, config)
    if is_finish:
        return None
    question = screenshot_and_ocr_tesseract(region=config["question"])
    print(question)
    obj = get_question(question)
    print(obj)
    if obj is not None:
        answer = obj["a"]
        # 答案1
        answer1 = screenshot_and_ocr_tesseract(region=config["answer1"])
        count1 = count_common_chars_with_duplicates(answer, answer1)
        # 答案2
        answer2 = screenshot_and_ocr_tesseract(region=config["answer2"])
        count2 = count_common_chars_with_duplicates(answer, answer2)
        # 答案3
        answer3 = screenshot_and_ocr_tesseract(region=config["answer3"])
        count3 = count_common_chars_with_duplicates(answer, answer3)
        # 答案4
        answer4 = screenshot_and_ocr_tesseract(region=config["answer4"])
        count4 = count_common_chars_with_duplicates(answer, answer4)
        print('answer1: ', answer1, "相同字符数量：", count1)
        print('answer2: ', answer2, "相同字符数量：", count2)
        print('answer3: ', answer3, "相同字符数量：", count3)
        print('answer4: ', answer4, "相同字符数量：", count4)
        max_count = max(count1, count2, count3, count4)
        print("最大数是：", max_count)
        if max_count < 2:
            return None
        if max_count == count1:
            print("answer1", config["answer1"][0] + 20, config["answer1"][1] - 20)
            diy_win32.click(window._hWnd, ["answer1"][0] + 20, config["answer1"][1] - 20)
            delay(1)
        if max_count == count2:
            print("answer2", config["answer2"][0] + 20, config["answer2"][1] - 20)
            diy_win32.click(window._hWnd, config["answer2"][0] + 20, config["answer2"][1] - 20)
            delay(1)
        if max_count == count3:
            print("answer3", config["answer3"][0] + 20, config["answer3"][1] - 20)
            diy_win32.click(window._hWnd, config["answer3"][0] + 20, config["answer3"][1] - 20)
            delay(1)
        if max_count == count4:
            print("answer4", config["answer4"][0] + 20, config["answer4"][1] - 20)
            diy_win32.click(window._hWnd, config["answer4"][0] + 20, config["answer4"][1] - 20)
            delay(1)
        delay(1)
        return dati_by_tesseract(window, config)
    else:
        return None


def dati_by_keda(window, config):
    is_finish = finisth_dati(window, config)
    if is_finish:
        return None
    question = keda_ocr.get_question(hwnd=window._hWnd, region=config["question"])
    print(question)
    obj = get_question(question)
    print(obj)
    if obj is not None:
        answer_index = keda_ocr.get_answer_index(hwnd=window._hWnd, region=config["all-answer"], answer_str=obj["a"])
        print("答案是第几个选项：", answer_index)
        if answer_index is not None:
            diy_win32.click(window._hWnd, config[f"answer{answer_index}"][0] + 50,
                            config[f"answer{answer_index}"][1] - 20)
            delay(1)
            return dati_by_keda(window, config)
        else:
            # ocr 识别错误，重试一次，再错就停止
            answer_index = keda_ocr.get_answer_index(hwnd=window._hWnd, region=config["all-answer"], answer_str=obj["a"])
            print("答案是第几个选项：", answer_index)
            if answer_index is not None:
                diy_win32.click(window._hWnd, config[f"answer{answer_index}"][0] + 50,
                                config[f"answer{answer_index}"][1] - 20)
                delay(1)
                return dati_by_keda(window, config)
            return None
    else:
        answer_index = random.randrange(1, 5)
        diy_win32.click(window._hWnd, config[f"answer{answer_index}"][0] + 50, config[f"answer{answer_index}"][1] - 20)
        delay(1)
        return dati_by_keda(window, config)
