"""
数据模型层单元测试
"""
import pytest
import json
from datetime import datetime
import sys
sys.path.insert(0, '.')

from models import (
    Transaction, TransactionType, User, Category,
    MonthlyReport, AnnualReport, QueryFilter, Permission
)


class TestTransactionType:
    """测试TransactionType枚举"""
    
    def test_enum_values(self):
        """测试枚举值"""
        assert TransactionType.INCOME.value == 'income'
        assert TransactionType.EXPENSE.value == 'expense'
    
    def test_enum_conversion(self):
        """测试字符串转枚举"""
        assert TransactionType('income') == TransactionType.INCOME
        assert TransactionType('expense') == TransactionType.EXPENSE
    
    def test_invalid_enum_value(self):
        """测试无效枚举值"""
        with pytest.raises(ValueError):
            TransactionType('invalid')


class TestPermission:
    """测试Permission枚举"""
    
    def test_permission_values(self):
        """测试权限枚举值"""
        assert Permission.READ.value == 'read'
        assert Permission.WRITE.value == 'write'
        assert Permission.DELETE.value == 'delete'
        assert Permission.EXPORT.value == 'export'
        assert Permission.MANAGE_USERS.value == 'manage_users'
    
    def test_permission_completeness(self):
        """测试权限完整性"""
        expected_permissions = ['read', 'write', 'delete', 'export', 'manage_users']
        actual_permissions = [p.value for p in Permission]
        assert set(actual_permissions) == set(expected_permissions)


class TestTransaction:
    """测试Transaction类"""
    
    def test_create_transaction(self):
        """测试创建交易记录"""
        transaction = Transaction(
            amount=100.50,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15',
            note='测试工资'
        )
        assert transaction.amount == 100.50
        assert transaction.type == TransactionType.INCOME
        assert transaction.category == '工资'
        assert transaction.date == '2024-01-15'
        assert transaction.note == '测试工资'
    
    def test_default_values(self):
        """测试默认值"""
        transaction = Transaction()
        assert transaction.amount == 0.0
        assert transaction.type == TransactionType.EXPENSE
        assert transaction.category == ''
        assert transaction.id is None
    
    def test_post_init_type_conversion(self):
        """测试__post_init__类型转换"""
        # 字符串类型转换
        transaction = Transaction(type='income')
        assert transaction.type == TransactionType.INCOME
        
        # 字符串金额转换
        transaction = Transaction(amount='100.50')
        assert transaction.amount == 100.50
    
    def test_to_dict(self):
        """测试to_dict方法"""
        transaction = Transaction(
            id=1,
            amount=100.50,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-01-15'
        )
        data = transaction.to_dict()
        assert data['id'] == 1
        assert data['amount'] == 100.50
        assert data['type'] == 'expense'
        assert data['category'] == '餐饮'
    
    def test_from_dict(self):
        """测试from_dict方法"""
        data = {
            'id': 1,
            'amount': 100.50,
            'type': 'income',
            'category': '工资',
            'date': '2024-01-15',
            'extra_field': 'should_be_ignored'
        }
        transaction = Transaction.from_dict(data)
        assert transaction.id == 1
        assert transaction.amount == 100.50
        assert transaction.type == TransactionType.INCOME
        assert transaction.category == '工资'
    
    def test_to_json(self):
        """测试to_json方法"""
        transaction = Transaction(
            amount=100.50,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15'
        )
        json_str = transaction.to_json()
        assert isinstance(json_str, str)
        data = json.loads(json_str)
        assert data['amount'] == 100.50
        assert data['type'] == 'income'
    
    def test_from_json(self):
        """测试from_json方法"""
        json_str = '{"amount": 100.50, "type": "income", "category": "工资", "date": "2024-01-15"}'
        transaction = Transaction.from_json(json_str)
        assert transaction.amount == 100.50
        assert transaction.type == TransactionType.INCOME
        assert transaction.category == '工资'


class TestUser:
    """测试User类"""
    
    def test_create_user(self):
        """测试创建用户"""
        user = User(
            username='testuser',
            password_hash='hashed_password',
            role='user',
            permissions=['read', 'write']
        )
        assert user.username == 'testuser'
        assert user.password_hash == 'hashed_password'
        assert user.role == 'user'
        assert user.permissions == ['read', 'write']
        assert user.is_active == True
    
    def test_to_dict(self):
        """测试to_dict方法"""
        user = User(
            username='testuser',
            password_hash='hashed_password',
            role='admin'
        )
        data = user.to_dict()
        assert data['username'] == 'testuser'
        assert data['role'] == 'admin'
    
    def test_from_dict(self):
        """测试from_dict方法"""
        data = {
            'username': 'testuser',
            'password_hash': 'hashed_password',
            'role': 'user',
            'permissions': ['read', 'write'],
            'extra_field': 'should_be_ignored'
        }
        user = User.from_dict(data)
        assert user.username == 'testuser'
        assert user.role == 'user'
        assert user.permissions == ['read', 'write']
    
    def test_has_permission(self):
        """测试权限检查"""
        # 普通用户权限
        user = User(
            username='testuser',
            password_hash='hash',
            role='user',
            permissions=['read', 'write']
        )
        assert user.has_permission(Permission.READ) == True
        assert user.has_permission(Permission.WRITE) == True
        assert user.has_permission(Permission.DELETE) == False
        
        # 管理员拥有所有权限
        admin = User(
            username='admin',
            password_hash='hash',
            role='admin',
            permissions=[]
        )
        assert admin.has_permission(Permission.MANAGE_USERS) == True
        assert admin.has_permission(Permission.DELETE) == True


