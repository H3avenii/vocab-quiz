"""
英文單字測驗（Vocabulary Quiz）

功能：拼字測驗（看中文寫英文）、選擇題測驗（看英文選中文）、
      錯題本複習、查看與新增單字。
      單字庫和錯題本會存成檔案，下次開啟程式還在。
"""

import random

# ========== 常數設定 ==========
WORD_FILE = "words.txt"         # 單字庫檔案
WRONG_FILE = "wrong_words.txt"  # 錯題本檔案

# Dictionary：預設單字庫（英文 → 中文）
DEFAULT_WORDS = {
    "apple": "蘋果",
    "banana": "香蕉",
    "computer": "電腦",
    "library": "圖書館",
    "teacher": "老師",
    "umbrella": "雨傘",
    "weather": "天氣",
    "birthday": "生日",
    "kitchen": "廚房",
    "elephant": "大象",
    "dinosaur": "恐龍",
    "homework": "作業",
    "mountain": "山",
    "island": "島嶼",
    "hospital": "醫院",
    "restaurant": "餐廳",
    "breakfast": "早餐",
    "delicious": "美味的",
    "difficult": "困難的",
    "important": "重要的",
    "beautiful": "美麗的",
    "dangerous": "危險的",
    "remember": "記得",
    "practice": "練習",
    "believe": "相信",
    "journey": "旅程",
    "knowledge": "知識",
    "language": "語言",
    "science": "科學",
    "friend": "朋友",
}

# Tuple：成績等級 (最低分數, 評語)，由高到低排好，內容固定不變所以用 tuple
GRADES = (
    (90, "太強了，你是單字之王！"),
    (70, "很不錯，繼續保持！"),
    (60, "及格了，再多複習一下～"),
    (0, "要加油囉，記得去錯題本複習！"),
)


# ========== 檔案存取 ==========
def save_words(words):
    """把單字庫存進檔案，每行格式：英文,中文"""
    with open(WORD_FILE, "w", encoding="utf-8") as f:
        for english in words:
            f.write(f"{english},{words[english]}\n")


