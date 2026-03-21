"""
data_manager.py 集成测试 - 数据处理层测试
"""

import os
import sys
import unittest
import tempfile
import sqlite3
from datetime import datetime
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manager import (
    DatabaseManager, TransactionManager, UserManager, 
    ReportManager, FinanceManager
)
from models import Transaction, TransactionType, User, QueryFilter
from utils import ValidationError, AuthenticationError


class TestDatabaseManager(unittest.TestCase):
    """DatabaseManager 测试"""
    
    @classmethod
    def setUpClass(cls):
        """设置测试类"""
        cls.test_db_fd, cls.test_db_path = tempfile.mkstemp(suffix='.db')
    
    @classmethod
    def tearDownClass(cls):
        """清理测试类"""
        os.close(cls.test_db_fd)
        if os.path.exists(cls.test_db_path):
            os.remove(cls.test_db_path)
    
    def test_database_initialization(self):
        """测试数据库初始化"""
        db_manager = DatabaseManager(self.test_db_path)
        self.assertTrue(os.path.exists(self.test_db_path))
    
    def test_tables_creation(self):
        """测试表创建"""
        db_manager = DatabaseManager(self.test_db_path)
        
        with db_manager._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='transactions'
            """)
            self.assertIsNotNone(cursor.fetchone())
            
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='users'
            """)
            self.assertIsNotNone(cursor.fetchone())
            
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='budgets'
            """)
            self.assertIsNotNone(cursor.fetchone())
    
    def test_connection_context_manager(self):
        """测试连接上下文管理器"""
        db_manager = DatabaseManager(self.test_db_path)
        
        with db_manager._get_connection() as conn:
            self.assertIsInstance(conn, sqlite3.Connection)
    
    def test_transaction_rollback(self):
        """测试事务回滚机制"""
        db_manager = DatabaseManager(self.test_db_path)
        
        with self.assertRaises(Exception):
            with db_manager._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO transactions 
                    (amount, type, category, date, created_at, updated_at, user_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (100, 'income', '工资', '2024-01-01', '2024-01-01', '2024-01-01', 'test'))
                raise Exception("Test rollback")
        
        with db_manager._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM transactions WHERE user_id = 'test'")
            count = cursor.fetchone()[0]
            self.assertEqual(count, 0)


class TestTransactionManager(unittest.TestCase):
    """TransactionManager 测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        self.db_manager = DatabaseManager(self.test_db_path)
        self.trans_manager = TransactionManager(self.db_manager)
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_add_transaction_income(self):
        """测试添加收入记录"""
        transaction = Transaction(
            amount=1000.0,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15',
            note='测试收入',
            user_id='test_user'
        )
        
        trans_id = self.trans_manager.add_transaction(transaction)
        
        self.assertIsInstance(trans_id, int)
        self.assertGreater(trans_id, 0)
    
    def test_add_transaction_expense(self):
        """测试添加支出记录"""
        transaction = Transaction(
            amount=50.50,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-01-16',
            note='测试支出',
            user_id='test_user'
        )
        
        trans_id = self.trans_manager.add_transaction(transaction)
        
        self.assertIsInstance(trans_id, int)
        self.assertGreater(trans_id, 0)
    
    def test_add_transaction_invalid_data(self):
        """测试添加无效数据"""
        transaction = Transaction(
            amount=-100,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15'
        )
        
        with self.assertRaises(ValidationError):
            self.trans_manager.add_transaction(transaction)
    
    def test_get_transaction_by_id(self):
        """测试根据ID获取交易记录"""
        transaction = Transaction(
            amount=500.0,
            type=TransactionType.INCOME,
            category='奖金',
            date='2024-02-01',
            user_id='test'
        )
        
        trans_id = self.trans_manager.add_transaction(transaction)
        retrieved = self.trans_manager.get_transaction_by_id(trans_id)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.amount, 500.0)
        self.assertEqual(retrieved.category, '奖金')
    
    def test_get_transaction_by_id_not_found(self):
        """测试获取不存在的记录"""
        retrieved = self.trans_manager.get_transaction_by_id(99999)
        self.assertIsNone(retrieved)
    
    def test_update_transaction(self):
        """测试更新交易记录"""
        transaction = Transaction(
            amount=100.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-03-01',
            user_id='test'
        )
        
        trans_id = self.trans_manager.add_transaction(transaction)
        
        result = self.trans_manager.update_transaction(
            trans_id, 
            {'amount': 150.0, 'note': '更新后的备注'}
        )
        
        self.assertTrue(result)
        
        updated = self.trans_manager.get_transaction_by_id(trans_id)
        self.assertEqual(updated.amount, 150.0)
        self.assertEqual(updated.note, '更新后的备注')
    
    def test_update_transaction_not_found(self):
        """测试更新不存在的记录"""
        result = self.trans_manager.update_transaction(99999, {'amount': 100})
        self.assertFalse(result)
    
    def test_delete_transaction(self):
        """测试删除交易记录"""
        transaction = Transaction(
            amount=200.0,
            type=TransactionType.EXPENSE,
            category='交通',
            date='2024-03-15',
            user_id='test'
        )
        
        trans_id = self.trans_manager.add_transaction(transaction)
        
        result = self.trans_manager.delete_transaction(trans_id)
        self.assertTrue(result)
        
        deleted = self.trans_manager.get_transaction_by_id(trans_id)
        self.assertIsNone(deleted)
    
    def test_delete_transaction_not_found(self):
        """测试删除不存在的记录"""
        result = self.trans_manager.delete_transaction(99999)
        self.assertFalse(result)
    
    def test_query_transactions_all(self):
        """测试查询所有交易记录"""
        for i in range(5):
            transaction = Transaction(
                amount=100.0 * (i + 1),
                type=TransactionType.EXPENSE,
                category='餐饮',
                date=f'2024-03-{10+i:02d}',
                user_id='test'
            )
            self.trans_manager.add_transaction(transaction)
        
        transactions = self.trans_manager.query_transactions()
        self.assertGreaterEqual(len(transactions), 5)
    
    def test_query_transactions_by_date_range(self):
        """测试按日期范围查询"""
        transaction1 = Transaction(
            amount=100.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-01-15',
            user_id='test'
        )
        transaction2 = Transaction(
            amount=200.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-02-15',
            user_id='test'
        )
        
        self.trans_manager.add_transaction(transaction1)
        self.trans_manager.add_transaction(transaction2)
        
        filter_obj = QueryFilter().by_date_range('2024-01-01', '2024-01-31')
        transactions = self.trans_manager.query_transactions(filter_obj)
        
        for t in transactions:
            self.assertTrue('2024-01' in t.date)
    
    def test_query_transactions_by_type(self):
        """测试按类型查询"""
        income = Transaction(
            amount=1000.0,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-03-01',
            user_id='test'
        )
        expense = Transaction(
            amount=100.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-03-01',
            user_id='test'
        )
        
        self.trans_manager.add_transaction(income)
        self.trans_manager.add_transaction(expense)
        
        filter_obj = QueryFilter().by_type(TransactionType.INCOME)
        transactions = self.trans_manager.query_transactions(filter_obj)
        
        for t in transactions:
            self.assertEqual(t.type, TransactionType.INCOME)
    
    def test_query_transactions_by_category(self):
        """测试按分类查询"""
        t1 = Transaction(
            amount=100.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-03-01',
            user_id='test'
        )
        t2 = Transaction(
            amount=200.0,
            type=TransactionType.EXPENSE,
            category='交通',
            date='2024-03-01',
            user_id='test'
        )
        
        self.trans_manager.add_transaction(t1)
        self.trans_manager.add_transaction(t2)
        
        filter_obj = QueryFilter().by_category('餐饮')
        transactions = self.trans_manager.query_transactions(filter_obj)
        
        for t in transactions:
            self.assertEqual(t.category, '餐饮')
    
    def test_query_transactions_with_limit(self):
        """测试限制查询数量"""
        for i in range(10):
            transaction = Transaction(
                amount=100.0,
                type=TransactionType.EXPENSE,
                category='餐饮',
                date='2024-03-01',
                user_id='test'
            )
            self.trans_manager.add_transaction(transaction)
        
        transactions = self.trans_manager.query_transactions(limit=5)
        self.assertLessEqual(len(transactions), 5)
    
    def test_get_transactions_by_month(self):
        """测试获取指定月份交易记录"""
        t1 = Transaction(
            amount=100.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-03-15',
            user_id='test'
        )
        t2 = Transaction(
            amount=200.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-04-15',
            user_id='test'
        )
        
        self.trans_manager.add_transaction(t1)
        self.trans_manager.add_transaction(t2)
        
        transactions = self.trans_manager.get_transactions_by_month('2024-03')
        
        for t in transactions:
            self.assertTrue(t.date.startswith('2024-03'))
    
    def test_get_all_categories_summary(self):
        """测试获取分类汇总"""
        t1 = Transaction(
            amount=1000.0,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-03-01',
            user_id='test'
        )
        t2 = Transaction(
            amount=500.0,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-03-01',
            user_id='test'
        )
        t3 = Transaction(
            amount=300.0,
            type=TransactionType.EXPENSE,
            category='交通',
            date='2024-03-01',
            user_id='test'
        )
        
        self.trans_manager.add_transaction(t1)
        self.trans_manager.add_transaction(t2)
        self.trans_manager.add_transaction(t3)
        
        summary = self.trans_manager.get_all_categories_summary()
        
        self.assertIn('income', summary)
        self.assertIn('expense', summary)
        self.assertIn('工资', summary['income'])
        self.assertIn('餐饮', summary['expense'])


