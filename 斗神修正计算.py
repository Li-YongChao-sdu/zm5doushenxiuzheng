import tkinter as tk
from tkinter import scrolledtext, ttk
from decimal import Decimal, getcontext
getcontext().prec = 30  # 30位超高精度
from decimal import Decimal, getcontext, ROUND_HALF_UP  # 只加 , ROUND_HALF_UP
    # ====================== 固定说明函数（放最顶部！） ======================
def get_fixed_note_lines():
    return [
        "",
        "=" * 250,
        "【地图说明】",
        "1.旧地图无任何额外效果",
        "2.灵荷境（水图）额外增加50%蓝量，20%韧性以及25%回蓝；每次花香四溢增加10%，15%，20%，20%，50%攻击，持续到本局结束",
        "3.焚天境（火图）每次熔岩喷射的火柱，站在火柱中每隔0.2秒增加一层焚天层数，每一层焚天层数掉血0.1%的最大血量（n层掉n/10%)，本次层数清空后再次从0层焚天计数",

        "【工具说明】",
        "0. 1v1生命系数=14.4+0.072*等级（等级修正到对方等级，即使高战一方等级低）；1v1回血系数=5（固定值）；2v2生命系数=19.2+0.096*等级",
        "1. 等级属性小数已校准：范围 (-0.5, 0.5]，具体等级公式可以从数据QQ群中获取",
        "2.削弱系数区间：0.9 ~ 1.0；也就是说：低战力最多可修正到高战力玩家的90%，最低可修正到高战力玩家的81%（尤其是七维修）",
        "3.属性权重计算：单条属性所含战力/面板属性战力=该属性的权重[注意，面板属性战力≠面板战力，因为有版本系数的存在]。用W表示权重，eg：W生命就是生命的权重、W攻击就是攻击的权重"	,
        "4.削弱有下限，四个最小权重和为6.4935%时达到下限，此时削弱系数为90%，继续降低权重值和，削弱系数不在下降",
        "5.(仅适用于2V2)：2V2中，削弱系数受前置位的影响。位置顺序为左上>左下>右上>右下。 削弱系数=min(前置位削弱系数，自身削弱系数）;例如左上位置为削弱系数为90%的七维修，你在右上，你是五维修，削弱系数为100%，则实战中，取用前置位的90%的削弱系数（打22一定要控好站位！！！）",
        "=" * 250,
        ""
    ]
# ========== 固定系数 ==========
FIX_CAP = 0.9
THEORY_CAP = 0.9
BASE_PERCENT = 0.15625
BASE_NUM = 15.625

# ID1：属性上限
ID1 = {
    "生命": 1, "攻击": 10, "回血": 180, "命中": 5, "暴击": 5,
    "幸运": 5, "魔法": 2, "防御": 50, "回魔": 360, "闪避": 5, "韧性": 5, "守护": 5
}

# ID3：战力占比 / W4 / 削弱
ID3 = {
    "生命": 1, "攻击": 12, "回血": 180, "命中": 4, "暴击": 6,
    "幸运": 6, "魔法": 2, "防御": 40, "回魔": 360, "闪避": 6, "韧性": 4, "守护": 4
}

# ID31：敌方上限专用
ID31 = {
    "生命": 1.05, "攻击": 1.0, "回血": 1.0, "命中": 1.4,
    "暴击": 1.0, "幸运": 1.0, "魔法": 1.2, "防御": 1.0,
    "回魔": 1.0, "闪避": 1.0, "韧性": 1.1, "守护": 1.0
}

# 角色成长
ROLE_GROWTH = {
    "孙悟空": {"生命": (275, 55), "魔法": (100, 20), "攻击": (26, 5.25), "防御": (5, 1.05)},
    "唐僧": {"生命": (163, 32.5), "魔法": (169, 33.75), "攻击": (30, 6), "防御": (4, 0.7)},
    "龙女": {"生命": (238, 47.5), "魔法": (119, 23.75), "攻击": (29, 5.75), "防御": (5, 0.9)},
    "二郎神": {"生命": (263, 52.5), "魔法": (106, 21.25), "攻击": (27, 5.35), "防御": (5, 1.02)},
    "猪": {"生命": (263, 52.5), "魔法": (106, 21.25), "攻击": (27, 5.35), "防御": (5, 1.02)},
    "沙僧": {"生命": (218, 43.5), "魔法": (150, 30), "攻击": (24, 4.875), "防御": (5, 0.95)},
    "白龙": {"生命": (238, 47.5), "魔法": (131, 26.25), "攻击": (25, 5), "防御": (5, 1)},
    "九尾狐": {"生命": (225, 45), "魔法": (138, 27.5), "攻击": (26, 5.25), "防御": (5, 0.925)}
}

