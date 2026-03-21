"""
models.py 单元测试 - 数据模型层测试
"""

import os
import sys
import unittest
from datetime import datetime, timedelta
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import (
    Transaction, TransactionType, User, Permission,
    Category, MonthlyReport, AnnualReport, QueryFilter
)


class TestTransactionType(unittest.TestCase):
    """TransactionType 枚举测试"""
    
    def test_enum_values(self):
        """测试枚举值"""
        self.assertEqual(TransactionType.INCOME.value, 'income')
        self.assertEqual(TransactionType.EXPENSE.value, 'expense')
    
    def test_enum_from_string(self):
        """测试从字符串创建枚举"""
        self.assertEqual(TransactionType('income'), TransactionType.INCOME)
        self.assertEqual(TransactionType('expense'), TransactionType.EXPENSE)
    
    def test_enum_invalid_value(self):
        """测试无效枚举值"""
        with self.assertRaises(ValueError):
            TransactionType('invalid')


class TestPermission(unittest.TestCase):
    """Permission 枚举测试"""
    
    def test_enum_values(self):
        """测试权限枚举值"""
        self.assertEqual(Permission.READ.value, 'read')
        self.assertEqual(Permission.WRITE.value, 'write')
        self.assertEqual(Permission.DELETE.value, 'delete')
        self.assertEqual(Permission.EXPORT.value, 'export')
        self.assertEqual(Permission.MANAGE_USERS.value, 'manage_users')
    
    def test_enum_completeness(self):
        """测试枚举完整性"""
        expected_permissions = {'read', 'write', 'delete', 'export', 'manage_users'}
        actual_permissions = {p.value for p in Permission}
        self.assertEqual(expected_permissions, actual_permissions)


