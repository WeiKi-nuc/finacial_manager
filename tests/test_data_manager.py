"""
集成测试 - 数据处理层 (data_manager.py)

测试范围:
- DatabaseManager: 数据库初始化和连接
- TransactionManager: 交易记录CRUD操作
- UserManager: 用户认证和管理
- ReportManager: 报表生成
- FinanceManager: 整体功能集成
"""

import unittest
import os
import tempfile
import sqlite3
from datetime import datetime, timedelta

from data_manager import (
    DatabaseManager, TransactionManager, UserManager,
    ReportManager, FinanceManager
)
from models import Transaction, TransactionType, User, QueryFilter
from utils import ValidationError, AuthenticationError


class TestDatabaseManager(unittest.TestCase):
    """测试数据库管理器"""

    def setUp(self):
        """设置测试环境 - 使用临时数据库"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.db_manager = DatabaseManager(self.db_path)

    def tearDown(self):
        """清理测试环境"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)

    def test_database_initialization(self):
        """测试数据库初始化"""
        self.assertTrue(os.path.exists(self.db_path))

    def test_tables_created(self):
        """测试表已创建"""
        with self.db_manager._get_connection() as conn:
            cursor = conn.cursor()
            # 检查transactions表
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='transactions'")
            self.assertIsNotNone(cursor.fetchone())
            # 检查users表
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            self.assertIsNotNone(cursor.fetchone())

    def test_indexes_created(self):
        """测试索引已创建"""
        with self.db_manager._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index'")
            indexes = [row[0] for row in cursor.fetchall()]
            self.assertIn('idx_transactions_date', indexes)
            self.assertIn('idx_transactions_type', indexes)
            self.assertIn('idx_transactions_user', indexes)

    def test_default_users_created(self):
        """测试默认用户已创建"""
        with self.db_manager._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            count = cursor.fetchone()[0]
            self.assertGreaterEqual(count, 2)  # admin和user

    def test_connection_context_manager(self):
        """测试连接上下文管理器"""
        with self.db_manager._get_connection() as conn:
            self.assertIsInstance(conn, sqlite3.Connection)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            self.assertEqual(cursor.fetchone()[0], 1)

    def test_transaction_rollback(self):
        """测试事务回滚"""
        try:
            with self.db_manager._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO transactions (amount, type, category, date, created_at, updated_at, user_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                             (100, 'income', '测试', '2024-01-01', '2024-01-01', '2024-01-01', 'test'))
                raise Exception("强制回滚")
        except Exception:
            pass

        # 验证数据未插入
        with self.db_manager._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM transactions WHERE category = '测试'")
            count = cursor.fetchone()[0]
            self.assertEqual(count, 0)


