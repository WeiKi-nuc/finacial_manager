"""
单元测试 - 数据模型层 (models.py)

测试范围:
- Transaction 类
- User 类
- Category 类
- MonthlyReport 类
- AnnualReport 类
- QueryFilter 类
- 枚举类 (TransactionType, Permission)
"""

import unittest
import json
from datetime import datetime
from dataclasses import asdict

from models import (
    Transaction, User, Category, MonthlyReport, AnnualReport,
    QueryFilter, TransactionType, Permission
)


class TestTransactionType(unittest.TestCase):
    """测试交易类型枚举"""

    def test_enum_values(self):
        """测试枚举值正确性"""
        self.assertEqual(TransactionType.INCOME.value, 'income')
        self.assertEqual(TransactionType.EXPENSE.value, 'expense')

    def test_enum_from_string(self):
        """测试从字符串创建枚举"""
        self.assertEqual(TransactionType('income'), TransactionType.INCOME)
        self.assertEqual(TransactionType('expense'), TransactionType.EXPENSE)

    def test_enum_comparison(self):
        """测试枚举比较"""
        self.assertTrue(TransactionType.INCOME == TransactionType.INCOME)
        self.assertFalse(TransactionType.INCOME == TransactionType.EXPENSE)


class TestPermission(unittest.TestCase):
    """测试权限枚举"""

    def test_permission_values(self):
        """测试权限值完整性"""
        expected_permissions = ['read', 'write', 'delete', 'export', 'manage_users']
        actual_permissions = [p.value for p in Permission]
        self.assertEqual(sorted(actual_permissions), sorted(expected_permissions))

    def test_all_permissions_exist(self):
        """测试所有权限枚举存在"""
        self.assertIsNotNone(Permission.READ)
        self.assertIsNotNone(Permission.WRITE)
        self.assertIsNotNone(Permission.DELETE)
        self.assertIsNotNone(Permission.EXPORT)
        self.assertIsNotNone(Permission.MANAGE_USERS)


class TestTransaction(unittest.TestCase):
    """测试交易记录模型"""

    def setUp(self):
        """设置测试数据"""
        self.valid_transaction_data = {
            "amount": 1000.00,
            "type": TransactionType.INCOME,
            "category": "工资",
            "date": "2024-01-15",
            "note": "测试收入",
            "user_id": "test_user"
        }

    def test_create_transaction(self):
        """测试创建交易记录"""
        t = Transaction(**self.valid_transaction_data)
        self.assertEqual(t.amount, 1000.00)
        self.assertEqual(t.type, TransactionType.INCOME)
        self.assertEqual(t.category, "工资")
        self.assertEqual(t.date, "2024-01-15")
        self.assertEqual(t.note, "测试收入")
        self.assertEqual(t.user_id, "test_user")

    def test_default_values(self):
        """测试默认值"""
        t = Transaction()
        self.assertIsNone(t.id)
        self.assertEqual(t.amount, 0.0)
        self.assertEqual(t.type, TransactionType.EXPENSE)
        self.assertEqual(t.category, "")
        self.assertEqual(t.note, "")
        self.assertEqual(t.user_id, "default")

    def test_post_init_type_conversion(self):
        """测试 __post_init__ 类型转换"""
        # 字符串类型转换
        t = Transaction(type="income", amount="500.50")
        self.assertEqual(t.type, TransactionType.INCOME)
        self.assertEqual(t.amount, 500.50)

        # 已经是枚举类型
        t2 = Transaction(type=TransactionType.EXPENSE, amount=100)
        self.assertEqual(t2.type, TransactionType.EXPENSE)
        self.assertEqual(t2.amount, 100.0)

    def test_to_dict(self):
        """测试转换为字典"""
        t = Transaction(**self.valid_transaction_data)
        data = t.to_dict()
        self.assertEqual(data['amount'], 1000.00)
        self.assertEqual(data['type'], 'income')
        self.assertEqual(data['category'], "工资")
        self.assertIn('created_at', data)
        self.assertIn('updated_at', data)

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            "id": 1,
            "amount": 2000.00,
            "type": "expense",
            "category": "餐饮",
            "date": "2024-01-20",
            "note": "午餐",
            "user_id": "user1"
        }
        t = Transaction.from_dict(data)
        self.assertEqual(t.id, 1)
        self.assertEqual(t.amount, 2000.00)
        self.assertEqual(t.type, TransactionType.EXPENSE)
        self.assertEqual(t.category, "餐饮")

    def test_from_dict_with_enum(self):
        """测试从字典创建（枚举类型）"""
        data = {
            "amount": 100.00,
            "type": TransactionType.INCOME,
            "category": "奖金"
        }
        t = Transaction.from_dict(data)
        self.assertEqual(t.type, TransactionType.INCOME)

    def test_to_json(self):
        """测试转换为JSON"""
        t = Transaction(**self.valid_transaction_data)
        json_str = t.to_json()
        self.assertIsInstance(json_str, str)
        # 验证可以解析
        parsed = json.loads(json_str)
        self.assertEqual(parsed['amount'], 1000.00)
        self.assertEqual(parsed['type'], 'income')

    def test_from_json(self):
        """测试从JSON创建"""
        json_str = '{"amount": 500.00, "type": "expense", "category": "交通"}'
        t = Transaction.from_json(json_str)
        self.assertEqual(t.amount, 500.00)
        self.assertEqual(t.type, TransactionType.EXPENSE)
        self.assertEqual(t.category, "交通")

    def test_round_trip_dict(self):
        """测试字典转换的往返一致性"""
        original = Transaction(**self.valid_transaction_data)
        data = original.to_dict()
        restored = Transaction.from_dict(data)
        self.assertEqual(original.amount, restored.amount)
        self.assertEqual(original.type, restored.type)
        self.assertEqual(original.category, restored.category)

    def test_round_trip_json(self):
        """测试JSON转换的往返一致性"""
        original = Transaction(**self.valid_transaction_data)
        json_str = original.to_json()
        restored = Transaction.from_json(json_str)
        self.assertEqual(original.amount, restored.amount)
        self.assertEqual(original.type, restored.type)
        self.assertEqual(original.category, restored.category)


