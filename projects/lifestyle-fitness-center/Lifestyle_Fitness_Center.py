# ================================================================
# Lifestyle Fitness Center Management System
# 会员 / 教练 / 前台 / 经理 四角色统一的命令行管理系统
#
# 设计约束：只使用 Python 标准库；不使用类（OOP）；
#           数据全部保存在与程序同目录的文本文件中。
#
# 数据文件（UTF-8 编码，竖线分隔，一行一条记录）：
#   users.txt       登录账号   用户ID|用户名|密码|角色
#   members.txt     会员资料   会员ID|姓名|邮箱|电话|状态|到期日
#   trainers.txt    教练资料   教练ID|用户名|密码|姓名|邮箱|专长
#   classes.txt     课程       课程ID|课名|教练姓名|时间|容量|剩余名额|教室
#   bookings.txt    预约       会员ID|课程ID|时间|状态
#   payments.txt    付款流水   付款ID|会员ID|金额|日期|类型|状态
#   receipts.txt    收据       收据号|付款ID|会员ID|金额|日期|类型
#   feedback.txt    课程反馈   反馈ID|会员ID|课程ID|评分|内容|日期
#   attendance.txt  出勤记录   出勤ID|会员ID|日期|进场|离场|状态
#
# 角色字符串必须与 users.txt 第 4 列完全一致：
#   Manager / Trainer / Member / Front Desk Staff
# ================================================================

import os
from datetime import datetime

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "users": os.path.join(DATA_DIR, "users.txt"),
    "members": os.path.join(DATA_DIR, "members.txt"),
    "trainers": os.path.join(DATA_DIR, "trainers.txt"),
    "classes": os.path.join(DATA_DIR, "classes.txt"),
    "bookings": os.path.join(DATA_DIR, "bookings.txt"),
    "payments": os.path.join(DATA_DIR, "payments.txt"),
    "receipts": os.path.join(DATA_DIR, "receipts.txt"),
    "feedback": os.path.join(DATA_DIR, "feedback.txt"),
    "attendance": os.path.join(DATA_DIR, "attendance.txt"),
}

MEMBERSHIP_FEE = 100.00
RENEWAL_FEE = 100.00
PAYMENT_TYPES = ("Membership", "Personal Training", "Day Pass", "Merchandise")

# 工具：指定文件不存在时创建它并写入初始内容
def ensure_file(key, sample=""):
    path = FILES[key]
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(sample)

# 首次运行：建立 9 个数据文件并写入演示数据（已存在的文件不会被覆盖）
def setup_files():
    ensure_file("users",
        "U001|alice|123456|Manager\n"
        "T001|trainer1|123456|Trainer\n"
        "T002|trainer2|123456|Trainer\n"
        "M001|member1|123456|Member\n"
        "M002|member2|123456|Member\n"
        "D001|diana|666666|Front Desk Staff\n")
    ensure_file("members",
        "M001|Alex Tan|alex@example.com|0123456789|Active|2027-10-01\n"
        "M002|Jamie Lee|jamie@example.com|0134567890|Active|2027-09-15\n")
    ensure_file("trainers",
        "T001|trainer1|123456|Taylor Wong|taylor@example.com|Yoga and flexibility\n"
        "T002|trainer2|123456|Morgan Chen|morgan@example.com|Strength training\n")
    ensure_file("classes",
        "C001|Yoga Basics|Taylor Wong|2026-12-25 10:00|10|5|Room 1\n"
        "C002|Strength Training|Morgan Chen|2026-12-26 14:00|8|8|Room 2\n"
        "C003|Cardio Fitness|Taylor Wong|2026-12-27 17:30|12|3|Room 1\n")
    for key in ("bookings", "feedback", "attendance", "receipts"):
        ensure_file(key, "")
    ensure_file("payments",
        "P001|M001|50.00|2026-10-01|Membership|Paid\n"
        "P002|M002|50.00|2026-09-15|Membership|Paid\n")

