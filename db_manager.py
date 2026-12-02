"""
Модуль db_manager.py
Отвечает за работу с базой данных SQLite.
Хранит историю вычислений калькулятора.
"""
import sqlite3
from datetime import datetime

DB_NAME = "history.db"


def get_connection():
    """
    Создает и возвращает соединение с базой данных.
    
    Returns:
        sqlite3.Connection: Объект соединения с БД.
    """
    return sqlite3.connect(DB_NAME)


def init_db():
    """
    Инициализирует базу данных: создает таблицу history, если её нет.
    Вызывается при первом запуске программы.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expression TEXT NOT NULL,
            result REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()


def save_record(expression: str, result: float) -> int:
    """
    Сохраняет запись о вычислении в базу данных.
    
    Args:
        expression (str): Математическое выражение (например, "2 + 2").
        result (float): Результат вычисления.
    
    Returns:
        int: ID созданной записи.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute(
        "INSERT INTO history (expression, result, timestamp) VALUES (?, ?, ?)",
        (expression, result, timestamp)
    )
    
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return record_id


def get_history(limit: int = 10) -> list:
    """
    Получает последние записи из истории вычислений.
    
    Args:
        limit (int, optional): Количество записей. По умолчанию 10.
    
    Returns:
        list: Список кортежей (id, expression, result, timestamp).
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, expression, result, timestamp FROM history ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    
    records = cursor.fetchall()
    conn.close()
    
    return records


def clear_history():
    """Удаляет все записи из истории."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM history")
    
    conn.commit()
    conn.close()

def get_statistics() -> dict:
    """
    Возвращает статистику по всем вычислениям в базе данных.
    
    Returns:
        dict: Словарь со статистикой:
            - total_count (int): Общее количество вычислений.
            - average_result (float | None): Среднее значение результатов.
            - max_result (float | None): Самое большое значение результата.
            - min_result (float | None): Самое маленькое значение результата.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT COUNT(result), AVG(result), MAX(result), MIN(result) FROM history"
    )
    
    row = cursor.fetchone()
    conn.close()
    
    return {
        "total_count": row[0],
        "average_result": row[1],
        "max_result": row[2],
        "min_result": row[3]
    }

def search_history(keyword: str) -> list:
    """
    Ищет записи в истории вычислений по ключевому слову или символу в выражении.
    
    Args:
        keyword (str): Ключевое слово или число для поиска (например, "5").
    
    Returns:
        list: Список кортежей (id, expression, result, timestamp).
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, expression, result, timestamp FROM history WHERE expression LIKE ? ORDER BY id DESC",
        (f"%{keyword}%",)
    )
    
    records = cursor.fetchall()
    conn.close()
    
    return records