class TestTransaction(unittest.TestCase):
    """Transaction 类测试"""
    
    def test_transaction_creation_default(self):
        """测试默认创建交易记录"""
        transaction = Transaction()
        
        self.assertIsNone(transaction.id)
        self.assertEqual(transaction.amount, 0.0)
        self.assertEqual(transaction.type, TransactionType.EXPENSE)
        self.assertEqual(transaction.category, '')
        self.assertEqual(transaction.note, '')
        self.assertEqual(transaction.user_id, 'default')
    
    def test_transaction_creation_with_values(self):
        """测试带值创建交易记录"""
        transaction = Transaction(
            id=1,
            amount=1000.50,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15',
            note='测试收入',
            user_id='test_user'
        )
        
        self.assertEqual(transaction.id, 1)
        self.assertEqual(transaction.amount, 1000.50)
        self.assertEqual(transaction.type, TransactionType.INCOME)
        self.assertEqual(transaction.category, '工资')
        self.assertEqual(transaction.date, '2024-01-15')
        self.assertEqual(transaction.note, '测试收入')
        self.assertEqual(transaction.user_id, 'test_user')
    
    def test_transaction_post_init_type_conversion(self):
        """测试__post_init__类型转换"""
        transaction = Transaction(
            amount='100.50',
            type='income'
        )
        
        self.assertIsInstance(transaction.amount, float)
        self.assertEqual(transaction.amount, 100.50)
        self.assertEqual(transaction.type, TransactionType.INCOME)
    
    def test_transaction_to_dict(self):
        """测试to_dict方法"""
        transaction = Transaction(
            id=1,
            amount=100.0,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15',
            note='测试',
            user_id='test'
        )
        
        result = transaction.to_dict()
        
        self.assertIsInstance(result, dict)
        self.assertEqual(result['id'], 1)
        self.assertEqual(result['amount'], 100.0)
        self.assertEqual(result['type'], 'income')
        self.assertEqual(result['category'], '工资')
        self.assertEqual(result['date'], '2024-01-15')
        self.assertEqual(result['note'], '测试')
        self.assertEqual(result['user_id'], 'test')
    
    def test_transaction_from_dict(self):
        """测试from_dict方法"""
        data = {
            'id': 1,
            'amount': 200.0,
            'type': 'expense',
            'category': '餐饮',
            'date': '2024-01-16',
            'note': '午餐',
            'user_id': 'test',
            'created_at': '2024-01-16T10:00:00',
            'updated_at': '2024-01-16T10:00:00'
        }
        
        transaction = Transaction.from_dict(data)
        
        self.assertEqual(transaction.id, 1)
        self.assertEqual(transaction.amount, 200.0)
        self.assertEqual(transaction.type, TransactionType.EXPENSE)
        self.assertEqual(transaction.category, '餐饮')
        self.assertEqual(transaction.date, '2024-01-16')
        self.assertEqual(transaction.note, '午餐')
    
    def test_transaction_to_json(self):
        """测试to_json方法"""
        transaction = Transaction(
            id=1,
            amount=100.0,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15',
            note='测试',
            user_id='test'
        )
        
        json_str = transaction.to_json()
        
        self.assertIsInstance(json_str, str)
        data = json.loads(json_str)
        self.assertEqual(data['amount'], 100.0)
        self.assertEqual(data['type'], 'income')
    
    def test_transaction_from_json(self):
        """测试from_json方法"""
        json_str = '{"id": 1, "amount": 300.0, "type": "expense", "category": "交通", "date": "2024-01-17", "note": "打车", "user_id": "test", "created_at": "2024-01-17T10:00:00", "updated_at": "2024-01-17T10:00:00"}'
        
        transaction = Transaction.from_json(json_str)
        
        self.assertEqual(transaction.id, 1)
        self.assertEqual(transaction.amount, 300.0)
        self.assertEqual(transaction.type, TransactionType.EXPENSE)
        self.assertEqual(transaction.category, '交通')
    
    def test_transaction_datetime_fields(self):
        """测试日期时间字段自动生成"""
        before = datetime.now()
        transaction = Transaction()
        after = datetime.now()
        
        created_at = datetime.fromisoformat(transaction.created_at)
        updated_at = datetime.fromisoformat(transaction.updated_at)
        
        self.assertGreaterEqual(created_at.replace(microsecond=0), before.replace(microsecond=0))
        self.assertLessEqual(created_at.replace(microsecond=0), after.replace(microsecond=0) + timedelta(seconds=1))
        self.assertGreaterEqual(updated_at.replace(microsecond=0), before.replace(microsecond=0))
        self.assertLessEqual(updated_at.replace(microsecond=0), after.replace(microsecond=0) + timedelta(seconds=1))


class TestUser(unittest.TestCase):
    """User 类测试"""
    
    def test_user_creation(self):
        """测试用户创建"""
        user = User(
            username='testuser',
            password_hash='hashed_password',
            role='user',
            permissions=['read', 'write']
        )
        
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.password_hash, 'hashed_password')
        self.assertEqual(user.role, 'user')
        self.assertEqual(user.permissions, ['read', 'write'])
        self.assertTrue(user.is_active)
    
    def test_user_to_dict(self):
        """测试用户to_dict方法"""
        user = User(
            username='testuser',
            password_hash='hash',
            role='admin',
            permissions=['read', 'write', 'delete']
        )
        
        result = user.to_dict()
        
        self.assertEqual(result['username'], 'testuser')
        self.assertEqual(result['password_hash'], 'hash')
        self.assertEqual(result['role'], 'admin')
        self.assertEqual(result['permissions'], ['read', 'write', 'delete'])
    
    def test_user_from_dict(self):
        """测试用户from_dict方法"""
        data = {
            'username': 'admin',
            'password_hash': 'admin_hash',
            'role': 'admin',
            'permissions': ['read', 'write', 'delete', 'export', 'manage_users'],
            'created_at': '2024-01-01T00:00:00',
            'last_login': '2024-01-15T10:00:00',
            'is_active': True
        }
        
        user = User.from_dict(data)
        
        self.assertEqual(user.username, 'admin')
        self.assertEqual(user.role, 'admin')
        self.assertEqual(len(user.permissions), 5)
    
    def test_user_has_permission_admin(self):
        """测试管理员权限检查"""
        user = User(
            username='admin',
            password_hash='hash',
            role='admin',
            permissions=['read']
        )
        
        self.assertTrue(user.has_permission(Permission.READ))
        self.assertTrue(user.has_permission(Permission.WRITE))
        self.assertTrue(user.has_permission(Permission.DELETE))
        self.assertTrue(user.has_permission(Permission.MANAGE_USERS))
    
    def test_user_has_permission_regular(self):
        """测试普通用户权限检查"""
        user = User(
            username='user',
            password_hash='hash',
            role='user',
            permissions=['read', 'write', 'export']
        )
        
        self.assertTrue(user.has_permission(Permission.READ))
        self.assertTrue(user.has_permission(Permission.WRITE))
        self.assertTrue(user.has_permission(Permission.EXPORT))
        self.assertFalse(user.has_permission(Permission.DELETE))
        self.assertFalse(user.has_permission(Permission.MANAGE_USERS))