class TestUserManager(unittest.TestCase):
    """UserManager 测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        self.db_manager = DatabaseManager(self.test_db_path)
        self.user_manager = UserManager(self.db_manager)
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_authenticate_success(self):
        """测试认证成功"""
        user = self.user_manager.authenticate('admin', 'admin123')
        
        self.assertIsNotNone(user)
        self.assertEqual(user.username, 'admin')
    
    def test_authenticate_wrong_password(self):
        """测试密码错误"""
        with self.assertRaises(AuthenticationError):
            self.user_manager.authenticate('admin', 'wrong_password')
    
    def test_authenticate_nonexistent_user(self):
        """测试不存在的用户"""
        with self.assertRaises(AuthenticationError):
            self.user_manager.authenticate('nonexistent', 'password')
    
    def test_create_user(self):
        """测试创建用户"""
        result = self.user_manager.create_user(
            'newuser',
            'password123',
            'user'
        )
        
        self.assertTrue(result)
        
        user = self.user_manager.authenticate('newuser', 'password123')
        self.assertIsNotNone(user)
        self.assertEqual(user.role, 'user')
    
    def test_create_duplicate_user(self):
        """测试创建重复用户"""
        with self.assertRaises(ValidationError):
            self.user_manager.create_user('admin', 'password123')


class TestReportManager(unittest.TestCase):
    """ReportManager 测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        self.db_manager = DatabaseManager(self.test_db_path)
        self.trans_manager = TransactionManager(self.db_manager)
        self.report_manager = ReportManager(self.db_manager)
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def _add_test_transactions(self):
        """添加测试交易数据"""
        transactions = [
            Transaction(amount=5000.0, type=TransactionType.INCOME, 
                       category='工资', date='2024-03-01', user_id='test'),
            Transaction(amount=1000.0, type=TransactionType.INCOME, 
                       category='奖金', date='2024-03-05', user_id='test'),
            Transaction(amount=500.0, type=TransactionType.EXPENSE, 
                       category='餐饮', date='2024-03-10', user_id='test'),
            Transaction(amount=300.0, type=TransactionType.EXPENSE, 
                       category='交通', date='2024-03-15', user_id='test'),
            Transaction(amount=200.0, type=TransactionType.EXPENSE, 
                       category='娱乐', date='2024-03-20', user_id='test'),
        ]
        
        for t in transactions:
            self.trans_manager.add_transaction(t)
    
    def test_generate_monthly_report(self):
        """测试生成月度报表"""
        self._add_test_transactions()
        
        report = self.report_manager.generate_monthly_report('2024-03')
        
        self.assertEqual(report.year_month, '2024-03')
        self.assertEqual(report.total_income, 6000.0)
        self.assertEqual(report.total_expense, 1000.0)
        self.assertEqual(report.balance, 5000.0)
        self.assertEqual(report.transaction_count, 5)
    
    def test_generate_monthly_report_empty(self):
        """测试生成空月度报表"""
        report = self.report_manager.generate_monthly_report('2020-01')
        
        self.assertEqual(report.year_month, '2020-01')
        self.assertEqual(report.total_income, 0.0)
        self.assertEqual(report.total_expense, 0.0)
        self.assertEqual(report.transaction_count, 0)
    
    def test_generate_monthly_report_category_breakdown(self):
        """测试月度报表分类统计"""
        self._add_test_transactions()
        
        report = self.report_manager.generate_monthly_report('2024-03')
        
        self.assertIn('工资', report.category_breakdown['income'])
        self.assertIn('餐饮', report.category_breakdown['expense'])
    
    def test_generate_annual_report(self):
        """测试生成年度报表"""
        self._add_test_transactions()
        
        report = self.report_manager.generate_annual_report(2024)
        
        self.assertEqual(report.year, 2024)
        self.assertEqual(len(report.monthly_data), 12)
        self.assertGreater(report.total_income, 0)
    
    def test_get_trend_analysis(self):
        """测试趋势分析"""
        self._add_test_transactions()
        
        trend = self.report_manager.get_trend_analysis(3)
        
        self.assertEqual(len(trend['months']), 3)
        self.assertEqual(len(trend['income']), 3)
        self.assertEqual(len(trend['expense']), 3)
        self.assertEqual(len(trend['balance']), 3)


