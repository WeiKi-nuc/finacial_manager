"""
测试配置文件 - pytest fixtures
"""
import pytest
import os
import tempfile
import sqlite3
from datetime import datetime, timedelta
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from data_manager import DatabaseManager, FinanceManager
from models import Transaction, TransactionType, User

@pytest.fixture
def temp_db_path():
    """创建临时数据库路径"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    yield db_path
    # 清理临时文件
    if os.path.exists(db_path):
        os.unlink(db_path)

@pytest.fixture
def db_manager(temp_db_path):
    """创建数据库管理器实例"""
    return DatabaseManager(temp_db_path)

@pytest.fixture
def finance_manager(temp_db_path):
    """创建财务管理器实例"""
    return FinanceManager(temp_db_path)

@pytest.fixture
def logged_in_manager(finance_manager):
    """已登录的财务管理器"""
    finance_manager.login('admin', 'admin123')
    return finance_manager

@pytest.fixture
def sample_transaction_data():
    """示例交易数据"""
    return [
        {"amount": 1000.00, "type": "income", "category": "工资", "date": "2024-01-15", "note": "测试收入"},
        {"amount": 50.50, "type": "expense", "category": "餐饮", "date": "2024-01-16", "note": "测试支出"},
        {"amount": 3000.00, "type": "income", "category": "奖金", "date": "2024-01-20", "note": "年终奖"},
        {"amount": 200.00, "type": "expense", "category": "交通", "date": "2024-01-25", "note": "打车费"},
    ]

@pytest.fixture
def invalid_transaction_data():
    """无效交易数据"""
    return [
        {"amount": -100, "type": "income", "category": "工资"},  # 负数金额
        {"amount": 1000000000, "type": "expense", "category": "餐饮"},  # 超限额
        {"amount": 100, "type": "income", "category": "不存在的分类"},  # 无效分类
        {"amount": "abc", "type": "income", "category": "工资"},  # 非数字金额
    ]

@pytest.fixture
def test_users():
    """测试用户数据"""
    return [
        {"username": "testadmin", "password": "admin123", "role": "admin"},
        {"username": "testuser", "password": "user123", "role": "user"},
    ]

@pytest.fixture
def sample_transactions(finance_manager, sample_transaction_data):
    """创建示例交易记录"""
    finance_manager.login('admin', 'admin123')
    transaction_ids = []
    
    for data in sample_transaction_data:
        transaction = Transaction(
            amount=data['amount'],
            type=TransactionType(data['type']),
            category=data['category'],
            date=data['date'],
            note=data['note'],
            user_id=finance_manager.current_user.username
        )
        trans_id = finance_manager.transactions.add_transaction(transaction)
        transaction_ids.append(trans_id)
    
    return transaction_ids
