# This is a sample Python script.
import pyautogui
# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
import pygetwindow as gw
import subprocess
import os
import threading
import login
import team
import auto_pick
import auto_task
import sys
import diy_win32
import find_img_by_win32
import time


def run_2box_cli_realtime(target_program, program_arguments=None):
    """
    实时输出处理的执行函数
    """
    box_exe_path = r"D:\2Box\2Box.exe"

    if not os.path.exists(box_exe_path):
        print(f"错误: 未找到 {box_exe_path}")
        return False

    command = [box_exe_path, target_program]
    if program_arguments:
        command.extend(program_arguments)

    def read_output(pipe, pipe_name):
        """读取输出流的线程函数"""
        for line in iter(pipe.readline, ''):
            if line:
                print(f"[{pipe_name}] {line.strip()}")
        pipe.close()

    try:
        print(f"执行命令: {' '.join(command)}")

        # 启动进程
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,  # 行缓冲
            universal_newlines=True
        )

        # 创建线程来实时读取输出
        stdout_thread = threading.Thread(
            target=read_output,
            args=(process.stdout, "STDOUT")
        )
        stderr_thread = threading.Thread(
            target=read_output,
            args=(process.stderr, "STDERR")
        )

        stdout_thread.start()
        stderr_thread.start()

        # 等待进程完成
        return_code = process.wait()

        # 等待输出线程完成
        stdout_thread.join()
        stderr_thread.join()

        print(f"进程完成，返回码: {return_code}")
        return return_code == 0

    except Exception as e:
        print(f"执行错误: {e}")
        return False


class TLBBController:
    def __init__(self):
        self.windows = []
        self.gameData = {}

    def find_windows(self):
        """查找所有窗口"""
        self.windows = []
        self.gameData = {}
        for window in gw.getAllWindows():
            if "天龙八部" in window.title:
                self.windows.append(window)
                self.gameData[window._hWnd] = {
                    'x': window.left,
                    'y': window.top,
                    'width': window.width,
                    'height': window.height,
                    'userName': ''
                }
        self.windows = sorted(self.windows, key=lambda window: window._hWnd)
        return self.windows

    def get_window_info(self):
        """获取窗口信息"""
        info = []
        for i, window in enumerate(self.windows):
            info.append({
                'index': i,
                'title': window.title,
                'position': (window.left, window.top),
                'size': (window.width, window.height)
            })
        return info

def get_tlbb(windows):
    print(windows)
    if len(windows) > 0:
        # for info in controller.get_window_info():
        #     print(f"窗口 {info['index']}: {info['title']}: {info['position']}")
        return True
    else:
        print("未找到游戏窗口")
        return False


def main():
    print("脚本名称:", sys.argv[0])
    print("所有参数:", sys.argv[1:])
    print("参数个数:", len(sys.argv) - 1)

    # 处理参数
    if len(sys.argv) > 1:
        for i, arg in enumerate(sys.argv[1:], 1):
            print(f"参数 {i}: {arg}")

    # 简单的参数检查
    if len(sys.argv) < 2:
        print("用法: python main.py <参数1> <参数2> ...")
        return
    controller = TLBBController()
    windows = controller.find_windows()
    if get_tlbb(windows):
        # 根据参数执行不同功能
        if sys.argv[1] == "login":
            has_exe = False
            for i in range(len(windows)):
                window = windows[i]
                print(window.title, window.width, window.height)
                # 登陆器
                if window.width == 1117 and window.height == 812:
                    print(f"第{i + 1}个窗口是登陆器")
                    has_exe = True
                    diy_win32.click(window._hWnd, 940, 640)
            if has_exe:
                # 如果有登陆器，等待10秒后再登录
                time.sleep(10)
                windows = controller.find_windows()
            login.login_all(windows, 6)
        elif sys.argv[1] == "team":
            window = windows[0]
            team.create_team(window)
            team.invite_member(window, len(windows) - 1)
            for i in range(len(windows) - 1):
                team.accept_invite(windows[i + 1])
        elif sys.argv[1] == "keju":
            auto_task.answer_all(windows)

# Press the green button in the gutter to run the script.

def test():
    controller = TLBBController()
    windows = controller.find_windows()
    if get_tlbb(windows):
        # print('hello world')
        # login.login_tlbb(windows)
        windows = controller.find_windows()
        # login.login_all(windows, 6)
        # time.sleep(3)
        # team.create_team(windows[0])
        # team.invite_member(windows[0], len(windows) - 1)
        # for i in range(len(windows) - 1):
        #     team.accept_invite(windows[i + 1])
        # diy_win32.quick_capture(windows[0]._hWnd, save_path="./images/test.png", region=(447, 126, 265, 62))
        # has_begin = find_img_by_win32.verify_image_present(hwnd=window._hWnd, confidence=0.8, grayscale=True,
        #                                                 image_path=f'./images/keju/begin.png',
        #                                                 region=(0, 0, window.width, window.height), max_attempts=1)
        # print('\t\t找到科举乡试:', has_begin["result"])
        # time.sleep(0.8)
        # if has_begin["result"]:
        #     diy_win32.click(window._hWnd, 695, 146)
        # else:
        #     print('未找到科举入口')

        # diy_win32.quick_capture(windows[0]._hWnd, save_path="./images/test1.png", region=(202, 212, 302, 66))
        # diy_win32.quick_capture(windows[0]._hWnd, save_path="./images/test2.png", region=(207, 284, 294, 90))
        # "question": (195, 212, 302, 66),
        # "all-answer": (200, 284, 294, 90),

if __name__ == '__main__':
    main()
    # test()
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