class TestUser(unittest.TestCase):
    """测试用户模型"""

    def setUp(self):
        """设置测试数据"""
        self.valid_user_data = {
            "username": "testuser",
            "password_hash": "abc123hash",
            "role": "user",
            "permissions": ["read", "write"]
        }

    def test_create_user(self):
        """测试创建用户"""
        u = User(**self.valid_user_data)
        self.assertEqual(u.username, "testuser")
        self.assertEqual(u.password_hash, "abc123hash")
        self.assertEqual(u.role, "user")
        self.assertEqual(u.permissions, ["read", "write"])
        self.assertTrue(u.is_active)

    def test_default_values(self):
        """测试默认值"""
        u = User(username="test", password_hash="hash")
        self.assertEqual(u.role, "user")
        self.assertEqual(u.permissions, [])
        self.assertIsNone(u.last_login)
        self.assertTrue(u.is_active)

    def test_to_dict(self):
        """测试转换为字典"""
        u = User(**self.valid_user_data)
        data = u.to_dict()
        self.assertEqual(data['username'], "testuser")
        self.assertEqual(data['role'], "user")
        self.assertEqual(data['permissions'], ["read", "write"])

    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            "username": "admin",
            "password_hash": "adminhash",
            "role": "admin",
            "permissions": ["read", "write", "delete"],
            "is_active": False
        }
        u = User.from_dict(data)
        self.assertEqual(u.username, "admin")
        self.assertEqual(u.role, "admin")
        self.assertFalse(u.is_active)

    def test_has_permission_with_explicit_permission(self):
        """测试显式权限检查"""
        u = User(username="test", password_hash="hash",
                 permissions=["read", "write"])
        self.assertTrue(u.has_permission(Permission.READ))
        self.assertTrue(u.has_permission(Permission.WRITE))
        self.assertFalse(u.has_permission(Permission.DELETE))

    def test_has_permission_with_admin_role(self):
        """测试管理员角色拥有所有权限"""
        u = User(username="admin", password_hash="hash",
                 role="admin", permissions=[])
        self.assertTrue(u.has_permission(Permission.READ))
        self.assertTrue(u.has_permission(Permission.WRITE))
        self.assertTrue(u.has_permission(Permission.DELETE))
        self.assertTrue(u.has_permission(Permission.MANAGE_USERS))

    def test_has_permission_with_enum(self):
        """测试使用Permission枚举检查权限"""
        u = User(username="test", password_hash="hash",
                 permissions=[Permission.EXPORT.value])
        self.assertTrue(u.has_permission(Permission.EXPORT))


class TestCategory(unittest.TestCase):
    """测试分类模型"""

    def test_create_category(self):
        """测试创建分类"""
        c = Category(name="餐饮", type=TransactionType.EXPENSE,
                     description="日常餐饮", budget_limit=2000.0)
        self.assertEqual(c.name, "餐饮")
        self.assertEqual(c.type, TransactionType.EXPENSE)
        self.assertEqual(c.description, "日常餐饮")
        self.assertEqual(c.budget_limit, 2000.0)

    def test_post_init_type_conversion(self):
        """测试类型转换"""
        c = Category(name="工资", type="income")
        self.assertEqual(c.type, TransactionType.INCOME)

    def test_to_dict(self):
        """测试转换为字典"""
        c = Category(name="交通", type=TransactionType.EXPENSE)
        data = c.to_dict()
        self.assertEqual(data['name'], "交通")
        self.assertEqual(data['type'], "expense")