class TestCategory(unittest.TestCase):
    """Category 类测试"""
    
    def test_category_creation(self):
        """测试分类创建"""
        category = Category(
            name='餐饮',
            type=TransactionType.EXPENSE,
            description='饮食相关支出'
        )
        
        self.assertEqual(category.name, '餐饮')
        self.assertEqual(category.type, TransactionType.EXPENSE)
        self.assertEqual(category.description, '饮食相关支出')
        self.assertIsNone(category.budget_limit)
    
    def test_category_with_budget(self):
        """测试带预算的分类"""
        category = Category(
            name='餐饮',
            type=TransactionType.EXPENSE,
            budget_limit=2000.0
        )
        
        self.assertEqual(category.budget_limit, 2000.0)
    
    def test_category_type_conversion(self):
        """测试分类类型转换"""
        category = Category(
            name='工资',
            type='income'
        )
        
        self.assertEqual(category.type, TransactionType.INCOME)
    
    def test_category_to_dict(self):
        """测试分类to_dict方法"""
        category = Category(
            name='餐饮',
            type=TransactionType.EXPENSE,
            description='饮食',
            budget_limit=1000.0
        )
        
        result = category.to_dict()
        
        self.assertEqual(result['name'], '餐饮')
        self.assertEqual(result['type'], 'expense')
        self.assertEqual(result['budget_limit'], 1000.0)