ROLE_IDX = {
    "孙悟空": {"生命":1.47,"魔法":1.226,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "唐僧": {"生命":1.217,"魔法":1.478,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "龙女": {"生命":1.41,"魔法":1.287,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "二郎神": {"生命":1.487,"魔法":1.209,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "猪": {"生命":1.507,"魔法":1.189,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "沙僧": {"生命":1.32,"魔法":1.376,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "白龙": {"生命":1.32,"魔法":1.376,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155},
    "九尾狐": {"生命":1.3,"魔法":1.304,"攻击":1.798,"防御":1.155,"回血":1.05,"回魔":1.05,"命中":1.155,"暴击":1.155,"幸运":1.155,"闪避":1.155,"韧性":1.155,"守护":1.155}
}

ATTR_LIST = ["生命", "攻击", "回血", "命中", "暴击", "幸运",
             "魔法", "防御", "回魔", "闪避", "韧性", "守护"]

# 等宽补位函数（保证表格对齐）
def get_str_width(s):
    width = 0
    for c in str(s):
        if '\u4e00' <= c <= '\u9fff':
            width += 2
        else:
            width += 1
    return width

def pad_str(s, target_width):
    current_width = get_str_width(s)
    pad = max(0, target_width - current_width)
    return str(s) + " " * pad

# 补全属性小数部分（己方/敌方通用）
def complete_attr_decimal(role, level, raw_attr):
    complete_attr = []
    for i, attr_name in enumerate(ATTR_LIST):
        raw_val = raw_attr[i]
        # 生命/魔法/攻击/防御 需要补成长小数
        if attr_name in ["生命", "魔法", "攻击", "防御"]:
            grow_data = ROLE_GROWTH[role][attr_name]
            base = grow_data[0]
            grow = grow_data[1] if len(grow_data) > 1 else 0
            full_val = base + grow * (level - 1)
            decimal_part = full_val - float(Decimal(str(full_val)).to_integral_value(rounding=ROUND_HALF_UP))
            complete_val = raw_val + decimal_part
        else:
            complete_val = raw_val
        complete_attr.append(complete_val)
    return complete_attr

# 己方核心计算（ID3计算战力占比/W4）
def calculate_self(role, level, power, raw_attr):
    # 补全己方属性小数
    real_vals = complete_attr_decimal(role, level, raw_attr)
    
    # 计算属性上限、比例、溢出
    idx_data = ROLE_IDX[role]
    limits, ratios, overflows, reachs = [], [], [], []
    for i, attr in enumerate(ATTR_LIST):
        id1_val = ID1[attr]
        idx_val = idx_data[attr]
        real_val = real_vals[i]
        
        if power > 0 and id1_val > 0:
            limit = (power * idx_val) / (12 * FIX_CAP * id1_val)
        else:
            limit = 0
        
        ratio = (real_val / limit) * 100 if limit > 0 else 0
        overflow = real_val - limit
        reach = "是" if real_val >= limit else "否"
        
        limits.append(limit)
        ratios.append(ratio)
        overflows.append(overflow)
        reachs.append(reach)

    # 用ID3计算战力占比/W4
    # 用ID3计算战力占比/W4（全程高精度）
    attr_power = [Decimal(str(real_vals[i])) * Decimal(str(ID3[attr])) for i, attr in enumerate(ATTR_LIST)]
    total_power = sum(attr_power) if sum(attr_power) > 0 else Decimal(1)
    power_ratio = [ap / total_power for ap in attr_power]
        
    # 计算W4（最小4项占比之和，高精度）
    sorted_power_ratio = sorted(power_ratio)
    w4_d = sum(sorted_power_ratio[:4])
    w4 = float(w4_d)  # 对外暴露的还是float，但内部计算用Decimal
        # 削弱系数（高精度无近似）
  # --------------- 最终完美版 直接复制替换 ---------------
    if w4 < 0 or w4 >= BASE_PERCENT:
        weaken = 1.0
    else:
        if w4==0 :
            weaken=0.9
        else:
            # 高精度计算，和Excel完全一致
            w4d = Decimal(str(w4))
            base = Decimal("0.15625")
            num = base - w4d
            den = Decimal("14.0625") * w4d
            weaken = float(Decimal("1.0") - (num / den))
            weaken = max(0.9, min(1.0, weaken))
    # 标记最小4项
    min4_indices = []
    temp_ratio = power_ratio.copy()
    for _ in range(4):
        if not temp_ratio:
            break
        min_val = min(temp_ratio)
        idx = temp_ratio.index(min_val)
        min4_indices.append(idx)
        temp_ratio[idx] = float('inf')

    return {
        "real_vals": real_vals,
        "limits": limits,
        "ratios": ratios,
        "overflows": overflows,
        "reachs": reachs,
        "power_ratio": power_ratio,
        "min4_indices": min4_indices,
        "w4": w4,
        "weaken": weaken,
        "total_power": total_power
    	}

# 修正后理论值计算
def calc_theory(self_data, self_pow, enemy_pow):
    theory_vals = []
    for i in range(len(ATTR_LIST)):
        min_val = min(self_data["limits"][i], self_data["real_vals"][i])
        if self_pow > 0:
            final_theory = min_val * enemy_pow * THEORY_CAP * self_data["weaken"] / self_pow
        else:
            final_theory = 0.0
        theory_vals.append(final_theory)
    return theory_vals

# 主界面类
class AttrLimitCalc:
    def __init__(self, root):
        self.root = root
        self.root.title("斗神修正属性计算器｜终极版（创作者：李西城，张小猫的哥，豆包)|造梦西游5数据交流QQ群：981458766")
        self.root.geometry("3000x1000")
        self.root.resizable(True, True)

        # 初始化控件
        self.self_role_cb = None
        self.self_level_entry = None
        self.self_power_entry = None
        self.self_attr_inputs = []

        self.enemy_role_cb = None
        self.enemy_level_entry = None
        self.enemy_power_entry = None
        self.enemy_attr_inputs = []
        self.res_text = None

        # 构建界面
        self.build_ui()

    def build_ui(self):
        # 主框架
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧输入区（带滚动）
        left_canvas = tk.Canvas(main_frame, width=320, height=900)
        left_scroll = tk.Scrollbar(main_frame, orient=tk.VERTICAL, command=left_canvas.yview)
        left_scrollable_frame = tk.Frame(left_canvas)
        left_scrollable_frame.bind("<Configure>", lambda e: left_canvas.configure(scrollregion=left_canvas.bbox("all")))
        left_canvas.create_window((0, 0), window=left_scrollable_frame, anchor="nw")
        left_canvas.configure(yscrollcommand=left_scroll.set)
        left_canvas.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_scroll.pack(side=tk.LEFT, fill=tk.Y)

        # 公式说明框
        formula_frame = tk.LabelFrame(left_scrollable_frame, text="【核心公式说明】", 
                                      font=("微软雅黑", 11, "bold"), fg="#800080", padx=8, pady=8)
        formula_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(formula_frame, text="1. 属性上限 = (面板战力 × IDx) ÷ (12 × 90% × ID1)", 
                 font=("微软雅黑", 9), wraplength=280, justify="left").grid(row=0, column=0, sticky="w")
        tk.Label(formula_frame, text="2. 最终属性 = max( min(修正理论值, ID31×敌方完整属性), 自身当前属性 )", 
                 font=("微软雅黑", 9, "bold"), wraplength=280, justify="left", fg="#ff0000").grid(row=1, column=0, sticky="w")
        tk.Label(formula_frame, text="3. 生命最终值 × (14.4+0.072×敌方等级) ｜ 回血最终值 ×5", 
                 font=("微软雅黑", 9), wraplength=280, justify="left", fg="#d93025").grid(row=2, column=0, sticky="w")
        tk.Label(formula_frame, text="◆ 战力占比/W4/削弱 用ID3；ID31仅用于敌方属性计算", 
                 font=("微软雅黑", 8), fg="#2385bb", justify="left").grid(row=3, column=0, sticky="w")

        # 己方面板
        self_frame = tk.LabelFrame(left_scrollable_frame, text="【己方属性】", 
                                   font=("微软雅黑", 12, "bold"), fg="#0066cc", padx=8, pady=8)
        self_frame.pack(fill=tk.X, pady=(0, 15))

        # 己方角色选择
        tk.Label(self_frame, text="角色", font=("微软雅黑", 10)).grid(row=0, column=0, sticky="w", padx=2)
        self.self_role_cb = ttk.Combobox(self_frame, values=list(ROLE_IDX.keys()), width=15, state="readonly")
        self.self_role_cb.grid(row=0, column=1, pady=3)
        self.self_role_cb.current(0)

        # 己方等级
        tk.Label(self_frame, text="等级", font=("微软雅黑", 10)).grid(row=1, column=0, sticky="w", padx=2)
        self.self_level_entry = tk.Entry(self_frame, width=17)
        self.self_level_entry.grid(row=1, column=1, pady=3)

        # 己方战力
        tk.Label(self_frame, text="战力", font=("微软雅黑", 10)).grid(row=2, column=0, sticky="w", padx=2)
        self.self_power_entry = tk.Entry(self_frame, width=17)
        self.self_power_entry.grid(row=2, column=1, pady=3)

        # 己方12维属性
        tk.Label(self_frame, text="12维属性", font=("微软雅黑", 10, "bold")).grid(row=3, column=0, columnspan=2, pady=5)
        for i, name in enumerate(ATTR_LIST):
            r = i + 4
            tk.Label(self_frame, text=name, font=("微软雅黑", 9), width=6).grid(row=r, column=0, sticky="w", padx=2)
            e = tk.Entry(self_frame, width=17)
            e.grid(row=r, column=1, pady=1)
            self.self_attr_inputs.append(e)

        # 敌方面板
        enemy_frame = tk.LabelFrame(left_scrollable_frame, text="【敌方属性】", 
                                    font=("微软雅黑", 12, "bold"), fg="#d93025", padx=8, pady=8)
        enemy_frame.pack(fill=tk.X)

        # 敌方角色选择
        tk.Label(enemy_frame, text="角色", font=("微软雅黑", 10)).grid(row=0, column=0, sticky="w", padx=2)
        self.enemy_role_cb = ttk.Combobox(enemy_frame, values=list(ROLE_IDX.keys()), width=15, state="readonly")
        self.enemy_role_cb.grid(row=0, column=1, pady=3)
        self.enemy_role_cb.current(0)

        # 敌方等级
        tk.Label(enemy_frame, text="等级", font=("微软雅黑", 10)).grid(row=1, column=0, sticky="w", padx=2)
        self.enemy_level_entry = tk.Entry(enemy_frame, width=17)
        self.enemy_level_entry.grid(row=1, column=1, pady=3)

        # 敌方战力
        tk.Label(enemy_frame, text="战力", font=("微软雅黑", 10)).grid(row=2, column=0, sticky="w", padx=2)
        self.enemy_power_entry = tk.Entry(enemy_frame, width=17)
        self.enemy_power_entry.grid(row=2, column=1, pady=3)

        # 敌方12维属性
        tk.Label(enemy_frame, text="12维属性", font=("微软雅黑", 10, "bold")).grid(row=3, column=0, columnspan=2, pady=5)
        for i, name in enumerate(ATTR_LIST):
            r = i + 4
            tk.Label(enemy_frame, text=name, font=("微软雅黑", 9), width=6).grid(row=r, column=0, sticky="w", padx=2)
            e = tk.Entry(enemy_frame, width=17)
            e.grid(row=r, column=1, pady=1)
            self.enemy_attr_inputs.append(e)

        # 按钮区
        btn_frame = tk.Frame(left_scrollable_frame, pady=15)
        btn_frame.pack(fill=tk.X)
        tk.Button(btn_frame, text="开始计算", command=self.calc_only_self,
                  bg="#2385bb", fg="white", width=18).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="清空所有", command=self.clear_all,
                  bg="#888888", width=14).pack(side=tk.LEFT)

        # 右侧结果展示区
        right_frame = tk.Frame(main_frame, padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 结果文本框（带水平滚动）
        self.res_text = scrolledtext.ScrolledText(right_frame, font=("Consolas", 9), wrap=tk.NONE)
        h_scroll = tk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.res_text.xview)
        self.res_text.configure(xscrollcommand=h_scroll.set)
        self.res_text.pack(fill=tk.BOTH, expand=True)
        h_scroll.pack(fill=tk.X)

    # 获取输入值
    def get_input(self):
        try:
            # 己方输入
            s_role = self.self_role_cb.get()
            s_lv = int(self.self_level_entry.get().strip()) if self.self_level_entry.get().strip() else 1
            s_pw = int(self.self_power_entry.get().strip()) if self.self_power_entry.get().strip() else 0
            s_attr = [float(e.get().strip()) if e.get().strip() else 0.0 for e in self.self_attr_inputs]
            
            # 敌方输入
            e_role = self.enemy_role_cb.get()
            e_lv = int(self.enemy_level_entry.get().strip()) if self.enemy_level_entry.get().strip() else 1
            e_pw = int(self.enemy_power_entry.get().strip()) if self.enemy_power_entry.get().strip() else 0
            e_attr = [float(e.get().strip()) if e.get().strip() else 0.0 for e in self.enemy_attr_inputs]
            
            return s_role, s_lv, s_pw, s_attr, e_role, e_lv, e_pw, e_attr
        except Exception as e:
            print(f"输入解析错误: {e}")
            return None

    # 核心计算逻辑
    def calc_only_self(self):
        data = self.get_input()
        if not data:
            self.res_text.delete(1.0, tk.END)
            self.res_text.insert(tk.END, "❌ 输入格式错误！请检查是否为有效数字")
            return
        
        s_role, s_lv, s_pw, s_attr, e_role, e_lv, e_pw, e_attr = data
        
        # 系数
        life_coeff = 14.4 + 0.072 * e_lv
        heal_coeff = 5.0

        # 计算己方完整属性（补小数）
        self_data = calculate_self(s_role, s_lv, s_pw, s_attr)
        # 计算修正理论值
        theory_vals = calc_theory(self_data, s_pw, e_pw)
        # 计算敌方完整属性（补小数）
        enemy_complete_attr = complete_attr_decimal(e_role, e_lv, e_attr)

        # 构建输出内容
        lines = []
        
        # 表格1：核心属性计算（ID3战力占比）
        lines.append("=" * 190)
        lines.append(f"【表格1：核心属性计算（战力占比用ID3）】 己方角色：{s_role} | 等级：{s_lv} | 战力：{s_pw}")
        lines.append("=" * 190)
        header1 = (
            pad_str("属性", 6) + pad_str("ID1", 6) + pad_str("IDx", 8) +
            pad_str("上限", 12) + pad_str("当前值(补小数)", 16) + pad_str("比例(%)", 10) +
            pad_str("溢出", 12) + pad_str("达上限", 8) + pad_str("ID3占比", 12) + pad_str("标记", 6)
        )
        lines.append(header1)
        lines.append("-" * 190)

        idx_data = ROLE_IDX[s_role]
        for i, attr in enumerate(ATTR_LIST):
            mark = "★最小" if i in self_data["min4_indices"] else ""
            line1 = (
                pad_str(attr, 6) +
                pad_str(str(ID1[attr]), 6) +
                pad_str(f"{idx_data[attr]:.3f}", 8) +
                pad_str(f"{self_data['limits'][i]:.2f}", 12) +
                pad_str(f"{self_data['real_vals'][i]:.4f}", 16) +
                pad_str(f"{self_data['ratios'][i]:.1f}", 10) +
                pad_str(f"{self_data['overflows'][i]:.2f}", 12) +
                pad_str(self_data["reachs"][i], 8) +
                pad_str(f"{self_data['power_ratio'][i]:.6f}", 12) +
                pad_str(mark, 6)
            )
            lines.append(line1)

        lines.append("-" * 190)
        lines.append(f"W4（四项最小占比和）：{self_data['w4']:.12f}")
        lines.append(f"最终削弱系数：{self_data['weaken']:.12f}")
        lines.append("")

        # 表格2：最终属性
        lines.append("=" * 250)
        lines.append(f"【表格2：最终属性计算】 敌方角色：{e_role} | 等级：{e_lv} | 生命系数：{life_coeff:.4f} | 回血系数：5.0")
        lines.append("=" * 250)
        header2 = (
            pad_str("属性", 6) + pad_str("己方当前值", 14) +
            pad_str("修正理论值(4位)", 18) + pad_str("ID31系数", 10) +
            pad_str("敌方完整属性(4位)", 18) + pad_str("ID31×敌方(4位)", 18) +
            pad_str("🔴最终属性(4位)", 18)
        )
        lines.append(header2)
        lines.append("-" * 250)

        for i, attr in enumerate(ATTR_LIST):
            id31_val = ID31[attr]
            enemy_complete_val = enemy_complete_attr[i]
            id31_enemy = id31_val * enemy_complete_val
            self_current = self_data['real_vals'][i]
            theory_val = theory_vals[i]
            
            #base_final = max( min(theory_val, id31_enemy), self_current )
           # A = theory_val
            #B = id31_enemy
            #C = self_current

            if self_current > theory_val:
                base_final = self_current
            else:
               if self_current >= id31_enemy:
                    base_final = self_current
               else:
                    base_final = min(theory_val, id31_enemy)
            # 仅最终值乘系数
            if attr == "生命":
                final_attr = base_final * life_coeff
            elif attr == "回血":
                final_attr = base_final * heal_coeff
            else:
                final_attr = base_final

            line2 = (
                pad_str(attr, 6) +
                pad_str(f"{self_current:.4f}", 14) +
                pad_str(f"{theory_val:.4f}", 18) +
                pad_str(f"{id31_val:.2f}", 10) +
                pad_str(f"{enemy_complete_val:.4f}", 18) +
                pad_str(f"{id31_enemy:.4f}", 18) +
                pad_str(f"🔴{final_attr:.4f}", 18)
            )
            lines.append(line2)
        lines += get_fixed_note_lines()  # <-- 只加这一行
        # 输出到文本框
        self.res_text.delete(1.0, tk.END)
        self.res_text.insert(tk.END, "\n".join(lines))

    
    # 清空所有输入
    def clear_all(self):
        # 清空己方
        self.self_role_cb.current(0)
        self.self_level_entry.delete(0, tk.END)
        self.self_power_entry.delete(0, tk.END)
        for e in self.self_attr_inputs:
            e.delete(0, tk.END)
        
        # 清空敌方
        self.enemy_role_cb.current(0)
        self.enemy_level_entry.delete(0, tk.END)
        self.enemy_power_entry.delete(0, tk.END)
        for e in self.enemy_attr_inputs:
            e.delete(0, tk.END)
        
        # 清空结果
        self.res_text.delete(1.0, tk.END)

# 程序入口
if __name__ == "__main__":
    root = tk.Tk()
    app = AttrLimitCalc(root)
    root.mainloop()

# ====================== 独立函数：输出底部固定说明 ======================
def print_fixed_note(output_widget):
    """
    单独输出固定说明，不影响原有计算
    :param output_widget: 你的文本框控件（直接传进去）
    """
    note_content = """

============================================================
【工具使用说明】
1. 属性小数已按游戏规则校准：小数范围 (-0.5, 0.5]
2. W4 = 战力占比最小的4个属性之和
3. 削弱系数 = 游戏官方公式计算，区间 0.9 ~ 1.0
4. 所有数值已对齐游戏真实逻辑，无浮点误差、无精度丢失
============================================================
"""
    # 插入到文本框最后
    output_widget.insert("end", note_content)
    # 自动滚动到最底部
    output_widget.see("end")

