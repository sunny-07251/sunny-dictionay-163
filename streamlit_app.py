import streamlit as st
import pandas as pd
import sqlite3
import requests
from deep_translator import GoogleTranslator

# =========================
# 数据库初始化
# =========================

conn = sqlite3.connect(
    "vocabulary.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS words(
    word TEXT PRIMARY KEY,
    phonetic TEXT,
    pos TEXT,
    meaning TEXT,
    example TEXT,
    creat_time TIMESTAMP
)
""")

conn.commit()

# =========================
# API查询
# =========================

def fetch_word(word):

    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"

    try:

        r = requests.get(url, timeout=10)

        if r.status_code == 200:

            data = r.json()[0]

            phonetic = data.get("phonetic", "")

            english_meaning = data["meanings"][0]["definitions"][0]["definition"]

            meaning = GoogleTranslator(
                source='en',
                target='zh-CN'
            ).translate(english_meaning)

            return phonetic, meaning

    except:

        pass

    return "", ""

# =========================
# 保存单词
# =========================

def add_word(word, phonetic, meaning):

    cursor.execute("""
    INSERT OR REPLACE INTO words
    (word, phonetic, meaning)
    VALUES (?, ?, ?)
    """,
    (word, phonetic, meaning))

    conn.commit()

# =========================
# 查询单词
# =========================

def search_word(word):

    cursor.execute("""
        SELECT *
        FROM words
        WHERE word=?
    """,
    (word,)
    )

    return cursor.fetchone()

# =========================
# 删除单词
# =========================

def delete_word(word):

    cursor.execute(
        "DELETE FROM words WHERE word=?",
        (word,)
    )

    conn.commit()

# =========================
# 获取所有单词
# =========================

def get_all_words():

    cursor.execute("""
    SELECT word, phonetic, meaning
    FROM words
    ORDER BY word
    """)

    return cursor.fetchall()

# =========================
# 页面
# =========================

st.set_page_config(
    page_title="Sunny Dictionary",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Sunny Dictionary")

st.markdown("---")

# =========================
# 输入区
# =========================

word = st.text_input(
    "单词"
)

col1, col2 = st.columns(2)

phonetic = col1.text_input(
    "音标"
)

meaning = col2.text_input(
    "中文解释"
)

# =========================
# 按钮区
# =========================

c1, c2, c3, c4 = st.columns(4)

with c1:

    if st.button("📖 获取释义"):

        if word:

            phonetic, meaning = fetch_word(word)

            st.session_state["phonetic"] = phonetic
            st.session_state["meaning"] = meaning

with c2:

    if st.button("💾 保存"):

        add_word(
            word,
            st.session_state.get(
                "phonetic",
                phonetic
            ),
            st.session_state.get(
                "meaning",
                meaning
            )
        )

        st.success("保存成功")

with c3:

    if st.button("🔎 查询"):

        result = search_word(word)

        if result:

            st.info(f"""
单词：{result[0]}

音标：{result[1]}

中文解释：{result[2]}
""")

        else:

            st.warning("未找到该单词")

with c4:

    if st.button("🗑 删除"):

        delete_word(word)

        st.success("删除完成")

# =========================
# 自动显示查词结果
# =========================

if "phonetic" in st.session_state:

    st.text_input(
        "音标结果",
        value=st.session_state["phonetic"]
    )

if "meaning" in st.session_state:

    st.text_area(
        "中文解释结果",
        value=st.session_state["meaning"]
    )

# =========================
# 单词表
# =========================

st.markdown("## 📖 单词库")

rows = get_all_words()

df = pd.DataFrame(
    rows,
    columns=[
        "单词",
        "音标",
        "中文解释"
    ]
)

st.dataframe(
    df,
    use_container_width=True
)