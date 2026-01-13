import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
import traceback
import utils
from utils import loadChineseFile, createCharacter, createIdeology


class Victoria3ModTool:
    def __init__(self, root):
        self.root = root
        self.root.title("维多利亚3 Mod工具 (By 六星干员祥)")
        # 使用更大的初始窗口尺寸
        self.root.geometry("1200x800")

        # 设置窗口最小尺寸
        self.root.minsize(1000, 700)

        # 初始化变量
        self.lawEvaluateList = []
        self.data_dict = ""
        self.GameFile = ""
        self.ModFile = ""
        self.language = "simp_chinese"

        # 加载配置
        self.load_config()

        # 创建UI
        self.create_ui()

    def load_config(self):
        """加载配置文件"""
        try:
            with open('json/var.json', 'r') as file:
                data = json.load(file)
                self.GameFile = data.get("GameFile", "")
                self.ModFile = data.get("ModFile", "")
                self.language = data.get("language", "simp_chinese")

            with open('json/VIC3.json', 'r', encoding='utf-8-sig') as f:
                self.data_dict = json.load(f)
        except Exception as e:
            messagebox.showwarning("警告", f"加载配置文件失败: {str(e)}")

    def create_ui(self):
        """创建用户界面"""
        # 创建笔记本式标签页
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # 添加各个标签页
        self.setup_file_settings_tab()
        self.setup_character_create_tab()
        self.setup_ideology_create_tab()
        self.setup_excel_batch_tab()

    def setup_file_settings_tab(self):
        """设置文件设置标签页"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="文件设置")

        # 使用网格布局管理器，更好地利用空间
        tab.columnconfigure(1, weight=1)

        # 游戏文件路径
        game_file_frame = ttk.LabelFrame(tab, text="游戏文件设置", padding=10)
        game_file_frame.grid(row=0, column=0, columnspan=2, sticky='we', padx=5, pady=5)
        game_file_frame.columnconfigure(1, weight=1)

        ttk.Label(game_file_frame, text="原版游戏文件路径:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.game_file_input = ttk.Entry(game_file_frame)
        self.game_file_input.insert(0, self.GameFile)
        self.game_file_input.grid(row=0, column=1, sticky='we', padx=5, pady=5)
        self.game_file_browse = ttk.Button(game_file_frame, text="浏览", command=self.browse_game_file)
        self.game_file_browse.grid(row=0, column=2, padx=5, pady=5)

        # MOD文件路径
        ttk.Label(game_file_frame, text="MOD文件路径:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.mod_file_input = ttk.Entry(game_file_frame)
        self.mod_file_input.insert(0, self.ModFile)
        self.mod_file_input.grid(row=1, column=1, sticky='we', padx=5, pady=5)
        self.mod_file_browse = ttk.Button(game_file_frame, text="浏览", command=self.browse_mod_file)
        self.mod_file_browse.grid(row=1, column=2, padx=5, pady=5)

        # 语言选择
        language_frame = ttk.LabelFrame(tab, text="语言选择", padding=10)
        language_frame.grid(row=1, column=0, columnspan=2, sticky='we', padx=5, pady=5)

        self.language_var = tk.StringVar(value=self.language)
        self.language_chinese = ttk.Radiobutton(language_frame, text="简体中文",
                                                variable=self.language_var, value="simp_chinese")
        self.language_english = ttk.Radiobutton(language_frame, text="英文",
                                                variable=self.language_var, value="english")
        self.language_chinese.pack(side='left', padx=10)
        self.language_english.pack(side='left', padx=10)

        # 按钮 - 放在底部
        button_frame = ttk.Frame(tab)
        button_frame.grid(row=2, column=0, columnspan=2, sticky='we', padx=5, pady=10)
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)

        self.confirm_path_btn = ttk.Button(button_frame, text="确认路径", command=self.confirm_path)
        self.confirm_path_btn.grid(row=0, column=0, padx=5, pady=5, sticky='e')

        self.load_data_btn = ttk.Button(button_frame, text="载入数据", command=self.load_data)
        self.load_data_btn.grid(row=0, column=1, padx=5, pady=5, sticky='w')

    def setup_character_create_tab(self):
        """设置角色创建标签页 - 优化布局"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="角色创建")

        # 使用网格布局，更好地利用空间
        tab.columnconfigure(0, weight=1)
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(0, weight=1)

        # 左侧框架 - 基本信息
        left_frame = ttk.Frame(tab)
        left_frame.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)

        # 右侧框架 - 详细信息和输出
        right_frame = ttk.Frame(tab)
        right_frame.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)

        # 左侧内容
        # 基本信息
        basic_info_frame = ttk.LabelFrame(left_frame, text="角色基本信息", padding=10)
        basic_info_frame.pack(fill='x', padx=5, pady=5)
        basic_info_frame.columnconfigure(1, weight=1)

        ttk.Label(basic_info_frame, text="姓氏:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.character_chinese_first_name = ttk.Entry(basic_info_frame)
        self.character_chinese_first_name.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(basic_info_frame, text="名字:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.character_chinese_last_name = ttk.Entry(basic_info_frame)
        self.character_chinese_last_name.grid(row=1, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(basic_info_frame, text="英文姓氏:").grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.character_first_name = ttk.Entry(basic_info_frame)
        self.character_first_name.grid(row=2, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(basic_info_frame, text="英文名字:").grid(row=3, column=0, sticky='w', padx=5, pady=2)
        self.character_last_name = ttk.Entry(basic_info_frame)
        self.character_last_name.grid(row=3, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(basic_info_frame, text="性别:").grid(row=4, column=0, sticky='w', padx=5, pady=2)
        self.character_gender = ttk.Combobox(basic_info_frame, values=['男', '女'], state="readonly")
        self.character_gender.set('女')
        self.character_gender.grid(row=4, column=1, sticky='we', padx=5, pady=2)

        # 身份选择
        status_frame = ttk.LabelFrame(left_frame, text="身份", padding=10)
        status_frame.pack(fill='x', padx=5, pady=5)

        self.ig_leader = tk.BooleanVar()
        self.general = tk.BooleanVar()
        self.admiral = tk.BooleanVar()
        self.monarch = tk.BooleanVar()
        self.heir = tk.BooleanVar()
        self.agitator = tk.BooleanVar()
        self.executive = tk.BooleanVar()

        # 使用网格布局身份选项，分两列
        ttk.Checkbutton(status_frame, text="利益集团领袖", variable=self.ig_leader).grid(row=0, column=0, sticky='w',
                                                                                         padx=5, pady=2)
        ttk.Checkbutton(status_frame, text="陆军将领", variable=self.general).grid(row=0, column=1, sticky='w', padx=5,
                                                                                   pady=2)
        ttk.Checkbutton(status_frame, text="海军将领", variable=self.admiral).grid(row=1, column=0, sticky='w', padx=5,
                                                                                   pady=2)
        ttk.Checkbutton(status_frame, text="君主", variable=self.monarch).grid(row=1, column=1, sticky='w', padx=5,
                                                                               pady=2)
        ttk.Checkbutton(status_frame, text="继承人", variable=self.heir).grid(row=2, column=0, sticky='w', padx=5,
                                                                              pady=2)
        ttk.Checkbutton(status_frame, text="鼓动者", variable=self.agitator).grid(row=2, column=1, sticky='w', padx=5,
                                                                                  pady=2)
        ttk.Checkbutton(status_frame, text="企业家", variable=self.executive).grid(row=3, column=0, sticky='w', padx=5,
                                                                                  pady=2)

        # 肖像设置
        portrait_frame = ttk.LabelFrame(left_frame, text="角色肖像设置", padding=10)
        portrait_frame.pack(fill='x', padx=5, pady=5)
        portrait_frame.columnconfigure(1, weight=1)

        ttk.Label(portrait_frame, text="肖像设定:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.portrait_setting = ttk.Combobox(portrait_frame,
                                             values=["", "TOT", "自定义"],
                                             state="readonly")
        self.portrait_setting.set("")  # 默认不启用
        self.portrait_setting.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(portrait_frame, text="肖像标签:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.portrait_label = ttk.Entry(portrait_frame)
        self.portrait_label.grid(row=1, column=1, sticky='we', padx=5, pady=2)
        ttk.Label(portrait_frame, text="(留空则使用英文姓氏+英文名字)").grid(row=1, column=2, sticky='w', padx=5, pady=2)

        # 右侧内容
        # 详细信息
        details_frame = ttk.LabelFrame(right_frame, text="角色详细信息", padding=10)
        details_frame.pack(fill='x', padx=5, pady=5)
        details_frame.columnconfigure(1, weight=1)

        ttk.Label(details_frame, text="利益集团:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.character_interest_group = ttk.Combobox(details_frame,
                                                     values=list(self.data_dict["interestGroup"].values()),
                                                     state="readonly")
        self.character_interest_group.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(details_frame, text="意识形态:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.character_ideology = ttk.Combobox(details_frame, values=list(self.data_dict["ideology"].values()),
                                               state="readonly")
        self.character_ideology.grid(row=1, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(details_frame, text="宗教:").grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.character_religion = ttk.Combobox(details_frame, values=list(self.data_dict["religion"].values()),
                                               state="readonly")
        self.character_religion.grid(row=2, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(details_frame, text="文化:").grid(row=3, column=0, sticky='w', padx=5, pady=2)
        self.character_culture = ttk.Combobox(details_frame, values=list(self.data_dict["culture"].values()),
                                              state="readonly")
        self.character_culture.grid(row=3, column=1, sticky='we', padx=5, pady=2)

        # 特质 - 使用两列布局
        traits_frame = ttk.LabelFrame(right_frame, text="角色特质", padding=10)
        traits_frame.pack(fill='both', expand=True, padx=5, pady=5)
        traits_frame.columnconfigure(1, weight=1)
        traits_frame.columnconfigure(3, weight=1)

        self.character_traits = []
        trait_values = ["无"] + list(self.data_dict["characterTrait"].values())

        for i in range(10):
            col = 0 if i < 5 else 2
            row = i if i < 5 else i - 5

            ttk.Label(traits_frame, text=f"特质{i + 1}:").grid(row=row, column=col, sticky='w', padx=5, pady=1)
            trait_combo = ttk.Combobox(traits_frame, values=trait_values, state="readonly")
            trait_combo.set("无")
            trait_combo.grid(row=row, column=col + 1, sticky='we', padx=5, pady=1)
            self.character_traits.append(trait_combo)

        # 输出设置
        output_frame = ttk.LabelFrame(right_frame, text="输出设置", padding=10)
        output_frame.pack(fill='x', padx=5, pady=5)
        output_frame.columnconfigure(1, weight=1)

        ttk.Label(output_frame, text="生成角色文件名:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.output_character_file = ttk.Entry(output_frame)
        self.output_character_file.insert(0, "demo_characters")
        self.output_character_file.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(output_frame, text="生成角色本地化文件名:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.output_character_localization = ttk.Entry(output_frame)
        self.output_character_localization.insert(0, "demo_characters_localization")
        self.output_character_localization.grid(row=1, column=1, sticky='we', padx=5, pady=2)

        # 创建按钮
        self.create_character_btn = ttk.Button(right_frame, text="创建角色", command=self.create_character)
        self.create_character_btn.pack(pady=10)

    def setup_ideology_create_tab(self):
        """设置意识形态创建标签页 - 使用带图标的单选按钮"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="意识形态创建")

        # 使用网格布局
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        # 基本信息框架
        basic_frame = ttk.LabelFrame(tab, text="意识形态基本信息", padding=10)
        basic_frame.grid(row=0, column=0, sticky='we', padx=5, pady=5)
        basic_frame.columnconfigure(1, weight=1)

        ttk.Label(basic_frame, text="意识形态代码:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.ideology_code = ttk.Entry(basic_frame)
        self.ideology_code.grid(row=0, column=1, sticky='we', padx=5, pady=2)
        ttk.Label(basic_frame, text="(英文，如: ideology_demo)").grid(row=0, column=2, sticky='w', padx=5, pady=2)

        ttk.Label(basic_frame, text="意识形态名称:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.ideology_chinese = ttk.Entry(basic_frame)
        self.ideology_chinese.grid(row=1, column=1, sticky='we', padx=5, pady=2)
        ttk.Label(basic_frame, text="(中文显示名称)").grid(row=1, column=2, sticky='w', padx=5, pady=2)

        ttk.Label(basic_frame, text="意识形态描述:").grid(row=2, column=0, sticky='nw', padx=5, pady=2)
        self.ideology_desc = scrolledtext.ScrolledText(basic_frame, height=3)
        self.ideology_desc.grid(row=2, column=1, sticky='we', padx=5, pady=2)
        ttk.Label(basic_frame, text="(意识形态的详细描述)").grid(row=2, column=2, sticky='nw', padx=5, pady=2)

        ttk.Label(basic_frame, text="意识形态类型:").grid(row=3, column=0, sticky='w', padx=5, pady=2)
        self.ideology_type = ttk.Combobox(basic_frame, values=['角色', '利益集团'], state="readonly")
        self.ideology_type.set('角色')
        self.ideology_type.grid(row=3, column=1, sticky='we', padx=5, pady=2)

        # 法律评价框架 - 修复了 laws 变量的问题
        law_frame = ttk.LabelFrame(tab, text="法律评价设置", padding=10)
        law_frame.grid(row=1, column=0, sticky='nsew', padx=5, pady=5)
        law_frame.columnconfigure(0, weight=1)
        law_frame.rowconfigure(0, weight=1)

        # 创建法律组容器
        law_container = ttk.Frame(law_frame)
        law_container.grid(row=0, column=0, sticky='nsew')
        law_container.columnconfigure(0, weight=1)
        law_container.rowconfigure(0, weight=1)

        # 为法律组容器添加滚动条
        law_canvas = tk.Canvas(law_container)
        law_scrollbar = ttk.Scrollbar(law_container, orient="vertical", command=law_canvas.yview)
        law_scrollable_frame = ttk.Frame(law_canvas)

        law_scrollable_frame.bind(
            "<Configure>",
            lambda e: law_canvas.configure(scrollregion=law_canvas.bbox("all"))
        )

        law_canvas.create_window((0, 0), window=law_scrollable_frame, anchor="nw")
        law_canvas.configure(yscrollcommand=law_scrollbar.set)

        law_canvas.grid(row=0, column=0, sticky='nsew')
        law_scrollbar.grid(row=0, column=1, sticky='ns')

        # 为法律组容器添加鼠标滚轮支持
        def _on_law_mousewheel(event):
            law_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        law_canvas.bind("<MouseWheel>", _on_law_mousewheel)
        law_scrollable_frame.bind("<MouseWheel>", _on_law_mousewheel)

        # 存储所有法律组的单选按钮引用
        self.law_group_widgets = {}

        # 评价选项及其对应的值和表情符号
        self.evaluate_options = [
            ("- 无", "无"),
            ("★★★★★ 极度赞成", "strongly_approve"),
            ("★ 赞成", "approve"),
            ("- 不在意", "neutral"),
            ("☆ 不赞成", "disapprove"),
            ("☆☆☆☆☆ 极度不赞成", "strongly_disapprove")
        ]

        # 使用网格布局法律组，单列显示
        law_scrollable_frame.columnconfigure(0, weight=1)

        # 创建每个法律组的评价设置
        row_num = 0

        for law_group_key, law_group_name in self.data_dict["lawGroup"].items():
            # 检查法律组数据是否存在
            if law_group_key not in self.data_dict:
                print(f"警告: 法律组 {law_group_key} 的数据不存在")
                continue

            # 获取该法律组的所有法律
            law_group_data = self.data_dict[law_group_key]
            if not isinstance(law_group_data, dict):
                print(f"警告: 法律组 {law_group_key} 的数据格式不正确")
                continue

            # 创建法律组的主框架
            group_main_frame = ttk.Frame(law_scrollable_frame)
            group_main_frame.grid(row=row_num, column=0, sticky='we', padx=5, pady=2)
            group_main_frame.columnconfigure(1, weight=1)

            # 创建展开/折叠复选框
            expand_var = tk.BooleanVar(value=False)
            expand_check = ttk.Checkbutton(
                group_main_frame,
                text=law_group_name,
                variable=expand_var,
                command=lambda v=expand_var, k=law_group_key, r=row_num: self.toggle_law_group(v, k, r)
            )
            expand_check.grid(row=0, column=0, sticky='w', padx=5, pady=2)

            # 创建法律组详情框架（初始隐藏）
            group_detail_frame = ttk.Frame(law_scrollable_frame)
            group_detail_frame.grid(row=row_num + 1, column=0, sticky='we', padx=15, pady=2)
            group_detail_frame.columnconfigure(1, weight=1)
            group_detail_frame.grid_remove()  # 初始隐藏

            # 存储该法律组的所有单选按钮
            law_widgets = {}

            # 遍历该法律组的所有法律
            law_row = 0
            for law_key, law_name in law_group_data.items():
                # 创建法律标签
                law_label = ttk.Label(group_detail_frame, text=law_name)
                law_label.grid(row=law_row, column=0, sticky='w', padx=5, pady=2)

                # 创建单选按钮框架
                radio_frame = ttk.Frame(group_detail_frame)
                radio_frame.grid(row=law_row, column=1, sticky='we', padx=5, pady=2)

                # 为每个法律创建单选按钮组
                law_var = tk.StringVar(value="无")

                # 创建带表情符号的单选按钮
                for i, (text, value) in enumerate(self.evaluate_options):
                    radio = ttk.Radiobutton(
                        radio_frame,
                        text=text,
                        variable=law_var,
                        value=value
                    )
                    radio.grid(row=0, column=i, padx=2, sticky='w')

                # 存储单选按钮变量
                law_widgets[law_key] = law_var
                law_row += 1

            # 存储该法律组的所有信息
            self.law_group_widgets[law_group_key] = {
                'widgets': law_widgets,
                'expand_var': expand_var,
                'detail_frame': group_detail_frame,
                'main_frame': group_main_frame
            }

            row_num += 2  # 每个法律组占用两行（标题行和内容行）

        # 输出设置和按钮
        bottom_frame = ttk.Frame(tab)
        bottom_frame.grid(row=2, column=0, sticky='we', padx=5, pady=5)
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.columnconfigure(1, weight=1)

        # 输出设置
        output_frame = ttk.LabelFrame(bottom_frame, text="输出设置", padding=10)
        output_frame.grid(row=0, column=0, sticky='we', padx=5, pady=5)
        output_frame.columnconfigure(1, weight=1)

        ttk.Label(output_frame, text="生成意识形态文件名:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.output_ideology_file = ttk.Entry(output_frame)
        self.output_ideology_file.insert(0, "demo_ideologies")
        self.output_ideology_file.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(output_frame, text="生成意识形态本地化文件名:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.output_ideology_localization = ttk.Entry(output_frame)
        self.output_ideology_localization.insert(0, "demo_ideologies_localization")
        self.output_ideology_localization.grid(row=1, column=1, sticky='we', padx=5, pady=2)

        # 按钮框架
        button_frame = ttk.Frame(bottom_frame)
        button_frame.grid(row=0, column=1, sticky='we', padx=5, pady=5)

        # 创建按钮
        self.create_ideology_btn = ttk.Button(button_frame, text="创建意识形态",
                                              command=self.create_ideology_reconstructed)
        self.create_ideology_btn.pack(side='left', padx=5, fill='x', expand=True)

        # 重置按钮
        self.reset_ideology_btn = ttk.Button(button_frame, text="重置所有评价", command=self.reset_all_law_evaluations)
        self.reset_ideology_btn.pack(side='left', padx=5, fill='x', expand=True)

        # 展开所有按钮
        self.expand_all_btn = ttk.Button(button_frame, text="展开所有", command=self.expand_all_law_groups)
        self.expand_all_btn.pack(side='left', padx=5, fill='x', expand=True)

        # 折叠所有按钮
        self.collapse_all_btn = ttk.Button(button_frame, text="折叠所有", command=self.collapse_all_law_groups)
        self.collapse_all_btn.pack(side='left', padx=5, fill='x', expand=True)

        # ... [后面的代码保持不变] ...

    def setup_excel_batch_tab(self):
        """设置Excel批量创建标签页 - 优化布局"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Excel批量创建")

        # 使用网格布局
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        # 顶部设置框架
        top_frame = ttk.Frame(tab)
        top_frame.grid(row=0, column=0, sticky='we', padx=5, pady=5)
        top_frame.columnconfigure(1, weight=1)

        # Excel文件选择
        excel_frame = ttk.LabelFrame(top_frame, text="Excel/CSV文件设置", padding=10)
        excel_frame.grid(row=0, column=0, columnspan=2, sticky='we', padx=5, pady=5)
        excel_frame.columnconfigure(1, weight=1)

        ttk.Label(excel_frame, text="Excel/CSV文件路径:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.excel_file_input = ttk.Entry(excel_frame)
        self.excel_file_input.grid(row=0, column=1, sticky='we', padx=5, pady=5)
        self.excel_file_browse = ttk.Button(excel_frame, text="浏览", command=self.browse_excel_file)
        self.excel_file_browse.grid(row=0, column=2, padx=5, pady=5)

        # 设置框架 - 两列布局
        settings_frame = ttk.LabelFrame(top_frame, text="生成设置", padding=10)
        settings_frame.grid(row=1, column=0, sticky='we', padx=5, pady=5)
        settings_frame.columnconfigure(1, weight=1)

        ttk.Label(settings_frame, text="起始编号:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.start_number_var = tk.StringVar(value="1")
        self.start_number_entry = ttk.Entry(settings_frame, textvariable=self.start_number_var, width=10)
        self.start_number_entry.grid(row=0, column=1, sticky='w', padx=5, pady=5)
        ttk.Label(settings_frame, text="(从该编号开始生成所有后续角色)").grid(row=0, column=2, sticky='w', padx=5,
                                                                              pady=5)

        # 肖像设置
        portrait_frame = ttk.LabelFrame(top_frame, text="角色肖像设置", padding=10)
        portrait_frame.grid(row=1, column=1, sticky='we', padx=5, pady=5)
        portrait_frame.columnconfigure(1, weight=1)

        ttk.Label(portrait_frame, text="肖像设定:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.batch_portrait_setting = ttk.Combobox(portrait_frame,
                                                   values=["", "TOT", "自定义"],
                                                   state="readonly")
        self.batch_portrait_setting.set("")  # 默认不启用
        self.batch_portrait_setting.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(portrait_frame, text="肖像标签:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.batch_portrait_label = ttk.Entry(portrait_frame)
        self.batch_portrait_label.grid(row=1, column=1, sticky='we', padx=5, pady=2)
        ttk.Label(portrait_frame, text="(留空则使用英文姓氏+英文名字)").grid(row=1, column=2, sticky='w', padx=5, pady=2)

        # 输出设置
        output_frame = ttk.LabelFrame(top_frame, text="输出设置", padding=10)
        output_frame.grid(row=2, column=0, columnspan=2, sticky='we', padx=5, pady=5)
        output_frame.columnconfigure(1, weight=1)

        ttk.Label(output_frame, text="生成角色文件名:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.excel_output_character_file = ttk.Entry(output_frame)
        self.excel_output_character_file.insert(0, "demo_characters")
        self.excel_output_character_file.grid(row=0, column=1, sticky='we', padx=5, pady=2)

        ttk.Label(output_frame, text="生成角色本地化文件名:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.excel_output_character_localization = ttk.Entry(output_frame)
        self.excel_output_character_localization.insert(0, "demo_characters_localization")
        self.excel_output_character_localization.grid(row=1, column=1, sticky='we', padx=5, pady=2)

        # 预览区域
        preview_frame = ttk.LabelFrame(tab, text="角色预览", padding=10)
        preview_frame.grid(row=1, column=0, sticky='nsew', padx=5, pady=5)
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)

        # 创建Treeview来显示Excel数据 - 更新列定义，添加特质列
        columns = ("编号", "中文姓氏", "中文名字", "英文姓氏", "英文名字", "性别", "利益集团", "职责", "意识形态", "宗教", "文化", "特质")
        self.excel_tree = ttk.Treeview(preview_frame, columns=columns, show="headings", height=15)

        # 设置列标题
        for col in columns:
            self.excel_tree.heading(col, text=col)
            if col == "特质":
                self.excel_tree.column(col, width=150)  # 特质列宽一些
            else:
                self.excel_tree.column(col, width=80)  # 调整列宽以适应更多列

        # 添加滚动条
        tree_scrollbar = ttk.Scrollbar(preview_frame, orient="vertical", command=self.excel_tree.yview)
        self.excel_tree.configure(yscrollcommand=tree_scrollbar.set)

        # 添加水平滚动条
        tree_hscrollbar = ttk.Scrollbar(preview_frame, orient="horizontal", command=self.excel_tree.xview)
        self.excel_tree.configure(xscrollcommand=tree_hscrollbar.set)

        self.excel_tree.grid(row=0, column=0, sticky='nsew')
        tree_scrollbar.grid(row=0, column=1, sticky='ns')
        tree_hscrollbar.grid(row=1, column=0, sticky='we')

        # 为Treeview添加鼠标滚轮支持
        def _on_tree_mousewheel(event):
            self.excel_tree.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.excel_tree.bind("<MouseWheel>", _on_tree_mousewheel)

        # 按钮框架
        button_frame = ttk.Frame(tab)
        button_frame.grid(row=2, column=0, sticky='we', padx=5, pady=10)
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)

        self.load_excel_btn = ttk.Button(button_frame, text="加载Excel/CSV数据", command=self.load_excel_data)
        self.load_excel_btn.grid(row=0, column=0, padx=5, pady=5, sticky='e')

        self.create_batch_btn = ttk.Button(button_frame, text="批量创建角色", command=self.create_batch_characters)
        self.create_batch_btn.grid(row=0, column=1, padx=5, pady=5, sticky='w')

    def browse_game_file(self):
        """浏览游戏文件路径"""
        directory = filedialog.askdirectory(title="选择游戏文件路径")
        if directory:
            self.game_file_input.delete(0, tk.END)
            self.game_file_input.insert(0, directory)

    def browse_mod_file(self):
        """浏览MOD文件路径"""
        directory = filedialog.askdirectory(title="选择MOD文件路径")
        if directory:
            self.mod_file_input.delete(0, tk.END)
            self.mod_file_input.insert(0, directory)

    def browse_excel_file(self):
        """浏览Excel/CSV文件路径"""
        filename = filedialog.askopenfilename(
            title="选择Excel/CSV文件",
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.excel_file_input.delete(0, tk.END)
            self.excel_file_input.insert(0, filename)

    def confirm_path(self):
        """确认路径设置"""
        game_file = self.game_file_input.get()
        mod_file = self.mod_file_input.get()

        if not os.path.exists(game_file):
            messagebox.showerror("错误", "游戏文件路径有误")
            return

        if not os.path.exists(mod_file):
            messagebox.showerror("错误", "MOD文件路径有误")
            return

        self.GameFile = game_file
        self.ModFile = mod_file
        self.language = self.language_var.get()

        # 保存配置
        data = {
            "GameFile": self.GameFile,
            "ModFile": self.ModFile,
            "language": self.language
        }

        try:
            with open('json/var.json', 'w') as file:
                json.dump(data, file)
            messagebox.showinfo("成功", "路径确认成功！")
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")

    def load_data(self):
        """载入数据"""
        try:
            chineseData = loadChineseFile(self.ModFile, self.language)
            with open('json/Mod.json', 'r', encoding='utf-8-sig') as f:
                self.data_dict = json.load(f)

            # 更新意识形态列表
            self.character_ideology['values'] = list(self.data_dict["ideology"].values())

            messagebox.showinfo("成功", "数据载入成功！")
        except Exception as e:
            messagebox.showerror("错误", f"载入数据失败: {str(e)}")

    def create_character(self):
        """创建角色"""
        try:
            # 收集角色数据
            status_list = []
            if self.ig_leader.get():
                status_list.append("利益集团领袖")
            if self.general.get():
                status_list.append("陆军将领")
            if self.admiral.get():
                status_list.append("海军将领")
            if self.monarch.get():
                status_list.append("君主")
            if self.heir.get():
                status_list.append("继承人")
            if self.agitator.get():
                status_list.append("鼓动者")
            if self.executive.get():
                status_list.append("企业家")

            # 处理肖像设定
            portrait_setting = self.portrait_setting.get() or ""
            portrait_label = self.portrait_label.get() or ""

            # 如果选择TOT，使用TOT；如果选择自定义且输入了内容，使用输入的内容
            if portrait_setting == "自定义" and portrait_label:
                portrait_setting = portrait_label
            elif portrait_setting == "TOT":
                portrait_setting = "TOT"
            else:
                portrait_setting = ""

            # 收集特质
            traits = [trait.get() or "无" for trait in self.character_traits]

            # 构建参数列表
            char_list = [
                portrait_setting,  # 肖像设定
                portrait_label,  # 肖像标签
                self.character_first_name.get() or "",
                self.character_last_name.get() or "",
                self.character_gender.get() or "女",
                status_list,
                self.character_ideology.get() or "",
                self.character_interest_group.get() or "",
                self.character_religion.get() or "",
                self.character_culture.get() or "",
                traits[0], traits[1], traits[2], traits[3], traits[4],
                traits[5], traits[6], traits[7], traits[8], traits[9],
                self.character_chinese_first_name.get() or "",
                self.character_chinese_last_name.get() or "",
                self.output_character_file.get() or "demo_characters",
                self.output_character_localization.get() or "demo_characters_localization"
            ]

            # 调用创建函数
            createCharacter(char_list, self.data_dict, self.ModFile, self.language,
                            self.character_last_name.get() or "default",  # 英文姓氏
                            self.character_first_name.get() or "")  # 英文名字

            messagebox.showinfo("成功", "角色创建成功！")
        except Exception as e:
            messagebox.showerror("错误", f"创建角色失败: {str(e)}")

    def reset_all_law_evaluations(self):
        """重置所有法律评价为默认值"""
        if messagebox.askyesno("确认", "确定要重置所有法律评价为'无'吗？"):
            for law_group_key, group_info in self.law_group_widgets.items():
                if 'widgets' in group_info:
                    for law_var in group_info['widgets'].values():
                        # 确保 law_var 是 StringVar 对象
                        if hasattr(law_var, 'set'):
                            law_var.set("无")
                        else:
                            print(f"警告: 控件 {law_var} 没有 set 方法")

    def toggle_law_group(self, expand_var, law_group_key, row_num):
        """切换法律组的展开/折叠状态"""
        if law_group_key not in self.law_group_widgets:
            return

        group_info = self.law_group_widgets[law_group_key]

        if expand_var.get():
            # 展开法律组
            group_info['detail_frame'].grid()
        else:
            # 折叠法律组，并重置所有评价为"无"
            group_info['detail_frame'].grid_remove()
            if 'widgets' in group_info:
                for law_var in group_info['widgets'].values():
                    if hasattr(law_var, 'set'):
                        law_var.set("无")

    def expand_all_law_groups(self):
        """展开所有法律组"""
        for law_group_key, group_info in self.law_group_widgets.items():
            if 'expand_var' in group_info and hasattr(group_info['expand_var'], 'set'):
                group_info['expand_var'].set(True)
            if 'detail_frame' in group_info:
                group_info['detail_frame'].grid()

    def collapse_all_law_groups(self):
        """折叠所有法律组"""
        for law_group_key, group_info in self.law_group_widgets.items():
            if 'expand_var' in group_info and hasattr(group_info['expand_var'], 'set'):
                group_info['expand_var'].set(False)
            if 'detail_frame' in group_info:
                group_info['detail_frame'].grid_remove()
            # 重置所有评价为"无"
            if 'widgets' in group_info:
                for law_var in group_info['widgets'].values():
                    if hasattr(law_var, 'set'):
                        law_var.set("无")

    def create_ideology_reconstructed(self):
        """创建意识形态（重构版）"""
        try:
            # 验证必填字段
            if not self.ideology_code.get().strip():
                messagebox.showwarning("警告", "请输入意识形态代码")
                return

            if not self.ideology_chinese.get().strip():
                messagebox.showwarning("警告", "请输入意识形态名称")
                return

            # 收集所有法律评价
            law_evaluate_list = []
            has_evaluations = False

            for law_group_key, group_info in self.law_group_widgets.items():
                law_group_name = self.data_dict["lawGroup"][law_group_key]

                # 确保 group_info 包含 widgets
                if 'widgets' not in group_info:
                    continue

                for law_key, law_var in group_info['widgets'].items():
                    # 获取单选按钮的值
                    evaluate_value = law_var.get()
                    if evaluate_value != "无":
                        has_evaluations = True
                        law_name = self.data_dict[law_group_key][law_key]

                        # 构建法律评价字符串
                        law_evaluate = f"{law_group_name}:{law_name}:{evaluate_value}"
                        law_evaluate_list.append(law_evaluate)

            if not has_evaluations:
                messagebox.showwarning("警告", "请至少为一条法律设置评价")
                return

            ideo_list = [
                self.ideology_code.get().strip(),
                self.ideology_type.get(),
                self.ideology_chinese.get().strip(),
                self.ideology_desc.get("1.0", tk.END).strip()
            ]

            file_name = self.output_ideology_file.get()
            localization_name = self.output_ideology_localization.get()

            createIdeology(ideo_list, law_evaluate_list, self.data_dict, self.ModFile, self.language, file_name,
                           localization_name)

            messagebox.showinfo("成功", "意识形态创建成功！")

            # 清空表单
            self.ideology_code.delete(0, tk.END)
            self.ideology_chinese.delete(0, tk.END)
            self.ideology_desc.delete("1.0", tk.END)
            self.reset_all_law_evaluations()
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"创建意识形态错误: {str(e)}")
            messagebox.showerror("创建意识形态错误", f"创建意识形态失败:\n{str(e)}")
            return

    def load_excel_data(self):
        """加载Excel/CSV数据到预览表格"""
        excel_file = self.excel_file_input.get()
        if not excel_file:
            messagebox.showwarning("警告", "请先选择Excel/CSV文件")
            return

        try:
            import pandas as pd

            # 根据文件扩展名选择读取方式
            if excel_file.endswith('.csv'):
                # 修复CSV读取：处理BOM字符和多余列
                try:
                    # 读取CSV文件，处理BOM字符
                    df = pd.read_csv(excel_file, encoding='utf-8-sig')

                    # 删除全为空值的列
                    df = df.dropna(axis=1, how='all')

                    # 删除全为空值的行
                    df = df.dropna(how='all')

                    # 确保列名正确（去除BOM影响）
                    df.columns = df.columns.str.replace('\ufeff', '')

                    print(f"CSV列名: {list(df.columns)}")
                    print(f"CSV数据形状: {df.shape}")

                except Exception as e:
                    error_details = traceback.format_exc()
                    print(f"读取CSV文件失败: {str(e)}")
                    messagebox.showerror("读取CSV错误", f"读取CSV文件失败:\n{str(e)}")
                    return
            else:
                # Excel文件读取 - 使用更健壮的方法
                try:
                    # 方法1: 尝试使用openpyxl
                    df = pd.read_excel(excel_file, engine='openpyxl')
                except Exception as e1:
                    try:
                        # 方法2: 尝试使用xlrd
                        df = pd.read_excel(excel_file, engine='xlrd')
                    except Exception as e2:
                        try:
                            # 方法3: 不使用指定引擎
                            df = pd.read_excel(excel_file)
                        except Exception as e3:
                            error_details = traceback.format_exc()
                            print(f"所有Excel读取方法都失败: {e1}, {e2}, {e3}")
                            messagebox.showerror("读取Excel错误",
                                                 f"读取Excel文件失败:\nOpenpyxl: {e1}\nXlrd: {e2}\n默认: {e3}")
                            return

            # 清空现有数据
            for item in self.excel_tree.get_children():
                self.excel_tree.delete(item)

            # 定义需要的列
            required_columns = ["编号", "中文姓氏", "中文名字", "英文姓氏", "英文名字", "性别",
                                "利益集团", "职责", "意识形态", "宗教", "文化", "特质"]

            # 检查DataFrame中实际存在的列
            actual_columns = list(df.columns)
            print(f"实际列名: {actual_columns}")

            # 创建映射，处理可能的列名差异
            column_mapping = {}
            for req_col in required_columns:
                for actual_col in actual_columns:
                    if req_col in actual_col or actual_col in req_col:
                        column_mapping[req_col] = actual_col
                        break
                if req_col not in column_mapping:
                    column_mapping[req_col] = req_col  # 如果找不到，使用原列名

            # 重命名列
            df = df.rename(columns={v: k for k, v in column_mapping.items() if k != v})

            # 确保所有需要的列都存在，如果不存在则创建空列
            for col in required_columns:
                if col not in df.columns:
                    df[col] = None

            # 只保留需要的列
            df = df[required_columns]

            # 填充NaN值为"null"
            df = df.fillna('null')

            # 设置Treeview列
            self.excel_tree['columns'] = required_columns

            # 设置列标题和宽度
            for col in required_columns:
                self.excel_tree.heading(col, text=col)
                if col == "特质":
                    self.excel_tree.column(col, width=150)
                else:
                    self.excel_tree.column(col, width=80)

            # 填充数据到Treeview
            valid_rows = 0
            for index, row in df.iterrows():
                # 检查是否为空行
                if (row['编号'] == 'null' and row['中文姓氏'] == 'null' and
                        row['中文名字'] == 'null' and row['英文姓氏'] == 'null'):
                    continue

                values = tuple(row[col] for col in required_columns)
                self.excel_tree.insert("", "end", values=values)
                valid_rows += 1

            print(f"成功加载 {valid_rows} 行有效数据")
            messagebox.showinfo("成功", f"成功加载 {valid_rows} 个角色数据")

            # 显示前几行数据用于调试
            print("前5行数据:")
            print(df.head())

        except Exception as e:
            error_details = traceback.format_exc()
            print(f"加载文件失败: {str(e)}")
            print(f"详细错误: {error_details}")
            messagebox.showerror("错误", f"加载文件失败: {str(e)}")

    def create_batch_characters(self):
        """批量创建角色"""
        excel_file = self.excel_file_input.get()
        if not excel_file:
            messagebox.showwarning("警告", "请先选择Excel/CSV文件")
            return

        try:
            start_number = int(self.start_number_var.get())
            import pandas as pd

            # 根据文件扩展名选择读取方式
            if excel_file.endswith('.csv'):
                # 修复CSV读取
                df = pd.read_csv(excel_file, encoding='utf-8-sig')
                # 删除空列和空行
                df = df.dropna(axis=1, how='all')
                df = df.dropna(how='all')
                # 处理BOM
                df.columns = df.columns.str.replace('\ufeff', '')
            else:
                # Excel文件读取
                try:
                    df = pd.read_excel(excel_file, engine='openpyxl')
                except:
                    try:
                        df = pd.read_excel(excel_file, engine='xlrd')
                    except:
                        df = pd.read_excel(excel_file)

            # 过滤出从起始编号开始的所有角色，并去除空行
            # 确保编号列是数值类型
            df['编号'] = pd.to_numeric(df['编号'], errors='coerce')
            filtered_df = df[(df['编号'] >= start_number) & (~pd.isna(df['编号'])) & (~pd.isna(df['中文姓氏']))]

            if len(filtered_df) == 0:
                messagebox.showwarning("警告", f"没有找到编号 ≥ {start_number} 的角色")
                return

            # 获取批量肖像设置
            portrait_setting = self.batch_portrait_setting.get()
            portrait_label = self.batch_portrait_label.get()

            # 如果选择自定义且输入了内容，使用输入的内容
            if portrait_setting == "自定义" and portrait_label:
                portrait_setting = portrait_label
            elif portrait_setting == "TOT":
                portrait_setting = "TOT"
            else:
                portrait_setting = ""

            # 修复：使用前缀来生成默认输出文件名
            if portrait_setting:
                # 如果设置了前缀，使用前缀作为文件名
                character_file = f"{portrait_setting}_characters"
                localization_file = f"{portrait_setting}_characters_localization"
            else:
                # 如果没有设置前缀，使用默认文件名
                character_file = self.excel_output_character_file.get()
                localization_file = self.excel_output_character_localization.get()

            created_count = 0

            # 在批量创建开始前，先清空或创建本地化文件（确保以l_simp_chinese:开头）
            if portrait_setting != "TOT":  # 非TOT模式使用yml文件
                localization_dir = self.ModFile + r'\localization' + f'\\{self.language}'
                if not os.path.exists(localization_dir):
                    os.makedirs(localization_dir, exist_ok=True)

                file_extension = "_l_" + self.language + ".yml"
                localization_file_path = os.path.join(localization_dir, localization_file + file_extension)

                # 创建文件并确保以l_simp_chinese:开头
                if not os.path.exists(localization_file_path):
                    with open(localization_file_path, 'w', encoding='utf-8-sig') as file:
                        file.write('l_simp_chinese:\n')
                else:
                    # 如果文件已存在，确保内容以l_simp_chinese:开头
                    with open(localization_file_path, 'r', encoding='utf-8-sig') as file:
                        content = file.read()

                    if not content.strip().startswith('l_simp_chinese:'):
                        content = 'l_simp_chinese:' + content

                    with open(localization_file_path, 'w', encoding='utf-8-sig') as file:
                        file.write(content)

            for index, row in filtered_df.iterrows():
                try:
                    # 处理空值
                    row = row.fillna('')

                    # 处理职责字段 - 用中文逗号分隔
                    status_list = []
                    duties = str(row.get('职责', '')).strip()
                    if duties and duties != 'nan' and duties != '':
                        duty_list = [duty.strip() for duty in duties.split('，')]  # 中文逗号
                        for duty in duty_list:
                            if duty and duty in ["君主", "继承人", "鼓动者", "陆军将领", "海军将领", "利益集团领袖",
                                                 "企业家"]:
                                status_list.append(duty)

                    # 处理特质字段 - 用中文逗号分隔
                    traits_str = str(row.get('特质', '')).strip()
                    traits_list = []
                    if traits_str and traits_str != 'nan' and traits_str != '':
                        # 分割特质并去除空白
                        raw_traits = [trait.strip() for trait in traits_str.split('，')]  # 中文逗号
                        # 过滤掉空字符串
                        traits_list = [trait for trait in raw_traits if trait]

                    # 确保特质列表有10个元素，不足的用"无"填充
                    while len(traits_list) < 10:
                        traits_list.append("无")

                    # 构建参数列表（与单个创建函数的参数顺序保持一致）
                    char_list = [
                        portrait_setting,  # 使用批量设置的肖像设定
                        portrait_label if portrait_label else str(row.get('英文姓氏', '')+('_')+row.get('英文名字','')),  # 使用批量设置的肖像标签，如果为空则使用英文姓氏
                        str(row.get('英文名字', '')),
                        str(row.get('英文姓氏', '')),
                        str(row.get('性别', '女')),
                        status_list,
                        str(row.get('意识形态', '')),  # 意识形态
                        str(row.get('利益集团', '')),  # 利益集团
                        str(row.get('宗教', '')),  # 宗教
                        str(row.get('文化', '')),  # 文化
                        *traits_list,  # 展开10个特质
                        str(row.get('中文姓氏', '')),
                        str(row.get('中文名字', '')),
                        character_file,  # 使用基于前缀的文件名
                        localization_file  # 使用基于前缀的文件名
                    ]
                    # 调用创建函数
                    createCharacter(char_list, self.data_dict, self.ModFile, self.language,
                                    str(row.get('英文姓氏', '')),  # 英文姓氏
                                    str(row.get('英文名字', '')))  # 英文名字

                    created_count += 1

                except Exception as e:
                    messagebox.showwarning("警告",
                                           f"创建角色 {row.get('中文姓氏', '')}{row.get('中文名字', '')} 失败: {str(e)}")
                    continue

            messagebox.showinfo("成功", f"成功创建 {created_count} 个角色")

        except Exception as e:
            messagebox.showerror("错误", f"批量创建角色失败: {str(e)}")


def main():
    root = tk.Tk()
    app = Victoria3ModTool(root)
    root.mainloop()


if __name__ == "__main__":
    main()