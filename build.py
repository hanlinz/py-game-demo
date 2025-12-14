# build.py
import PyInstaller.__main__
import os


def build_exe():
    params = [
        'app.py',  # 主程序文件
        '--name=TLBBGL',  # 生成的exe名称
        '--onefile',  # 打包为单个文件
        '--windowed',  # 无控制台窗口
        '--icon=icon.ico',  # 图标文件
        '--add-data=config.ini;.',  # 包含配置文件
        '--add-data=images;images',  # 包含图片文件夹
        '--hidden-import=pyautogui',  # 隐藏导入的模块
        '--hidden-import=PIL',
        '--hidden-import=opencv',
        '--clean',  # 清理临时文件
    ]

    PyInstaller.__main__.run(params)


if __name__ == "__main__":
    build_exe()