def load_words():
    """讀取單字庫，回傳 dictionary；第一次執行時使用預設單字庫"""
    words = {}
    try:
        with open(WORD_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if "," not in line:
                    continue
                english, chinese = line.split(",", 1)
                words[english] = chinese
    except FileNotFoundError:
        pass

    if len(words) == 0:
        words = dict(DEFAULT_WORDS)  # 複製一份預設單字庫
        save_words(words)
    return words


def save_wrong_words(wrong_words):
    """把錯題本存進檔案，每行一個單字"""
    with open(WRONG_FILE, "w", encoding="utf-8") as f:
        for word in wrong_words:
            f.write(word + "\n")


def load_wrong_words(words):
    """讀取錯題本，回傳 list（只保留單字庫裡有的字）"""
    wrong_words = []
    try:
        with open(WRONG_FILE, "r", encoding="utf-8") as f:
            for line in f:
                word = line.strip()
                if word in words and word not in wrong_words:
                    wrong_words.append(word)
    except FileNotFoundError:
        pass
    return wrong_words


# ========== 小工具 ==========
def make_hint(word, show):
    """
    產生提示，前 show 個字母顯示出來，其餘用底線代替
    例如 make_hint("apple", 1) → "a _ _ _ _"
    """
    hint = word[:show] + "_" * (len(word) - show)
    return " ".join(hint)  # 每個字元中間加空白，比較好數


def ask_count(max_count):
    """詢問要考幾題"""
    default = min(10, max_count)
    while True:
        text = input(f"要考幾題？（1～{max_count}，直接按 Enter 為 {default} 題）：").strip()
        if text == "":
            return default
        if text.isdigit() and 1 <= int(text) <= max_count:
            return int(text)
        print("※ 請輸入正確的題數！")


# ========== 測驗 ==========
def spelling_quiz(words, questions):
    """
    拼字測驗：看中文寫英文，每題有 2 次機會
    第 1 次答對 10 分，第 2 次答對 5 分
    回傳 tuple：(得分, 滿分, 答錯的單字 list)
    """
    score = 0
    wrong = []
    for i in range(len(questions)):
        english = questions[i]
        print(f"\n第 {i + 1}/{len(questions)} 題：{words[english]}")
        print(f"提示：{make_hint(english, 0)}（{len(english)} 個字母）")

        answer = input("請輸入英文：").strip().lower()
        if answer == english:
            print("○ 答對了！+10 分")
            score += 10
            continue

        print(f"× 不對喔，再給你一次機會！提示：{make_hint(english, 1)}")
        answer = input("請輸入英文：").strip().lower()
        if answer == english:
            print("○ 答對了！+5 分")
            score += 5
        else:
            print(f"× 答錯了，正確答案是 {english}")
            wrong.append(english)

    return (score, len(questions) * 10, wrong)


def choice_quiz(words, questions):
    """
    選擇題測驗：看英文，從 4 個中文選項中選出正確意思
    回傳 tuple：(得分, 滿分, 答錯的單字 list)
    """
    score = 0
    wrong = []
    for i in range(len(questions)):
        english = questions[i]
        correct = words[english]

        # 找出其他單字的中文當作錯誤選項
        others = []
        for meaning in words.values():
            if meaning != correct and meaning not in others:
                others.append(meaning)
        options = random.sample(others, min(3, len(others))) + [correct]
        random.shuffle(options)  # 打亂選項順序

        print(f"\n第 {i + 1}/{len(questions)} 題：{english}")
        for j in range(len(options)):
            print(f"  {j + 1}. {options[j]}")

        while True:
            text = input(f"請選擇 1～{len(options)}：").strip()
            if text.isdigit() and 1 <= int(text) <= len(options):
                break
            print("※ 請輸入選項編號！")

        if options[int(text) - 1] == correct:
            print("○ 答對了！+10 分")
            score += 10
        else:
            print(f"× 答錯了，{english} 是「{correct}」")
            wrong.append(english)

    return (score, len(questions) * 10, wrong)


def show_result(mode, score, full, history):
    """顯示成績與評語，並把成績記錄到 history"""
    percent = score / full * 100
    print(f"\n===== {mode}結束 =====")
    print(f"得分：{score} / {full}（{percent:.0f} 分）")
    for min_score, comment in GRADES:
        if percent >= min_score:
            print(comment)
            break
    history.append((mode, score, full))  # 用 tuple 記錄一次測驗


def start_quiz(words, wrong_words, history, mode):
    """開始測驗，mode 是 "拼字" 或 "選擇題" """
    if mode == "選擇題" and len(words) < 4:
        print("※ 單字庫至少要有 4 個單字才能出選擇題")
        return

    print(f"\n----- {mode}測驗 -----")
    count = ask_count(len(words))
    questions = random.sample(list(words.keys()), count)  # 隨機抽題、不重複

    if mode == "拼字":
        score, full, wrong = spelling_quiz(words, questions)
    else:
        score, full, wrong = choice_quiz(words, questions)
    show_result(f"{mode}測驗", score, full, history)

    # 答錯的單字加進錯題本（已經在裡面的就不重複加）
    for word in wrong:
        if word not in wrong_words:
            wrong_words.append(word)
    save_wrong_words(wrong_words)
    if len(wrong) > 0:
        print(f"答錯的 {len(wrong)} 個單字已加入錯題本")


def review_wrong(words, wrong_words, history):
    """錯題本複習：用拼字方式複習，答對的字會從錯題本移除"""
    if len(wrong_words) == 0:
        print("錯題本是空的，太棒了！")
        return

    print(f"\n----- 錯題本複習（共 {len(wrong_words)} 個）-----")
    print("答對的單字會從錯題本移除")
    questions = random.sample(wrong_words, len(wrong_words))  # 打亂順序
    score, full, wrong = spelling_quiz(words, questions)
    show_result("錯題本複習", score, full, history)

    for word in questions:
        if word not in wrong:
            wrong_words.remove(word)
    save_wrong_words(wrong_words)
    print(f"錯題本還剩 {len(wrong_words)} 個單字")


# ========== 單字庫管理 ==========
def show_words(words, wrong_words):
    """依字母順序列出所有單字，在錯題本裡的字前面加上 ※"""
    print(f"\n----- 單字庫（共 {len(words)} 個，※ 表示在錯題本中）-----")
    number = 1
    for english in sorted(words):
        if english in wrong_words:
            mark = "※"
        else:
            mark = "  "
        print(f"{number:>3}. {mark}{english:<14}{words[english]}")
        number += 1


def add_word(words):
    """新增單字到單字庫"""
    print("\n----- 新增單字 -----")
    english = input("英文單字：").strip().lower()
    # isascii() 確保是英文字母（中文字的 isalpha() 也會是 True）
    if not (english.isascii() and english.isalpha()):
        print("※ 單字只能包含英文字母")
        return
    if english in words:
        print(f"※ {english} 已經在單字庫裡了（{words[english]}）")
        return

    chinese = input("中文意思：").strip().replace(",", "，")  # 避免逗號弄亂存檔格式
    if chinese == "":
        print("※ 中文意思不能空白")
        return

    words[english] = chinese
    save_words(words)
    print(f"已新增：{english} = {chinese}（單字庫共 {len(words)} 個）")


def show_history(history):
    """顯示這次開啟程式後做過的所有測驗成績"""
    if len(history) == 0:
        print("（這次還沒有做過測驗）")
        return
    print("\n----- 本次成績紀錄 -----")
    for i in range(len(history)):
        mode, score, full = history[i]  # 把 tuple 拆開
        print(f"  第 {i + 1} 次：{score:>3} / {full:<3} 分  {mode}")


# ========== 主程式 ==========
def show_menu(word_count, wrong_count):
    print()
    print("=" * 32)
    print("          英文單字測驗")
    print("=" * 32)
    print(f"  單字庫：{word_count} 個   錯題本：{wrong_count} 個")
    print("-" * 32)
    print("  1. 拼字測驗（看中文寫英文）")
    print("  2. 選擇題測驗（看英文選中文）")
    print("  3. 錯題本複習")
    print("  4. 查看單字庫")
    print("  5. 新增單字")
    print("  6. 本次成績紀錄")
    print("  0. 離開")
    print("=" * 32)


def main():
    words = load_words()                  # dictionary：英文 → 中文
    wrong_words = load_wrong_words(words)  # list：答錯過的單字
    history = []                          # list：每筆是 tuple (測驗類型, 得分, 滿分)

    while True:
        show_menu(len(words), len(wrong_words))
        choice = input("請選擇功能：").strip()
        if choice == "1":
            start_quiz(words, wrong_words, history, "拼字")
        elif choice == "2":
            start_quiz(words, wrong_words, history, "選擇題")
        elif choice == "3":
            review_wrong(words, wrong_words, history)
        elif choice == "4":
            show_words(words, wrong_words)
        elif choice == "5":
            add_word(words)
        elif choice == "6":
            show_history(history)
        elif choice == "0":
            show_history(history)
            print("掰掰，明天也要記得背單字喔！")
            break
        else:
            print("※ 沒有這個選項，請重新輸入")


if __name__ == "__main__":
    main()
