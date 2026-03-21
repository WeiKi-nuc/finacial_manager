"""
数据处理层集成测试
"""
import pytest
import sqlite3
import os
import sys
sys.path.insert(0, '.')

from data_manager import (
    DatabaseManager, TransactionManager, UserManager,
    ReportManager, FinanceManager
)
from models import Transaction, TransactionType, User, QueryFilter, MonthlyReport
from utils import ValidationError, AuthenticationError


class TestDatabaseManager:
    """测试DatabaseManager"""
    
    def test_init_database(self, db_manager):
        """测试数据库初始化和表创建"""
        with db_manager._get_connection() as conn:
            cursor = conn.cursor()
            
            # 检查表是否存在
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row['name'] for row in cursor.fetchall()]
            
            assert 'transactions' in tables
            assert 'users' in tables
            assert 'budgets' in tables
    
    def test_connection_context_manager(self, db_manager):
        """测试连接上下文管理器"""
        with db_manager._get_connection() as conn:
            assert isinstance(conn, sqlite3.Connection)
            # 验证连接有效
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            assert cursor.fetchone()[0] == 1
    
    def test_transaction_rollback(self, temp_db_path):
        """测试事务回滚机制"""
        db_manager = DatabaseManager(temp_db_path)
        
        with pytest.raises(Exception):
            with db_manager._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password_hash, salt, role, created_at) VALUES (?, ?, ?, ?, ?)",
                             ('testuser', 'hash', 'salt', 'user', '2024-01-01'))
                # 触发异常导致回滚
                raise Exception("Test rollback")
        
        # 验证数据未被提交
        with db_manager._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users WHERE username = 'testuser'")
            assert cursor.fetchone() is None
    
    def test_default_users_initialized(self, db_manager):
        """测试默认用户初始化"""
        with db_manager._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users")
            users = [row['username'] for row in cursor.fetchall()]
            
            assert 'admin' in users
            assert 'user' in users