class TestTransactionManager(unittest.TestCase):
    """测试交易记录管理器"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.db_manager = DatabaseManager(self.db_path)
        self.trans_manager = TransactionManager(self.db_manager)

    def tearDown(self):
        """清理测试环境"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)

    def create_sample_transaction(self, **kwargs):
        """创建示例交易记录"""
        defaults = {
            'amount': 1000.00,
            'type': TransactionType.INCOME,
            'category': '工资',
            'date': '2024-01-15',
            'note': '测试',
            'user_id': 'test_user'
        }
        defaults.update(kwargs)
        return Transaction(**defaults)

    def test_add_transaction_income(self):
        """测试添加收入记录"""
        transaction = self.create_sample_transaction(type=TransactionType.INCOME, category='工资')
        trans_id = self.trans_manager.add_transaction(transaction)
        self.assertIsNotNone(trans_id)
        self.assertIsInstance(trans_id, int)
        self.assertGreater(trans_id, 0)

    def test_add_transaction_expense(self):
        """测试添加支出记录"""
        transaction = self.create_sample_transaction(type=TransactionType.EXPENSE, category='餐饮')
        trans_id = self.trans_manager.add_transaction(transaction)
        self.assertIsNotNone(trans_id)
        self.assertGreater(trans_id, 0)

    def test_add_transaction_invalid_amount(self):
        """测试添加无效金额记录"""
        transaction = self.create_sample_transaction(amount=-100)
        with self.assertRaises(ValidationError):
            self.trans_manager.add_transaction(transaction)

    def test_add_transaction_invalid_category(self):
        """测试添加无效分类记录"""
        transaction = self.create_sample_transaction(category='不存在的分类')
        with self.assertRaises(ValidationError):
            self.trans_manager.add_transaction(transaction)

    def test_get_transaction_by_id(self):
        """测试根据ID获取记录"""
        transaction = self.create_sample_transaction()
        trans_id = self.trans_manager.add_transaction(transaction)

        retrieved = self.trans_manager.get_transaction_by_id(trans_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.id, trans_id)
        self.assertEqual(retrieved.amount, 1000.00)
        self.assertEqual(retrieved.category, '工资')

    def test_get_transaction_not_found(self):
        """测试获取不存在的记录"""
        retrieved = self.trans_manager.get_transaction_by_id(99999)
        self.assertIsNone(retrieved)

    def test_update_transaction(self):
        """测试更新记录"""
        transaction = self.create_sample_transaction()
        trans_id = self.trans_manager.add_transaction(transaction)

        updated = self.trans_manager.update_transaction(trans_id, {'amount': 2000.00})
        self.assertTrue(updated)

        retrieved = self.trans_manager.get_transaction_by_id(trans_id)
        self.assertEqual(retrieved.amount, 2000.00)

    def test_update_transaction_multiple_fields(self):
        """测试更新多个字段"""
        transaction = self.create_sample_transaction(type=TransactionType.INCOME, category='工资')
        trans_id = self.trans_manager.add_transaction(transaction)

        updates = {
            'amount': 1500.00,
            'note': '更新后的备注',
            'category': '奖金',
            'type': 'income'
        }
        updated = self.trans_manager.update_transaction(trans_id, updates)
        self.assertTrue(updated)

        retrieved = self.trans_manager.get_transaction_by_id(trans_id)
        self.assertEqual(retrieved.amount, 1500.00)
        self.assertEqual(retrieved.note, '更新后的备注')
        self.assertEqual(retrieved.category, '奖金')

    def test_update_transaction_not_found(self):
        """测试更新不存在的记录"""
        updated = self.trans_manager.update_transaction(99999, {'amount': 100})
        self.assertFalse(updated)

    def test_update_transaction_no_changes(self):
        """测试无变更更新"""
        transaction = self.create_sample_transaction()
        trans_id = self.trans_manager.add_transaction(transaction)

        updated = self.trans_manager.update_transaction(trans_id, {})
        self.assertFalse(updated)

    def test_delete_transaction(self):
        """测试删除记录"""
        transaction = self.create_sample_transaction()
        trans_id = self.trans_manager.add_transaction(transaction)

        deleted = self.trans_manager.delete_transaction(trans_id)
        self.assertTrue(deleted)

        retrieved = self.trans_manager.get_transaction_by_id(trans_id)
        self.assertIsNone(retrieved)

    def test_delete_transaction_not_found(self):
        """测试删除不存在的记录"""
        deleted = self.trans_manager.delete_transaction(99999)
        self.assertFalse(deleted)

    def test_query_transactions_no_filter(self):
        """测试无过滤查询"""
        # 添加多条记录
        for i in range(5):
            transaction = self.create_sample_transaction(amount=100 * (i + 1))
            self.trans_manager.add_transaction(transaction)

        results = self.trans_manager.query_transactions()
        self.assertEqual(len(results), 5)

    def test_query_transactions_with_limit(self):
        """测试带限制的查询"""
        for i in range(10):
            transaction = self.create_sample_transaction()
            self.trans_manager.add_transaction(transaction)

        results = self.trans_manager.query_transactions(limit=5)
        self.assertEqual(len(results), 5)

    def test_query_transactions_by_date_range(self):
        """测试按日期范围查询"""
        # 添加不同日期的记录
        trans1 = self.create_sample_transaction(date='2024-01-15')
        trans2 = self.create_sample_transaction(date='2024-02-15')
        trans3 = self.create_sample_transaction(date='2024-03-15')

        self.trans_manager.add_transaction(trans1)
        self.trans_manager.add_transaction(trans2)
        self.trans_manager.add_transaction(trans3)

        filter_obj = QueryFilter().by_date_range('2024-01-01', '2024-02-28')
        results = self.trans_manager.query_transactions(filter_obj)
        self.assertEqual(len(results), 2)

    def test_query_transactions_by_type(self):
        """测试按类型查询"""
        trans1 = self.create_sample_transaction(type=TransactionType.INCOME, category='工资')
        trans2 = self.create_sample_transaction(type=TransactionType.EXPENSE, category='餐饮')

        self.trans_manager.add_transaction(trans1)
        self.trans_manager.add_transaction(trans2)

        filter_obj = QueryFilter().by_type(TransactionType.INCOME)
        results = self.trans_manager.query_transactions(filter_obj)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].type, TransactionType.INCOME)

    def test_query_transactions_by_category(self):
        """测试按分类查询"""
        trans1 = self.create_sample_transaction(category='工资')
        trans2 = self.create_sample_transaction(category='奖金')

        self.trans_manager.add_transaction(trans1)
        self.trans_manager.add_transaction(trans2)

        filter_obj = QueryFilter().by_category('工资')
        results = self.trans_manager.query_transactions(filter_obj)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].category, '工资')

    def test_query_transactions_by_amount_range(self):
        """测试按金额范围查询"""
        trans1 = self.create_sample_transaction(amount=100)
        trans2 = self.create_sample_transaction(amount=500)
        trans3 = self.create_sample_transaction(amount=1000)

        self.trans_manager.add_transaction(trans1)
        self.trans_manager.add_transaction(trans2)
        self.trans_manager.add_transaction(trans3)

        filter_obj = QueryFilter().by_amount_range(200, 600)
        results = self.trans_manager.query_transactions(filter_obj)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].amount, 500)

    def test_get_transactions_by_month(self):
        """测试获取指定月份记录"""
        trans1 = self.create_sample_transaction(date='2024-01-15')
        trans2 = self.create_sample_transaction(date='2024-01-20')
        trans3 = self.create_sample_transaction(date='2024-02-15')

        self.trans_manager.add_transaction(trans1)
        self.trans_manager.add_transaction(trans2)
        self.trans_manager.add_transaction(trans3)

        results = self.trans_manager.get_transactions_by_month('2024-01')
        self.assertEqual(len(results), 2)

    def test_get_all_categories_summary(self):
        """测试获取分类汇总"""
        # 添加收入和支出记录
        trans1 = self.create_sample_transaction(type=TransactionType.INCOME, category='工资', amount=5000)
        trans2 = self.create_sample_transaction(type=TransactionType.INCOME, category='奖金', amount=2000)
        trans3 = self.create_sample_transaction(type=TransactionType.EXPENSE, category='餐饮', amount=1000)
        trans4 = self.create_sample_transaction(type=TransactionType.EXPENSE, category='交通', amount=500)

        self.trans_manager.add_transaction(trans1)
        self.trans_manager.add_transaction(trans2)
        self.trans_manager.add_transaction(trans3)
        self.trans_manager.add_transaction(trans4)

        summary = self.trans_manager.get_all_categories_summary()
        self.assertIn('income', summary)
        self.assertIn('expense', summary)
        self.assertEqual(summary['income']['工资'], 5000)
        self.assertEqual(summary['income']['奖金'], 2000)
        self.assertEqual(summary['expense']['餐饮'], 1000)
        self.assertEqual(summary['expense']['交通'], 500)

    def test_export_to_dataframe(self):
        """测试导出为DataFrame"""
        # 跳过如果没有pandas
        try:
            import pandas as pd
        except ImportError:
            self.skipTest("pandas not available")

        transaction = self.create_sample_transaction()
        self.trans_manager.add_transaction(transaction)

        df = self.trans_manager.export_to_dataframe()
        self.assertEqual(len(df), 1)
        self.assertIn('amount', df.columns)
        self.assertIn('category', df.columns)