class TestFinanceManager(unittest.TestCase):
    """FinanceManager 测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        self.manager = FinanceManager(self.test_db_path)
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_login_success(self):
        """测试登录成功"""
        result = self.manager.login('admin', 'admin123')
        
        self.assertTrue(result)
        self.assertIsNotNone(self.manager.current_user)
        self.assertEqual(self.manager.current_user.username, 'admin')
    
    def test_login_failure(self):
        """测试登录失败"""
        result = self.manager.login('admin', 'wrong_password')
        
        self.assertFalse(result)
        self.assertIsNone(self.manager.current_user)
    
    def test_logout(self):
        """测试登出"""
        self.manager.login('admin', 'admin123')
        self.manager.logout()
        
        self.assertIsNone(self.manager.current_user)
    
    def test_is_authenticated(self):
        """测试认证状态检查"""
        self.assertFalse(self.manager.is_authenticated())
        
        self.manager.login('admin', 'admin123')
        self.assertTrue(self.manager.is_authenticated())
    
    def test_has_permission(self):
        """测试权限检查"""
        self.assertFalse(self.manager.has_permission('read'))
        
        self.manager.login('admin', 'admin123')
        self.assertTrue(self.manager.has_permission('read'))
        self.assertTrue(self.manager.has_permission('manage_users'))
    
    def test_managers_initialization(self):
        """测试管理器初始化"""
        self.assertIsNotNone(self.manager.db)
        self.assertIsNotNone(self.manager.transactions)
        self.assertIsNotNone(self.manager.users)
        self.assertIsNotNone(self.manager.reports)


if __name__ == '__main__':
    unittest.main()