class TestTransactionManager:
    """测试TransactionManager"""
    
    def test_add_transaction_income(self, logged_in_manager):
        """测试添加收入记录"""
        transaction = Transaction(
            amount=1000.00,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-01-15',
            note='测试工资',
            user_id=logged_in_manager.current_user.username
        )
        
        trans_id = logged_in_manager.transactions.add_transaction(transaction)
        assert trans_id is not None
        assert trans_id > 0
        
        # 验证数据
        saved = logged_in_manager.transactions.get_transaction_by_id(trans_id)
        assert saved is not None
        assert saved.amount == 1000.00
        assert saved.type == TransactionType.INCOME
        assert saved.category == '工资'
    
    def test_add_transaction_expense(self, logged_in_manager):
        """测试添加支出记录"""
        transaction = Transaction(
            amount=50.50,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-01-16',
            note='测试支出',
            user_id=logged_in_manager.current_user.username
        )
        
        trans_id = logged_in_manager.transactions.add_transaction(transaction)
        assert trans_id is not None
        
        saved = logged_in_manager.transactions.get_transaction_by_id(trans_id)
        assert saved.type == TransactionType.EXPENSE
        assert saved.category == '餐饮'
    
    def test_add_transaction_invalid_data(self, logged_in_manager):
        """测试添加无效数据"""
        # 无效金额
        with pytest.raises(ValidationError):
            transaction = Transaction(
                amount=-100,
                type=TransactionType.INCOME,
                category='工资',
                date='2024-01-15',
                user_id='admin'
            )
            logged_in_manager.transactions.add_transaction(transaction)
        
        # 无效分类
        with pytest.raises(ValidationError):
            transaction = Transaction(
                amount=100,
                type=TransactionType.INCOME,
                category='无效分类',
                date='2024-01-15',
                user_id='admin'
            )
            logged_in_manager.transactions.add_transaction(transaction)
    
    def test_update_transaction(self, logged_in_manager, sample_transactions):
        """测试更新交易记录"""
        trans_id = sample_transactions[0]
        
        # 更新金额和备注
        updates = {
            'amount': 2000.00,
            'note': '更新后的备注'
        }
        
        result = logged_in_manager.transactions.update_transaction(trans_id, updates)
        assert result == True
        
        # 验证更新
        updated = logged_in_manager.transactions.get_transaction_by_id(trans_id)
        assert updated.amount == 2000.00
        assert updated.note == '更新后的备注'
    
    def test_delete_transaction(self, logged_in_manager, sample_transactions):
        """测试删除交易记录"""
        trans_id = sample_transactions[0]
        
        # 删除前存在
        assert logged_in_manager.transactions.get_transaction_by_id(trans_id) is not None
        
        # 删除
        result = logged_in_manager.transactions.delete_transaction(trans_id)
        assert result == True
        
        # 删除后不存在
        assert logged_in_manager.transactions.get_transaction_by_id(trans_id) is None
    
    def test_query_transactions_by_date_range(self, logged_in_manager, sample_transactions):
        """测试按日期范围查询"""
        filter_obj = QueryFilter().by_date_range('2024-01-01', '2024-01-31')
        transactions = logged_in_manager.transactions.query_transactions(filter_obj)
        
        assert len(transactions) > 0
        for t in transactions:
            assert '2024-01' in t.date
    
    def test_query_transactions_by_type(self, logged_in_manager, sample_transactions):
        """测试按类型查询"""
        # 查询收入
        filter_obj = QueryFilter().by_type(TransactionType.INCOME)
        income_trans = logged_in_manager.transactions.query_transactions(filter_obj)
        
        for t in income_trans:
            assert t.type == TransactionType.INCOME
        
        # 查询支出
        filter_obj = QueryFilter().by_type(TransactionType.EXPENSE)
        expense_trans = logged_in_manager.transactions.query_transactions(filter_obj)
        
        for t in expense_trans:
            assert t.type == TransactionType.EXPENSE
    
    def test_query_transactions_by_category(self, logged_in_manager, sample_transactions):
        """测试按分类查询"""
        filter_obj = QueryFilter().by_category('工资')
        transactions = logged_in_manager.transactions.query_transactions(filter_obj)
        
        for t in transactions:
            assert t.category == '工资'
    
    def test_get_transactions_by_month(self, logged_in_manager, sample_transactions):
        """测试按月获取交易记录"""
        transactions = logged_in_manager.transactions.get_transactions_by_month('2024-01')
        assert len(transactions) > 0
        
        for t in transactions:
            assert t.date.startswith('2024-01-')
    
    def test_get_all_categories_summary(self, logged_in_manager, sample_transactions):
        """测试分类汇总统计"""
        summary = logged_in_manager.transactions.get_all_categories_summary(
            '2024-01-01', '2024-12-31'
        )
        
        assert 'income' in summary
        assert 'expense' in summary
        assert isinstance(summary['income'], dict)
        assert isinstance(summary['expense'], dict)


class TestUserManager:
    """测试UserManager"""
    
    def test_authenticate_success(self, finance_manager):
        """测试认证成功"""
        user = finance_manager.users.authenticate('admin', 'admin123')
        assert user is not None
        assert user.username == 'admin'
        assert user.role == 'admin'
    
    def test_authenticate_wrong_password(self, finance_manager):
        """测试密码错误"""
        with pytest.raises(AuthenticationError, match='用户名或密码错误'):
            finance_manager.users.authenticate('admin', 'wrongpassword')
    
    def test_authenticate_nonexistent_user(self, finance_manager):
        """测试不存在的用户"""
        with pytest.raises(AuthenticationError, match='用户名或密码错误'):
            finance_manager.users.authenticate('nonexistent', 'password')
    
    def test_create_user(self, finance_manager):
        """测试创建用户"""
        result = finance_manager.users.create_user('newuser', 'password123', 'user')
        assert result == True
        
        # 验证可以登录
        user = finance_manager.users.authenticate('newuser', 'password123')
        assert user is not None
        assert user.username == 'newuser'
    
    def test_create_duplicate_user(self, finance_manager):
        """测试创建重复用户"""
        finance_manager.users.create_user('duplicate', 'password123', 'user')
        
        with pytest.raises(ValidationError, match='已存在'):
            finance_manager.users.create_user('duplicate', 'password123', 'user')
    
    def test_password_encryption(self, finance_manager):
        """测试密码加密验证"""
        # 创建用户
        finance_manager.users.create_user('testuser', 'mypassword', 'user')
        
        # 验证密码正确
        user = finance_manager.users.authenticate('testuser', 'mypassword')
        assert user is not None
        
        # 验证密码错误
        with pytest.raises(AuthenticationError):
            finance_manager.users.authenticate('testuser', 'wrongpassword')