class TestMonthlyReport(unittest.TestCase):
    """MonthlyReport 类测试"""
    
    def test_monthly_report_creation(self):
        """测试月度报表创建"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000.0,
            total_expense=8000.0,
            transaction_count=50
        )
        
        self.assertEqual(report.year_month, '2024-01')
        self.assertEqual(report.total_income, 10000.0)
        self.assertEqual(report.total_expense, 8000.0)
        self.assertEqual(report.balance, 2000.0)
        self.assertEqual(report.transaction_count, 50)
    
    def test_monthly_report_balance_calculation(self):
        """测试结余计算"""
        report = MonthlyReport(
            year_month='2024-02',
            total_income=5000.0,
            total_expense=6000.0
        )
        
        self.assertEqual(report.balance, -1000.0)
    
    def test_monthly_report_to_dict(self):
        """测试月度报表to_dict方法"""
        report = MonthlyReport(
            year_month='2024-03',
            total_income=10000.0,
            total_expense=8000.0,
            category_breakdown={'income': {'工资': 10000.0}, 'expense': {'餐饮': 3000.0}},
            transaction_count=30
        )
        
        result = report.to_dict()
        
        self.assertEqual(result['year_month'], '2024-03')
        self.assertEqual(result['balance'], 2000.0)
        self.assertIn('income', result['category_breakdown'])


class TestAnnualReport(unittest.TestCase):
    """AnnualReport 类测试"""
    
    def test_annual_report_creation(self):
        """测试年度报表创建"""
        report = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=96000.0
        )
        
        self.assertEqual(report.year, 2024)
        self.assertEqual(report.total_income, 120000.0)
        self.assertEqual(report.total_expense, 96000.0)
        self.assertEqual(report.balance, 24000.0)
    
    def test_annual_report_with_monthly_data(self):
        """测试带月度数据的年度报表"""
        monthly_reports = [
            MonthlyReport(year_month='2024-01', total_income=10000.0, total_expense=8000.0),
            MonthlyReport(year_month='2024-02', total_income=11000.0, total_expense=8500.0),
        ]
        
        report = AnnualReport(
            year=2024,
            monthly_data=monthly_reports
        )
        
        self.assertEqual(len(report.monthly_data), 2)
    
    def test_annual_report_to_dict(self):
        """测试年度报表to_dict方法"""
        report = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=96000.0,
            top_categories={'income': [('工资', 100000.0)], 'expense': [('餐饮', 30000.0)]}
        )
        
        result = report.to_dict()
        
        self.assertEqual(result['year'], 2024)
        self.assertEqual(result['balance'], 24000.0)
        self.assertIn('monthly_data', result)
        self.assertIn('top_categories', result)


class TestQueryFilter(unittest.TestCase):
    """QueryFilter 类测试"""
    
    def test_query_filter_creation(self):
        """测试查询过滤器创建"""
        filter_obj = QueryFilter()
        
        self.assertEqual(filter_obj.conditions, {})
    
    def test_query_filter_by_date_range(self):
        """测试按日期范围过滤"""
        filter_obj = QueryFilter().by_date_range('2024-01-01', '2024-01-31')
        
        self.assertIn('date_range', filter_obj.conditions)
        self.assertEqual(filter_obj.conditions['date_range'], ('2024-01-01', '2024-01-31'))
    
    def test_query_filter_by_type(self):
        """测试按类型过滤"""
        filter_obj = QueryFilter().by_type(TransactionType.INCOME)
        
        self.assertIn('type', filter_obj.conditions)
        self.assertEqual(filter_obj.conditions['type'], TransactionType.INCOME)
    
    def test_query_filter_by_category(self):
        """测试按分类过滤"""
        filter_obj = QueryFilter().by_category('餐饮')
        
        self.assertIn('category', filter_obj.conditions)
        self.assertEqual(filter_obj.conditions['category'], '餐饮')
    
    def test_query_filter_by_amount_range(self):
        """测试按金额范围过滤"""
        filter_obj = QueryFilter().by_amount_range(100.0, 1000.0)
        
        self.assertIn('amount_range', filter_obj.conditions)
        self.assertEqual(filter_obj.conditions['amount_range'], (100.0, 1000.0))
    
    def test_query_filter_by_user(self):
        """测试按用户过滤"""
        filter_obj = QueryFilter().by_user('test_user')
        
        self.assertIn('user_id', filter_obj.conditions)
        self.assertEqual(filter_obj.conditions['user_id'], 'test_user')
    
    def test_query_filter_chaining(self):
        """测试过滤器链式调用"""
        filter_obj = (QueryFilter()
                     .by_date_range('2024-01-01', '2024-01-31')
                     .by_type(TransactionType.EXPENSE)
                     .by_category('餐饮'))
        
        self.assertEqual(len(filter_obj.conditions), 3)
        self.assertIn('date_range', filter_obj.conditions)
        self.assertIn('type', filter_obj.conditions)
        self.assertIn('category', filter_obj.conditions)
    
    def test_query_filter_build(self):
        """测试构建查询条件"""
        filter_obj = QueryFilter().by_category('餐饮')
        conditions = filter_obj.build()
        
        self.assertIsInstance(conditions, dict)
        self.assertEqual(conditions['category'], '餐饮')
        
        conditions['new_key'] = 'new_value'
        self.assertNotIn('new_key', filter_obj.conditions)


if __name__ == '__main__':
    unittest.main()
