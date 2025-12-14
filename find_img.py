import pyautogui
import time
import os


def find_and_click(confidence, grayscale, image_path, region, clicks=1, interval=0.1, timeout=10):
    """
    查找图片并点击

    参数:
    - image_path: 图片路径
    - clicks: 点击次数
    - interval: 点击间隔
    - timeout: 超时时间（秒）
    """
    start_time = time.time()

    while time.time() - start_time < timeout:
        location = pyautogui.locateOnScreen(
            image_path,
            region=region,
            confidence=confidence,
            grayscale=grayscale
        )

        if location:
            center_x = location.left + location.width // 2
            center_y = location.top + location.height // 2

            pyautogui.click(center_x, center_y, clicks=clicks, interval=interval)
            print(f"已点击图片 '{os.path.basename(image_path)}'")
            return True

        time.sleep(0.5)  # 每次查找间隔

    print(f"超时: 在 {timeout} 秒内未找到图片 '{image_path}'")
    return False


def find_all_occurrences(confidence, grayscale, image_path, region):
    """
    查找图片的所有出现位置

    返回:
    - 找到的所有位置列表
    """
    try:
        locations = pyautogui.locateAllOnScreen(
            image_path,
            confidence=confidence,
            grayscale=grayscale,
            region=region
        )

        positions = []
        for location in locations:
            center_x = location.left + location.width // 2
            center_y = location.top + location.height // 2
            positions.append((center_x, center_y))

        print(f"找到 {len(positions)} 个匹配项")
        return positions

    except Exception as e:
        print(f"查找所有出现位置时出错: {e}")
        return []


def wait_for_image(confidence, grayscale, image_path, region, timeout=30, check_interval=0.5):
    """
    等待图片出现

    返回:
    - 找到时的坐标，超时返回 None
    """
    # 前置检查：验证图片文件是否存在
    if not os.path.exists(image_path):
        print(f"❌ 错误：图片文件不存在 - {image_path}")
        return None

    start_time = time.time()

    while time.time() - start_time < timeout:
        try:
            location = pyautogui.locateOnScreen(
                image_path,
                region=region,
                confidence=confidence,
                grayscale=grayscale
            )

            if location:
                center_x = location.left + location.width // 2
                center_y = location.top + location.height // 2
                print(image_path, f"✅ 图片出现，位置: ({center_x}, {center_y})")
                return {
                    "x": center_x,
                    "y": center_y
                }

            print(f"⏳ 等待图片出现... ({int(time.time() - start_time)}/{timeout}秒)")
            time.sleep(check_interval)

        except pyautogui.ImageNotFoundException:
            # 这是正常情况，图片未找到，继续等待
            print(f"⏳ 等待图片出现... ({int(time.time() - start_time)}/{timeout}秒)")
            time.sleep(check_interval)
            continue

        except Exception as e:
            print(f"❌ 识别图片时发生错误: {e}")
            # 根据错误类型决定是否重试
            if "confidence" in str(e).lower():
                print("⚠️  confidence参数错误，建议检查值是否在0-1之间")
                return None
            else:
                # 其他错误等待后重试
                time.sleep(check_interval)
                continue

    print(f"⏰ 等待超时: {timeout} 秒内图片未出现")
    return None


def verify_image_present(confidence, grayscale, image_path, region, max_attempts=3):
    """
    验证图片是否存在（多次尝试）
    """
    print(confidence, grayscale, image_path, region, max_attempts)
    try:
        for attempt in range(max_attempts):
            location = pyautogui.locateOnScreen(
                image_path,
                region=region,
                confidence=confidence,
                grayscale=grayscale
            )

            if location:
                return {
                    "result": True,
                    "x": location.left + location.width // 2,
                    "y": location.top + location.height // 2
                }

            time.sleep(0.5)

        return {
            "result": False,
        }
    except Exception as e:
        print(e)
        return {
            "result": False,
        }