# 工具：读取数据文件，每行按竖线切分成列表；
#       同时兼容旧版用逗号分隔的 users.txt
def read_records(key):
    records = []
    try:
        with open(FILES[key], "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    # The original login project used commas in users.txt;
                    # the unified system uses pipes for all data files.
                    delimiter = "," if key == "users" and "|" not in line and "," in line else "|"
                    records.append([part.strip() for part in line.split(delimiter)])
    except OSError as e:
        print("读取数据失败：", e)
    return records

# 工具：用新内容覆盖整个文件（修改中间某一行也必须整份重写）
def write_records(key, records):
    try:
        with open(FILES[key], "w", encoding="utf-8") as f:
            for row in records:
                f.write("|".join(str(x).replace("|", "/") for x in row) + "\n")
        return True
    except OSError as e:
        print("保存数据失败：", e)
        return False

# 工具：在文件末尾追加一行
def append_record(key, row):
    try:
        with open(FILES[key], "a", encoding="utf-8") as f:
            f.write("|".join(str(x).replace("|", "/") for x in row) + "\n")
        return True
    except OSError as e:
        print("保存数据失败：", e)
        return False

# 工具：扫描已有编号，返回"前缀 + 最大编号+1"（如 A002、RC003），避免重号
def next_id(key, prefix):
    nums = []
    for row in read_records(key):
        if row and row[0].startswith(prefix):
            try:
                nums.append(int(row[0][len(prefix):]))
            except ValueError:
                pass
    return prefix + str(max(nums, default=0) + 1).zfill(3)

# 工具：按第一列编号查找一条记录，找不到返回 None
def find_by_id(key, record_id):
    return next((r for r in read_records(key) if r and r[0] == record_id), None)

# 按会员ID查会员：读 members.txt
def find_member(member_id):
    return find_by_id("members", member_id.upper())

# 按教练ID查教练：读 trainers.txt
def find_trainer(trainer_id):
    return find_by_id("trainers", trainer_id)

# 统一登录入口：最多 3 次机会，成功返回该用户记录（含角色），失败返回 None
# 读：users.txt
def login():
    print("\n========== Lifestyle Fitness Center ==========")
    print("统一登录入口")
    for attempt in range(3):
        username = input("用户名：").strip()
        password = input("密码：").strip()
        user = next((u for u in read_records("users")
                     if len(u) >= 4 and u[1] == username and u[2] == password), None)
        if user:
            print("\n登录成功，欢迎", username, "！角色：", user[3])
            return user
        print("用户名或密码错误，剩余次数：", 2 - attempt)
    print("登录失败次数过多，程序结束。")
    return None

# 工具：校验日期字符串是否符合指定格式
def valid_date(value, fmt="%Y-%m-%d"):
    try:
        datetime.strptime(value, fmt)
        return True
    except ValueError:
        return False

# ---------------- MEMBER ----------------
# 会员功能：查看个人资料    读：members.txt
def member_profile(member_id):
    m = find_member(member_id)
    if not m:
        print("未找到会员资料。")
        return
    print("\n--- 会员个人资料 ---")
    print("会员ID：", m[0], "\n姓名：", m[1], "\n邮箱：", m[2])
    print("电话：", m[3], "\n状态：", m[4], "\n有效期至：", m[5])

# 会员功能：查看自己的缴费记录    读：payments.txt
def member_payments(member_id):
    rows = [p for p in read_records("payments") if len(p) >= 6 and p[1] == member_id]
    print("\n--- 缴费记录 ---")
    if not rows:
        print("暂无缴费记录。")
    for p in rows:
        print(p[0], "| RM", p[2], "|", p[3], "|", p[4], "|", p[5])

# 会员功能：浏览可预约课程，显示名额、教室与是否已满    读：classes.txt
def browse_classes():
    rows = read_records("classes")
    print("\n--- 可预约课程 ---")
    if not rows:
        print("目前没有课程。")
    for c in rows:
        if len(c) >= 7:
            status = "可预约" if c[5].isdigit() and int(c[5]) > 0 else "已满"
            print(f"{c[0]} | {c[1]} | 教练：{c[2]} | 时间：{c[3]} | "
                  f"名额：{c[5]}/{c[4]} | 地点：{c[6]} | {status}")

# 会员功能：预约课程（先查名额、再查是否重复），成功后剩余名额减 1
# 读：classes.txt、bookings.txt    写：classes.txt、bookings.txt
def book_class(member_id):
    browse_classes()
    cid = input("输入课程ID（直接回车取消）：").strip().upper()
    if not cid:
        return
    classes = read_records("classes")
    selected = next((c for c in classes if len(c) >= 7 and c[0].upper() == cid), None)
    if not selected:
        print("课程ID不存在。")
        return
    if not selected[5].isdigit() or int(selected[5]) <= 0:
        print("课程名额已满。")
        return
    bookings = read_records("bookings")
    if any(len(b) >= 4 and b[0] == member_id and b[1] == cid and b[3] == "Booked" for b in bookings):
        print("你已经预约过该课程。")
        return
    selected[5] = str(int(selected[5]) - 1)
    booking = [member_id, cid, datetime.now().strftime("%Y-%m-%d %H:%M"), "Booked"]
    if write_records("classes", classes) and append_record("bookings", booking):
        print("预约成功！")
    else:
        print("预约保存失败，请检查数据文件。")

# 会员功能：取消预约，剩余名额加回，预约状态改为 Cancelled
# 读：classes.txt、bookings.txt    写：classes.txt、bookings.txt
def cancel_booking(member_id):
    bookings = read_records("bookings")
    active = [b for b in bookings if len(b) >= 4 and b[0] == member_id and b[3] == "Booked"]
    if not active:
        print("没有可取消的预约。")
        return
    for b in active:
        print(b[1], "| 预约时间：", b[2])
    cid = input("输入要取消的课程ID：").strip().upper()
    target = next((b for b in active if b[1].upper() == cid), None)
    if not target:
        print("没有找到该预约。")
        return
    classes = read_records("classes")
    for c in classes:
        if len(c) >= 7 and c[0] == cid:
            c[5] = str(min(int(c[4]), int(c[5]) + 1))
            break
    target[3] = "Cancelled"
    if write_records("classes", classes) and write_records("bookings", bookings):
        print("预约已取消，课程名额已恢复。")

# 会员功能：对已预约的课程提交评分（1-5）与评价
# 读：bookings.txt    写：feedback.txt
def member_feedback(member_id):
    eligible = [b for b in read_records("bookings")
                if len(b) >= 4 and b[0] == member_id and b[3] in ("Booked", "Completed")]
    if not eligible:
        print("你需要先预约课程才能提交反馈。")
        return
    for b in eligible:
        print(b[1], "|", b[3])
    cid = input("课程ID：").strip().upper()
    if not any(b[1] == cid for b in eligible):
        print("只能评价自己预约过的课程。")
        return
    rating = input("评分（1-5）：").strip()
    if not rating.isdigit() or not 1 <= int(rating) <= 5:
        print("评分必须为1至5的整数。")
        return
    comment = input("评价内容：").strip()
    if not comment:
        print("评价内容不能为空。")
        return
    append_record("feedback", [next_id("feedback", "F"), member_id, cid,
                               rating, comment, datetime.now().strftime("%Y-%m-%d")])
    print("反馈已提交，感谢评价！")

# 会员主菜单：6 个功能循环，选 0 退出登录
def member_menu(member_id):
    while True:
        print("\n===== 会员菜单 =====")
        print("1. 查看个人资料\n2. 查看缴费记录\n3. 浏览课程\n4. 预约课程")
        print("5. 取消预约\n6. 提交课程反馈\n0. 退出登录")
        choice = input("请选择：").strip()
        if choice == "1": member_profile(member_id)
        elif choice == "2": member_payments(member_id)
        elif choice == "3": browse_classes()
        elif choice == "4": book_class(member_id)
        elif choice == "5": cancel_booking(member_id)
        elif choice == "6": member_feedback(member_id)
        elif choice == "0": break
        else: print("无效选项。")

# ---------------- TRAINER ----------------
# 教练功能：查看个人资料    读：trainers.txt
def trainer_profile(trainer_id):
    t = find_trainer(trainer_id)
    if t:
        print("\n教练ID：", t[0], "\n姓名：", t[3], "\n邮箱：", t[4], "\n专长：", t[5])
    else:
        print("未找到教练资料。")

# 教练功能：修改姓名/邮箱/专长，直接回车保持原值，邮箱格式会校验
# 读：trainers.txt    写：trainers.txt
def update_trainer(trainer_id):
    trainers = read_records("trainers")
    t = next((x for x in trainers if x[0] == trainer_id), None)
    if not t:
        print("未找到教练资料。")
        return
    name = input(f"姓名 [{t[3]}]：").strip()
    email = input(f"邮箱 [{t[4]}]：").strip()
    specialty = input(f"专长 [{t[5]}]：").strip()
    if name: t[3] = name
    if email:
        if "@" in email and "." in email.split("@")[-1]: t[4] = email
        else: print("邮箱格式无效，保留原邮箱。")
    if specialty: t[5] = specialty
    if write_records("trainers", trainers):
        print("教练资料已更新。")

# 教练功能：查看自己名下的课程    读：trainers.txt、classes.txt
def trainer_classes(trainer_id):
    t = find_trainer(trainer_id)
    if not t: return
    rows = [c for c in read_records("classes") if len(c) >= 7 and c[2].lower() == t[3].lower()]
    print("\n--- 我的课程 ---")
    if not rows: print("目前没有分配课程。")
    for c in rows:
        print(" | ".join(c[:7]))

# 教练功能：新建课程，或把已有课程指派给自己并修改时间与教室
# 读：classes.txt    写：classes.txt
def manage_class(trainer_id):
    t = find_trainer(trainer_id)
    if not t: return
    classes = read_records("classes")
    print("\n--- 课程列表 ---")
    for c in classes:
        if len(c) >= 7: print(c[0], "|", c[1], "|", c[2], "|", c[3])
    choice = input("输入课程ID进行分配/修改，或输入 N 新建课程：").strip()
    if choice.lower() == "n":
        cid = input("新课程ID：").strip().upper()
        if not cid or any(c and c[0].upper() == cid for c in classes):
            print("课程ID为空或已存在。"); return
        name = input("课程名称：").strip()
        when = input("日期时间（YYYY-MM-DD HH:MM）：").strip()
        if not valid_date(when, "%Y-%m-%d %H:%M"):
            print("日期时间格式错误。"); return
        cap = input("最大人数：").strip()
        room = input("教室：").strip()
        if not name or not cap.isdigit() or int(cap) <= 0 or not room:
            print("课程名称、正数人数和教室均为必填项。"); return
        classes.append([cid, name, t[3], when, cap, cap, room])
    else:
        c = next((x for x in classes if len(x) >= 7 and x[0].upper() == choice.upper()), None)
        if not c: print("课程不存在。"); return
        c[2] = t[3]
        when = input(f"日期时间 [{c[3]}]（回车保留）：").strip()
        if when:
            if valid_date(when, "%Y-%m-%d %H:%M"): c[3] = when
            else: print("格式错误，保留原时间。")
        room = input(f"教室 [{c[6]}]（回车保留）：").strip()
        if room: c[6] = room
    if write_records("classes", classes): print("课程信息已保存。")

# 教练功能：查看自己课程收到的会员反馈    读：trainers.txt、classes.txt、feedback.txt
def trainer_feedback(trainer_id):
    t = find_trainer(trainer_id)
    if not t: return
    ids = [c[0] for c in read_records("classes") if len(c) >= 7 and c[2].lower() == t[3].lower()]
    rows = [f for f in read_records("feedback") if len(f) >= 6 and f[2] in ids]
    print("\n--- 会员反馈 ---")
    if not rows: print("暂无反馈。")
    for f in rows: print(f"课程：{f[2]} | 评分：{f[3]}/5 | 内容：{f[4]} | 日期：{f[5]}")

# 教练主菜单：5 个功能循环，选 0 退出登录
def trainer_menu(trainer_id):
    while True:
        print("\n===== 教练菜单 =====")
        print("1. 查看个人资料\n2. 修改个人资料\n3. 查看我的课程")
        print("4. 创建/分配/管理课程\n5. 查看会员反馈\n0. 退出登录")
        choice = input("请选择：").strip()
        if choice == "1": trainer_profile(trainer_id)
        elif choice == "2": update_trainer(trainer_id)
        elif choice == "3": trainer_classes(trainer_id)
        elif choice == "4": manage_class(trainer_id)
        elif choice == "5": trainer_feedback(trainer_id)
        elif choice == "0": break
        else: print("无效选项。")

# ---------------- FRONT DESK ----------------
# 前台功能：新会员注册，一次写入 members / users / payments / receipts 四个文件
# 读：members.txt、users.txt（查重与生成编号）
# 写：members.txt、users.txt、payments.txt、receipts.txt
def register_member():
    print("\n--- 新会员注册 ---")
    name = input("姓名：").strip()
    email = input("邮箱：").strip()
    phone = input("电话（9-11位数字）：").strip()
    expiry = input("有效期至（YYYY-MM-DD）：").strip()
    password = input("设置登录密码：").strip()

    if not name:
        print("姓名不能为空。")
        return
    if "@" not in email or "." not in email.split("@")[-1]:
        print("邮箱格式不正确，示例：name@example.com")
        return
    if any(len(m) >= 6 and m[2].lower() == email.lower() for m in read_records("members")):
        print("该邮箱已注册。")
        return
    if not phone.isdigit() or not 9 <= len(phone) <= 11:
        print("电话号码必须是 9-11 位数字。")
        return
    if not valid_date(expiry):
        print("日期格式无效，应为 YYYY-MM-DD。")
        return
    if expiry <= datetime.now().strftime("%Y-%m-%d"):
        print("有效期必须晚于今天。")
        return
    if not password:
        print("登录密码不能为空。")
        return

    mid = next_id("members", "M")
    members = read_records("members")
    members.append([mid, name, email, phone, "Active", expiry])
    users = read_records("users")
    users.append([mid, email, password, "Member"])
    if write_records("members", members) and write_records("users", users):
        payment_and_receipt(mid, MEMBERSHIP_FEE, "Membership")
        print("注册成功，会员ID：", mid)
        print("登录名：", email, "（用该邮箱和刚设置的密码登录）")

def payment_and_receipt(member_id, amount, pay_type):
    today = datetime.now().strftime("%Y-%m-%d")
    pid = next_id("payments", "P")
    rid = next_id("receipts", "RC")
    money = format(float(amount), ".2f")
    if append_record("payments", [pid, member_id, money, today, pay_type, "Paid"]):
        append_record("receipts", [rid, pid, member_id, money, today, pay_type])
        print(f"收据号：{rid} | 会员：{member_id} | 金额：RM {money} | 类型：{pay_type}")

# 前台功能：会员续费，校验新到期日后更新会籍并收费出票
# 读：members.txt    写：members.txt、payments.txt、receipts.txt
def renew_membership():
    mid = input("会员ID：").strip().upper()
    m = find_member(mid)
    if not m:
        print("会员不存在。")
        return

    today = datetime.now().strftime("%Y-%m-%d")
    print("会员：", m[1], "  当前到期日：", m[5])
    expiry = input("新的到期日（YYYY-MM-DD）：").strip()

    if not valid_date(expiry):
        print("日期格式无效，应为 YYYY-MM-DD。")
        return
    if expiry <= today:
        print("新到期日必须晚于今天（" + today + "）。")
        return
    if expiry <= m[5]:
        print("新到期日必须晚于当前到期日（" + m[5] + "）。")
        return

    members = read_records("members")
    for x in members:
        if x[0] == mid:
            x[4], x[5] = "Active", expiry
    if write_records("members", members):
        payment_and_receipt(mid, RENEWAL_FEE, "Membership Renewal")
        print("续费成功，新到期日：", expiry)

def check_in():
    mid = input("会员ID：").strip().upper()
    m = find_member(mid)
    today = datetime.now().strftime("%Y-%m-%d")
    clock = datetime.now().strftime("%H:%M")

    if not m:
        print("会员不存在，请确认会员ID。")
        return
    if m[4] != "Active":
        print("该会籍已停用，无法进场。")
        return
    if m[5] < today:
        print("会籍已于 " + m[5] + " 到期，请先续费。")
        return

    rows = read_records("attendance")
    if any(len(a) >= 6 and a[1] == mid and a[2] == today and a[5] == "Checked In" for a in rows):
        print("该会员今天已经进场，请勿重复操作。")
        return

    aid = next_id("attendance", "A")
    if append_record("attendance", [aid, mid, today, clock, "", "Checked In"]):
        print("进场登记成功：", m[1], "于", clock, "进场。")

def check_out():
    mid = input("会员ID：").strip().upper()
    rows = read_records("attendance")
    today = datetime.now().strftime("%Y-%m-%d")
    target = next((a for a in reversed(rows) if len(a) >= 6 and a[1] == mid and a[2] == today and a[5] == "Checked In"), None)
    if not target: print("没有找到今天的进场记录。"); return
    target[4] = datetime.now().strftime("%H:%M")
    target[5] = "Completed"
    if write_records("attendance", rows): print("离场登记成功。")

# 前台功能：查看出勤记录，可按日期筛选，并算出每次停留的分钟数    读：attendance.txt
def view_attendance():
    date_filter = input("日期（YYYY-MM-DD，直接回车查看全部）：").strip()
    rows = read_records("attendance")
    if not rows:
        print("暂无出勤记录。")
        return

    print("")
    print("编号  | 会员  | 日期       | 进场  | 离场  | 停留      | 状态")
    print("-" * 74)

    shown = 0
    for a in rows:
        if len(a) < 6:
            continue
        if date_filter and a[2] != date_filter:
            continue
        out_time = a[4] if a[4] else "-"
        duration = "-"
        if a[4]:
            try:
                h1, m1 = map(int, a[3].split(":"))
                h2, m2 = map(int, a[4].split(":"))
                duration = str((h2 * 60 + m2) - (h1 * 60 + m1)) + " 分钟"
            except ValueError:
                duration = "数据异常"
        print(a[0], "|", a[1], "|", a[2], "|", a[3], "|", out_time, "|", duration, "|", a[5])
        shown = shown + 1

    print("-" * 74)
    print("共", shown, "条记录")

def process_payment():
    mid = input("会员ID：").strip().upper()
    if not find_member(mid): print("会员不存在。"); return
    for i, item in enumerate(PAYMENT_TYPES, 1): print(i, item)
    typ = input("付款类型编号：").strip()
    if typ not in ("1", "2", "3", "4"): print("类型无效。"); return
    try: amount = float(input("金额（RM）：").strip())
    except ValueError: print("金额必须为数字。"); return
    if amount <= 0: print("金额必须大于0。"); return
    payment_and_receipt(mid, amount, PAYMENT_TYPES[int(typ)-1])

# 前台功能：会员列表，状态 Active 但已过期的显示为 Expired    读：members.txt
def view_members():
    rows = read_records("members")
    today = datetime.now().strftime("%Y-%m-%d")
    for m in rows:
        if len(m) >= 6:
            status = "Expired" if m[4] == "Active" and m[5] < today else m[4]
            print(" | ".join(m[:4]), "|", status, "|", m[5])
    print("会员总数：", len(rows))

# 前台功能：收据归档，列出全部收据并合计金额    读：receipts.txt、members.txt
def view_receipts():
    rows = read_records("receipts")
    total = 0.0
    for r in rows:
        if len(r) >= 6:
            m = find_member(r[2])
            name = m[1] if m else "未知"
            print(" | ".join(r), "| 姓名：", name)
            try: total += float(r[3])
            except ValueError: pass
    print("收据数量：", len(rows), "| 总金额：RM", format(total, ".2f"))

# 前台主菜单：8 个功能循环，选 0 退出登录
def frontdesk_menu():
    while True:
        print("\n===== 前台工作台 =====")
        print("1. 新会员注册\n2. 会员续费\n3. 登记进场\n4. 登记离场")
        print("5. 查看出勤\n6. 收款并出票\n7. 查看会员列表\n8. 查看收据\n0. 退出登录")
        c = input("请选择：").strip()
        if c == "1": register_member()
        elif c == "2": renew_membership()
        elif c == "3": check_in()
        elif c == "4": check_out()
        elif c == "5": view_attendance()
        elif c == "6": process_payment()
        elif c == "7": view_members()
        elif c == "8": view_receipts()
        elif c == "0": break
        else: print("无效选项。")

# ---------------- MANAGER ----------------
# 经理主菜单：6 项经营信息查询，选 0 退出登录
def manager_menu():
    while True:
        print("\n===== 经理菜单 =====")
        print("1. 查看会员\n2. 查看教练\n3. 查看课程\n4. 查看缴费/收据")
        print("5. 查看出勤\n6. 查看课程反馈\n0. 退出登录")
        c = input("请选择：").strip()
        if c == "1": view_members()
        elif c == "2":
            for t in read_records("trainers"): print(" | ".join(t))
        elif c == "3": browse_classes()
        elif c == "4": view_receipts()
        elif c == "5":
            for a in read_records("attendance"): print(" | ".join(a))
        elif c == "6":
            for f in read_records("feedback"): print(" | ".join(f))
        elif c == "0": break
        else: print("无效选项。")

# 程序入口：建立数据文件 → 统一登录 → 按角色进入对应菜单
def main():
    setup_files()
    user = login()
    if not user: return
    user_id, role = user[0], user[3].strip()
    if role == "Member": member_menu(user_id)
    elif role == "Trainer": trainer_menu(user_id)
    elif role == "Front Desk Staff": frontdesk_menu()
    elif role == "Manager": manager_menu()
    else: print("无法识别用户角色：", role)
    print("感谢使用 Lifestyle Fitness Center Management System。")

if __name__ == "__main__":
    main()