class TestUserManager(unittest.TestCase):
    """测试用户管理器"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.db_manager = DatabaseManager(self.db_path)
        self.user_manager = UserManager(self.db_manager)

    def tearDown(self):
        """清理测试环境"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)

    def test_authenticate_valid_user(self):
        """测试有效用户认证"""
        user = self.user_manager.authenticate('admin', 'admin123')
        self.assertIsNotNone(user)
        self.assertEqual(user.username, 'admin')
        self.assertEqual(user.role, 'admin')

    def test_authenticate_invalid_password(self):
        """测试无效密码"""
        with self.assertRaises(AuthenticationError):
            self.user_manager.authenticate('admin', 'wrongpassword')

    def test_authenticate_invalid_username(self):
        """测试无效用户名"""
        with self.assertRaises(AuthenticationError):
            self.user_manager.authenticate('nonexistent', 'password')

    def test_authenticate_updates_last_login(self):
        """测试认证更新最后登录时间"""
        user1 = self.user_manager.authenticate('admin', 'admin123')
        last_login1 = user1.last_login

        # 再次登录
        import time
        time.sleep(0.1)
        user2 = self.user_manager.authenticate('admin', 'admin123')
        last_login2 = user2.last_login

        self.assertNotEqual(last_login1, last_login2)

    def test_create_user(self):
        """测试创建用户"""
        result = self.user_manager.create_user('newuser', 'password123')
        self.assertTrue(result)

        # 验证可以登录
        user = self.user_manager.authenticate('newuser', 'password123')
        self.assertEqual(user.username, 'newuser')

    def test_create_user_duplicate(self):
        """测试创建重复用户"""
        self.user_manager.create_user('testuser', 'password123')
        with self.assertRaises(ValidationError):
            self.user_manager.create_user('testuser', 'password456')

    def test_create_user_invalid_username(self):
        """测试创建无效用户名"""
        with self.assertRaises(ValidationError):
            self.user_manager.create_user('ab', 'password123')  # 太短

    def test_create_user_invalid_password(self):
        """测试创建无效密码"""
        with self.assertRaises(ValidationError):
            self.user_manager.create_user('testuser', '12345')  # 太短

    def test_create_user_with_role(self):
        """测试创建指定角色用户"""
        self.user_manager.create_user('testuser', 'password123', role='viewer')
        user = self.user_manager.authenticate('testuser', 'password123')
        self.assertEqual(user.role, 'viewer')