class TestCategory:
    """测试Category类"""
    
    def test_create_category(self):
        """测试创建分类"""
        category = Category(
            name='餐饮',
            type=TransactionType.EXPENSE,
            description='日常餐饮支出',
            budget_limit=2000.0
        )
        assert category.name == '餐饮'
        assert category.type == TransactionType.EXPENSE
        assert category.budget_limit == 2000.0
    
    def test_post_init_type_conversion(self):
        """测试类型转换"""
        category = Category(name='工资', type='income')
        assert category.type == TransactionType.INCOME
    
    def test_to_dict(self):
        """测试to_dict方法"""
        category = Category(name='工资', type=TransactionType.INCOME)
        data = category.to_dict()
        assert data['name'] == '工资'
        assert data['type'] == 'income'


class TestMonthlyReport:
    """测试MonthlyReport类"""
    
    def test_create_monthly_report(self):
        """测试创建月度报表"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000.0,
            total_expense=5000.0,
            transaction_count=50
        )
        assert report.year_month == '2024-01'
        assert report.total_income == 10000.0
        assert report.total_expense == 5000.0
        assert report.balance == 5000.0  # 自动计算
    
    def test_balance_calculation(self):
        """测试结余计算"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=8000.0,
            total_expense=6000.0
        )
        assert report.balance == 2000.0
        
        # 支出大于收入时结余为负
        report2 = MonthlyReport(
            year_month='2024-02',
            total_income=5000.0,
            total_expense=7000.0
        )
        assert report2.balance == -2000.0


class TestAnnualReport:
    """测试AnnualReport类"""
    
    def test_create_annual_report(self):
        """测试创建年度报表"""
        report = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=60000.0
        )
        assert report.year == 2024
        assert report.total_income == 120000.0
        assert report.total_expense == 60000.0
        assert report.balance == 60000.0
    
    def test_to_dict_with_monthly_data(self):
        """测试包含月度数据的to_dict"""
        monthly1 = MonthlyReport('2024-01', 10000, 5000)
        monthly2 = MonthlyReport('2024-02', 11000, 5500)
        
        report = AnnualReport(
            year=2024,
            total_income=21000.0,
            total_expense=10500.0,
            monthly_data=[monthly1, monthly2]
        )
        
        data = report.to_dict()
        assert len(data['monthly_data']) == 2
        assert data['monthly_data'][0]['year_month'] == '2024-01'
        assert data['year'] == 2024


class TestQueryFilter:
    """测试QueryFilter类"""
    
    def test_create_filter(self):
        """测试创建过滤器"""
        filter_obj = QueryFilter()
        assert filter_obj.conditions == {}
    
    def test_by_date_range(self):
        """测试按日期范围过滤"""
        filter_obj = QueryFilter().by_date_range('2024-01-01', '2024-01-31')
        conditions = filter_obj.build()
        assert conditions['date_range'] == ('2024-01-01', '2024-01-31')
    
    def test_by_type(self):
        """测试按类型过滤"""
        filter_obj = QueryFilter().by_type(TransactionType.INCOME)
        conditions = filter_obj.build()
        assert conditions['type'] == TransactionType.INCOME
    
    def test_by_category(self):
        """测试按分类过滤"""
        filter_obj = QueryFilter().by_category('餐饮')
        conditions = filter_obj.build()
        assert conditions['category'] == '餐饮'
    
    def test_by_amount_range(self):
        """测试按金额范围过滤"""
        filter_obj = QueryFilter().by_amount_range(100, 1000)
        conditions = filter_obj.build()
        assert conditions['amount_range'] == (100, 1000)
    
    def test_by_user(self):
        """测试按用户过滤"""
        filter_obj = QueryFilter().by_user('admin')
        conditions = filter_obj.build()
        assert conditions['user_id'] == 'admin'
    
    def test_chained_filters(self):
        """测试链式调用"""
        filter_obj = QueryFilter()\
            .by_date_range('2024-01-01', '2024-12-31')\
            .by_type(TransactionType.EXPENSE)\
            .by_category('餐饮')
        
        conditions = filter_obj.build()
        assert len(conditions) == 3
        assert 'date_range' in conditions
        assert 'type' in conditions
        assert 'category' in conditions
