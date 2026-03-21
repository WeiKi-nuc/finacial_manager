"""
测试包初始化文件
"""

import sys
import os
import unittest
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), 'test_data')

def get_test_db_path():
    """获取测试数据库路径"""
    return os.path.join(tempfile.gettempdir(), 'test_finance.db')

def cleanup_test_db():
    """清理测试数据库"""
    db_path = get_test_db_path()
    if os.path.exists(db_path):
        os.remove(db_path)

def setup_test_environment():
    """设置测试环境"""
    os.makedirs(TEST_DATA_DIR, exist_ok=True)

def teardown_test_environment():
    """清理测试环境"""
    if os.path.exists(TEST_DATA_DIR):
        shutil.rmtree(TEST_DATA_DIR)
    cleanup_test_db()