class TestReportManager(unittest.TestCase):
    """测试报表管理器"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.db_manager = DatabaseManager(self.db_path)
        self.trans_manager = TransactionManager(self.db_manager)
        self.report_manager = ReportManager(self.db_manager)

        # 添加测试数据
        self._add_test_data()

    def tearDown(self):
        """清理测试环境"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)

    def _add_test_data(self):
        """添加测试数据"""
        # 2024年1月数据
        transactions = [
            {'amount': 10000, 'type': TransactionType.INCOME, 'category': '工资', 'date': '2024-01-15'},
            {'amount': 2000, 'type': TransactionType.INCOME, 'category': '奖金', 'date': '2024-01-20'},
            {'amount': 3000, 'type': TransactionType.EXPENSE, 'category': '餐饮', 'date': '2024-01-10'},
            {'amount': 2000, 'type': TransactionType.EXPENSE, 'category': '交通', 'date': '2024-01-15'},
        ]

        for data in transactions:
            trans = Transaction(**data, user_id='test')
            self.trans_manager.add_transaction(trans)

    def test_generate_monthly_report(self):
        """测试生成月度报表"""
        report = self.report_manager.generate_monthly_report('2024-01')
        self.assertEqual(report.year_month, '2024-01')
        self.assertEqual(report.total_income, 12000)
        self.assertEqual(report.total_expense, 5000)
        self.assertEqual(report.balance, 7000)
        self.assertEqual(report.transaction_count, 4)

    def test_generate_monthly_report_category_breakdown(self):
        """测试月度报表分类统计"""
        report = self.report_manager.generate_monthly_report('2024-01')
        self.assertIn('income', report.category_breakdown)
        self.assertIn('expense', report.category_breakdown)
        self.assertEqual(report.category_breakdown['income']['工资'], 10000)
        self.assertEqual(report.category_breakdown['expense']['餐饮'], 3000)

    def test_generate_monthly_report_no_data(self):
        """测试无数据月份报表"""
        report = self.report_manager.generate_monthly_report('2023-01')
        self.assertEqual(report.total_income, 0)
        self.assertEqual(report.total_expense, 0)
        self.assertEqual(report.balance, 0)

    def test_generate_annual_report(self):
        """测试生成年报表"""
        # 添加更多月份数据
        trans = Transaction(
            amount=5000, type=TransactionType.INCOME, category='工资',
            date='2024-02-15', user_id='test'
        )
        self.trans_manager.add_transaction(trans)

        report = self.report_manager.generate_annual_report(2024)
        self.assertEqual(report.year, 2024)
        self.assertGreater(report.total_income, 0)
        self.assertEqual(len(report.monthly_data), 12)

    def test_get_trend_analysis(self):
        """测试趋势分析"""
        trend_data = self.report_manager.get_trend_analysis(3)
        self.assertIn('months', trend_data)
        self.assertIn('income', trend_data)
        self.assertIn('expense', trend_data)
        self.assertIn('balance', trend_data)
        self.assertEqual(len(trend_data['months']), 3)