class TestMonthlyReport(unittest.TestCase):
    """测试月度报表模型"""

    def test_create_report(self):
        """测试创建报表"""
        r = MonthlyReport(
            year_month="2024-01",
            total_income=10000.0,
            total_expense=5000.0
        )
        self.assertEqual(r.year_month, "2024-01")
        self.assertEqual(r.total_income, 10000.0)
        self.assertEqual(r.total_expense, 5000.0)

    def test_balance_calculation(self):
        """测试结余自动计算"""
        r = MonthlyReport(
            year_month="2024-01",
            total_income=10000.0,
            total_expense=5000.0
        )
        self.assertEqual(r.balance, 5000.0)

    def test_negative_balance(self):
        """测试负结余"""
        r = MonthlyReport(
            year_month="2024-01",
            total_income=3000.0,
            total_expense=5000.0
        )
        self.assertEqual(r.balance, -2000.0)

    def test_to_dict(self):
        """测试转换为字典"""
        r = MonthlyReport(
            year_month="2024-01",
            total_income=10000.0,
            total_expense=5000.0,
            category_breakdown={"income": {"工资": 10000}, "expense": {"餐饮": 2000}}
        )
        data = r.to_dict()
        self.assertEqual(data['year_month'], "2024-01")
        self.assertEqual(data['balance'], 5000.0)
        self.assertIn('category_breakdown', data)


class TestAnnualReport(unittest.TestCase):
    """测试年度报表模型"""

    def test_create_report(self):
        """测试创建报表"""
        r = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=60000.0
        )
        self.assertEqual(r.year, 2024)
        self.assertEqual(r.total_income, 120000.0)
        self.assertEqual(r.total_expense, 60000.0)

    def test_balance_calculation(self):
        """测试结余自动计算"""
        r = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=60000.0
        )
        self.assertEqual(r.balance, 60000.0)

    def test_to_dict(self):
        """测试转换为字典"""
        monthly_data = [
            MonthlyReport(year_month="2024-01", total_income=10000, total_expense=5000)
        ]
        r = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=60000.0,
            monthly_data=monthly_data,
            top_categories={"income": [("工资", 100000)]}
        )
        data = r.to_dict()
        self.assertEqual(data['year'], 2024)
        self.assertEqual(len(data['monthly_data']), 1)
        self.assertIn('top_categories', data)


class TestQueryFilter(unittest.TestCase):
    """测试查询过滤器"""

    def setUp(self):
        """设置测试环境"""
        self.filter = QueryFilter()

    def test_by_date_range(self):
        """测试日期范围过滤"""
        result = self.filter.by_date_range("2024-01-01", "2024-01-31")
        self.assertIsInstance(result, QueryFilter)
        self.assertEqual(self.filter.conditions['date_range'], ("2024-01-01", "2024-01-31"))

    def test_by_type(self):
        """测试类型过滤"""
        result = self.filter.by_type(TransactionType.INCOME)
        self.assertIsInstance(result, QueryFilter)
        self.assertEqual(self.filter.conditions['type'], TransactionType.INCOME)

    def test_by_category(self):
        """测试分类过滤"""
        result = self.filter.by_category("餐饮")
        self.assertIsInstance(result, QueryFilter)
        self.assertEqual(self.filter.conditions['category'], "餐饮")

    def test_by_amount_range(self):
        """测试金额范围过滤"""
        result = self.filter.by_amount_range(100.0, 1000.0)
        self.assertIsInstance(result, QueryFilter)
        self.assertEqual(self.filter.conditions['amount_range'], (100.0, 1000.0))

    def test_by_user(self):
        """测试用户过滤"""
        result = self.filter.by_user("test_user")
        self.assertIsInstance(result, QueryFilter)
        self.assertEqual(self.filter.conditions['user_id'], "test_user")

    def test_chaining(self):
        """测试链式调用"""
        result = (self.filter
                 .by_date_range("2024-01-01", "2024-01-31")
                 .by_type(TransactionType.EXPENSE)
                 .by_category("餐饮"))
        self.assertIsInstance(result, QueryFilter)
        self.assertEqual(len(self.filter.conditions), 3)

    def test_build(self):
        """测试构建查询条件"""
        self.filter.by_date_range("2024-01-01", "2024-01-31").by_type(TransactionType.INCOME)
        conditions = self.filter.build()
        self.assertEqual(len(conditions), 2)
        self.assertIsInstance(conditions, dict)

    def test_build_returns_copy(self):
        """测试build返回副本"""
        self.filter.by_category("餐饮")
        conditions1 = self.filter.build()
        conditions2 = self.filter.build()
        conditions1['new_key'] = 'value'
        self.assertNotIn('new_key', conditions2)


if __name__ == '__main__':
    unittest.main()