class TestReportManager:
    """测试ReportManager"""
    
    def test_generate_monthly_report(self, logged_in_manager, sample_transactions):
        """测试月度报表生成"""
        report = logged_in_manager.reports.generate_monthly_report('2024-01')
        
        assert isinstance(report, MonthlyReport)
        assert report.year_month == '2024-01'
        assert report.total_income >= 0
        assert report.total_expense >= 0
        assert report.balance == report.total_income - report.total_expense
        assert report.transaction_count > 0
    
    def test_generate_monthly_report_no_data(self, logged_in_manager):
        """测试无数据月份的报表生成"""
        report = logged_in_manager.reports.generate_monthly_report('2099-12')
        
        assert report.total_income == 0
        assert report.total_expense == 0
        assert report.balance == 0
        assert report.transaction_count == 0
    
    def test_monthly_report_category_breakdown(self, logged_in_manager, sample_transactions):
        """测试月度报表分类统计"""
        report = logged_in_manager.reports.generate_monthly_report('2024-01')
        
        assert 'income' in report.category_breakdown
        assert 'expense' in report.category_breakdown
        
        if report.total_income > 0:
            assert len(report.category_breakdown['income']) > 0
        
        if report.total_expense > 0:
            assert len(report.category_breakdown['expense']) > 0
    
    def test_generate_annual_report(self, logged_in_manager, sample_transactions):
        """测试年度报表生成"""
        report = logged_in_manager.reports.generate_annual_report(2024)
        
        assert report.year == 2024
        assert report.total_income >= 0
        assert report.total_expense >= 0
        assert report.balance == report.total_income - report.total_expense
        assert len(report.monthly_data) == 12  # 12个月的数据
    
    def test_annual_report_top_categories(self, logged_in_manager, sample_transactions):
        """测试年度报表TOP分类"""
        report = logged_in_manager.reports.generate_annual_report(2024)
        
        assert 'income' in report.top_categories
        assert 'expense' in report.top_categories
        
        # 验证是排序的
        if report.top_categories['income']:
            amounts = [amt for _, amt in report.top_categories['income']]
            assert amounts == sorted(amounts, reverse=True)
    
    def test_get_trend_analysis(self, logged_in_manager, sample_transactions):
        """测试趋势分析数据计算"""
        trend_data = logged_in_manager.reports.get_trend_analysis(6)
        
        assert 'months' in trend_data
        assert 'income' in trend_data
        assert 'expense' in trend_data
        assert 'balance' in trend_data
        
        assert len(trend_data['months']) == 6
        assert len(trend_data['income']) == 6
        assert len(trend_data['expense']) == 6
        assert len(trend_data['balance']) == 6
        
        # 验证数据类型
        for income in trend_data['income']:
            assert isinstance(income, (int, float))
            assert income >= 0


class TestFinanceManager:
    """测试FinanceManager整合类"""
    
    def test_login_success(self, finance_manager):
        """测试登录成功"""
        result = finance_manager.login('admin', 'admin123')
        assert result == True
        assert finance_manager.current_user is not None
        assert finance_manager.current_user.username == 'admin'
    
    def test_login_failure(self, finance_manager):
        """测试登录失败"""
        result = finance_manager.login('admin', 'wrongpassword')
        assert result == False
        assert finance_manager.current_user is None
    
    def test_logout(self, finance_manager):
        """测试登出"""
        finance_manager.login('admin', 'admin123')
        assert finance_manager.is_authenticated() == True
        
        finance_manager.logout()
        assert finance_manager.is_authenticated() == False
        assert finance_manager.current_user is None
    
    def test_is_authenticated(self, finance_manager):
        """测试认证状态"""
        assert finance_manager.is_authenticated() == False
        
        finance_manager.login('admin', 'admin123')
        assert finance_manager.is_authenticated() == True
    
    def test_has_permission(self, logged_in_manager):
        """测试权限检查"""
        # admin拥有所有权限
        assert logged_in_manager.has_permission('read') == True
        assert logged_in_manager.has_permission('write') == True
        assert logged_in_manager.has_permission('delete') == True
        assert logged_in_manager.has_permission('manage_users') == True
    
    def test_manager_composition(self, finance_manager):
        """测试管理器组合"""
        assert hasattr(finance_manager, 'transactions')
        assert hasattr(finance_manager, 'users')
        assert hasattr(finance_manager, 'reports')
        assert hasattr(finance_manager, 'current_user')