class TestFinanceManager(unittest.TestCase):
    """测试财务管理器（整体集成）"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.finance_manager = FinanceManager(self.db_path)

    def tearDown(self):
        """清理测试环境"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.finance_manager.db)
        self.assertIsNotNone(self.finance_manager.transactions)
        self.assertIsNotNone(self.finance_manager.users)
        self.assertIsNotNone(self.finance_manager.reports)

    def test_login_success(self):
        """测试登录成功"""
        result = self.finance_manager.login('admin', 'admin123')
        self.assertTrue(result)
        self.assertIsNotNone(self.finance_manager.current_user)
        self.assertEqual(self.finance_manager.current_user.username, 'admin')

    def test_login_failure(self):
        """测试登录失败"""
        result = self.finance_manager.login('admin', 'wrongpassword')
        self.assertFalse(result)
        self.assertIsNone(self.finance_manager.current_user)

    def test_logout(self):
        """测试登出"""
        self.finance_manager.login('admin', 'admin123')
        self.assertIsNotNone(self.finance_manager.current_user)

        self.finance_manager.logout()
        self.assertIsNone(self.finance_manager.current_user)

    def test_is_authenticated(self):
        """测试认证状态检查"""
        self.assertFalse(self.finance_manager.is_authenticated())

        self.finance_manager.login('admin', 'admin123')
        self.assertTrue(self.finance_manager.is_authenticated())

    def test_has_permission(self):
        """测试权限检查"""
        self.finance_manager.login('admin', 'admin123')

        from models import Permission
        self.assertTrue(self.finance_manager.has_permission(Permission.READ.value))
        self.assertTrue(self.finance_manager.has_permission(Permission.WRITE.value))
        self.assertTrue(self.finance_manager.has_permission(Permission.MANAGE_USERS.value))

    def test_full_workflow(self):
        """测试完整工作流程"""
        # 1. 登录
        self.assertTrue(self.finance_manager.login('admin', 'admin123'))

        # 2. 添加交易记录
        from models import Transaction, TransactionType
        transaction = Transaction(
            amount=5000, type=TransactionType.INCOME, category='工资',
            date='2024-01-15', user_id='admin'
        )
        trans_id = self.finance_manager.transactions.add_transaction(transaction)
        self.assertIsNotNone(trans_id)

        # 3. 查询记录
        retrieved = self.finance_manager.transactions.get_transaction_by_id(trans_id)
        self.assertEqual(retrieved.amount, 5000)

        # 4. 生成报表
        report = self.finance_manager.reports.generate_monthly_report('2024-01')
        self.assertEqual(report.total_income, 5000)

        # 5. 登出
        self.finance_manager.logout()
        self.assertFalse(self.finance_manager.is_authenticated())


if __name__ == '__main__':
    unittest.main()
