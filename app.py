# app.py
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import sys
import os
import team
import auto_pick
import auto_task
import main as m


class PythonAppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("我的 Python 工具")
        self.root.geometry("800x600")

        # 设置图标（可选）
        try:
            self.root.iconbitmap("./images/favicon.ico")  # 需要准备一个 .ico 文件
        except:
            pass

        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 标题
        title_label = ttk.Label(main_frame, text="Python 工具集",
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # 按钮区域
        self.create_buttons(main_frame)

        # 输出区域
        self.create_output_area(main_frame)

        # 状态栏
        self.create_status_bar(main_frame)

    def create_buttons(self, parent):
        """创建功能按钮"""
        button_frame = ttk.LabelFrame(parent, text="功能选择", padding="10")
        button_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        # 按钮1 - 登录功能
        btn1 = ttk.Button(button_frame, text="登录功能",
                          command=self.run_login)
        btn1.grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

        # 按钮2 - 自动组队
        btn2 = ttk.Button(button_frame, text="自动组队",
                          command=self.run_team)
        btn2.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        # 按钮3 - 自动答题
        btn3 = ttk.Button(button_frame, text="自动答题",
                          command=self.run_auto_answer)
        btn3.grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)

        # 按钮4 - 开启乾坤壶
        btn4 = ttk.Button(button_frame, text="开启乾坤壶",
                          command=self.run_open_hu)
        btn4.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)

        # 按钮5 - 关闭乾坤壶
        btn5 = ttk.Button(button_frame, text="关闭乾坤壶",
                          command=self.run_close_hu)
        btn5.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)

        # 停止按钮
        self.stop_btn = ttk.Button(button_frame, text="停止执行",
                                   command=self.stop_execution,
                                   state="disabled")
        self.stop_btn.grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)

        # 配置网格权重
        for i in range(3):
            button_frame.columnconfigure(i, weight=1)

    def create_output_area(self, parent):
        """创建输出显示区域"""
        output_frame = ttk.LabelFrame(parent, text="执行输出", padding="10")
        output_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 文本框显示输出
        self.output_text = scrolledtext.ScrolledText(output_frame,
                                                     height=15,
                                                     width=80,
                                                     font=("Consolas", 10))
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 清空按钮
        clear_btn = ttk.Button(output_frame, text="清空输出",
                               command=self.clear_output)
        clear_btn.grid(row=1, column=0, pady=(5, 0), sticky=tk.E)

        # 配置权重
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        parent.rowconfigure(2, weight=1)

    def create_status_bar(self, parent):
        """创建状态栏"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))

        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(status_frame, textvariable=self.status_var)
        status_label.grid(row=0, column=0, sticky=tk.W)

        # 进度条
        self.progress = ttk.Progressbar(status_frame, mode='indeterminate')
        self.progress.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(20, 0))

        status_frame.columnconfigure(1, weight=1)

    def log_output(self, message):
        """在输出区域显示消息"""
        self.output_text.insert(tk.END, f"{message}\n")
        self.output_text.see(tk.END)
        self.root.update()

    def clear_output(self):
        """清空输出区域"""
        self.output_text.delete(1.0, tk.END)

    def update_status(self, message, show_progress=False):
        """更新状态栏"""
        self.status_var.set(message)
        if show_progress:
            self.progress.start()
        else:
            self.progress.stop()
        self.root.update()

    def run_in_thread(self, func, *args):
        """在新线程中运行函数"""
        self.stop_btn.config(state="normal")
        thread = threading.Thread(target=func, args=args)
        thread.daemon = True
        thread.start()

    def stop_execution(self):
        """停止执行"""
        self.update_status("正在停止...")
        # 这里可以添加停止逻辑
        self.stop_btn.config(state="disabled")
        self.update_status("已停止")

    # ===== 你的功能方法 =====

    def run_login(self):
        """运行登录功能"""

        def execute():
            try:
                self.update_status("正在执行登录功能...", True)
                self.log_output("开始登录功能...")

                # 调用你的截图代码
                from login import login_tlbb
                controller = m.TLBBController()
                windows = controller.find_windows()
                if m.get_tlbb(windows):
                    login_tlbb(windows)

                self.log_output("✅ 登录功能执行完成")
                self.update_status("登录功能完成")

            except Exception as e:
                self.log_output(f"❌ 错误: {e}")
                self.update_status("执行出错")
            finally:
                self.stop_btn.config(state="disabled")

        self.run_in_thread(execute)

    def run_team(self):
        """运行自动组队功能"""

        def execute():
            try:
                self.update_status("正在执行自动组队...", True)
                self.log_output("开始自动组队...")

                # 调用你的代码
                import team
                controller = m.TLBBController()
                windows = controller.find_windows()
                if m.get_tlbb(windows):
                    window = windows[0]
                    team.create_team(window)
                    team.break_team(window)
                    team.invite_member(window, len(windows) - 1)
                    for i in range(len(windows) - 1):
                        team.accept_invite(windows[i + 1])

                self.log_output("✅ 自动组队完成")
                self.update_status("自动组队完成")

            except Exception as e:
                self.log_output(f"❌ 错误: {e}")
                self.update_status("执行出错")
            finally:
                self.stop_btn.config(state="disabled")

        self.run_in_thread(execute)

    def run_auto_answer(self):
        """运行自动答题"""

        def execute():
            try:
                self.update_status("正在执行自动答题...", True)
                self.log_output("开始自动答题...")

                # 调用你的自动答题代码
                from auto_task import auto_answer
                controller = m.TLBBController()
                windows = controller.find_windows()
                if m.get_tlbb(windows):
                    for i in range(len(windows)):
                        auto_answer(windows[i])

                self.log_output("✅ 自动答题完成")
                self.update_status("自动答题完成")

            except Exception as e:
                self.log_output(f"❌ 错误: {e}")
                self.update_status("执行出错")
            finally:
                self.stop_btn.config(state="disabled")

        self.run_in_thread(execute)

    def run_open_hu(self):
        """运行开启乾坤壶"""

        def execute():
            try:
                self.update_status("正在处理文件...", True)
                self.log_output("开始开启乾坤壶...")

                # 调用你的开启乾坤壶代码
                from auto_pick import open_hu
                controller = m.TLBBController()
                windows = controller.find_windows()
                if m.get_tlbb(windows):
                    for i in range(len(windows)):
                        open_hu(windows[i])

                self.log_output("✅ 开启乾坤壶完成")
                self.update_status("开启乾坤壶完成")

            except Exception as e:
                self.log_output(f"❌ 错误: {e}")
                self.update_status("执行出错")
            finally:
                self.stop_btn.config(state="disabled")

        self.run_in_thread(execute)

    def run_close_hu(self):
        """运行关闭乾坤壶"""

        def execute():
            try:
                self.update_status("正在备份数据...", True)
                self.log_output("开始关闭乾坤壶...")

                # 调用你的备份代码
                from auto_pick import close_hu
                controller = m.TLBBController()
                windows = controller.find_windows()
                if m.get_tlbb(windows):
                    for i in range(len(windows)):
                        close_hu(windows[i])

                self.log_output("✅ 关闭乾坤壶完成")
                self.update_status("关闭乾坤壶完成")

            except Exception as e:
                self.log_output(f"❌ 错误: {e}")
                self.update_status("执行出错")
            finally:
                self.stop_btn.config(state="disabled")

        self.run_in_thread(execute)


def main():
    """主函数"""
    try:
        root = tk.Tk()
        app = PythonAppGUI(root)

        # 使窗口可调整大小
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        root.mainloop()
    except Exception as e:
        print(f"应用程序启动失败: {e}")
        input("按回车键退出...")


if __name__ == "__main__":
    main()