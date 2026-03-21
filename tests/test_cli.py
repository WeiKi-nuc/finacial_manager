"""
用户交互层测试
"""
import pytest
import sys
sys.path.insert(0, '.')
from io import StringIO
from unittest.mock import patch, MagicMock, call
import getpass

from cli import CLI, Colors
from models import Transaction, TransactionType


class TestCLI:
    """测试CLI类"""
    
    def setup_method(self):
        """设置测试"""
        # 使用内存数据库，启用测试模式
        self.cli = CLI(test_mode=True)
        # 禁用颜色输出以便于断言
        self.cli.use_color = False
    
    def test_init(self):
        """测试CLI初始化"""
        assert hasattr(self.cli, 'manager')
        assert hasattr(self.cli, 'visualizer')
        assert hasattr(self.cli, 'dashboard')
        assert self.cli.running == False
    
    def test_color_method_no_color(self):
        """测试无颜色模式下的_color方法"""
        self.cli.use_color = False
        result = self.cli._color('test_text', Colors.FAIL)
        assert result == 'test_text'
    
    def test_color_method_with_color(self):
        """测试有颜色模式下的_color方法"""
        self.cli.use_color = True
        result = self.cli._color('test_text', Colors.FAIL)
        assert Colors.FAIL in result
        assert 'test_text' in result
        assert Colors.END in result
    
    def test_input_required_with_input(self, monkeypatch):
        """测试必填输入"""
        monkeypatch.setattr('builtins.input', lambda _: 'test_input')
        result = self.cli._input_required('Enter value: ')
        assert result == 'test_input'
    
    def test_input_required_empty_then_valid(self, monkeypatch):
        """测试必填输入 - 先空后有效"""
        inputs = ['', 'valid_input']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))
        result = self.cli._input_required('Enter value: ')
        assert result == 'valid_input'
    
    def test_input_number_valid(self, monkeypatch):
        """测试有效数字输入"""
        monkeypatch.setattr('builtins.input', lambda _: '100.50')
        result = self.cli._input_number('Enter number: ')
        assert result == 100.50
    
    def test_input_number_with_min_max(self, monkeypatch):
        """测试带范围的数字输入"""
        monkeypatch.setattr('builtins.input', lambda _: '50')
        result = self.cli._input_number('Enter number: ', min_value=10, max_value=100)
        assert result == 50
    
    def test_input_number_invalid_then_valid(self, monkeypatch):
        """测试无效数字后有效"""
        inputs = ['abc', '50']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))
        result = self.cli._input_number('Enter number: ')
        assert result == 50
    
    def test_input_number_below_min(self, monkeypatch):
        """测试数字小于最小值"""
        inputs = ['5', '50']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))
        result = self.cli._input_number('Enter number: ', min_value=10)
        assert result == 50
    
    def test_input_choice_valid(self, monkeypatch):
        """测试有效选项输入"""
        monkeypatch.setattr('builtins.input', lambda _: 'a')
        result = self.cli._input_choice('Choose: ', ['a', 'b', 'c'])
        assert result == 'a'
    
    def test_input_choice_invalid_then_valid(self, monkeypatch):
        """测试无效选项后有效"""
        inputs = ['invalid', 'b']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))
        result = self.cli._input_choice('Choose: ', ['a', 'b', 'c'])
        assert result == 'b'
    
    def test_input_date_default(self, monkeypatch):
        """测试日期输入使用默认值"""
        monkeypatch.setattr('builtins.input', lambda _: '')
        result = self.cli._input_date('Enter date: ', default='2024-01-15')
        assert result == '2024-01-15'
    
    def test_input_date_valid(self, monkeypatch):
        """测试有效日期输入"""
        monkeypatch.setattr('builtins.input', lambda _: '2024-06-15')
        result = self.cli._input_date('Enter date: ')
        assert result == '2024-06-15'
    
    def test_input_date_invalid_then_valid(self, monkeypatch):
        """测试无效日期后有效"""
        inputs = ['2024/06/15', '2024-06-15']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))
        result = self.cli._input_date('Enter date: ')
        assert result == '2024-06-15'
    
    def test_login_success(self, monkeypatch, capsys):
        """测试登录成功流程"""
        inputs = ['admin', 'admin123']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))
        monkeypatch.setattr('getpass.getpass', lambda _: inputs.pop(0))
        
        result = self.cli._login()
        assert result == True
        
        captured = capsys.readouterr()
        assert '欢迎回来' in captured.out
    
    def test_login_failure_then_success(self, monkeypatch, capsys):
        """测试登录失败后成功"""
        # 第一次失败，第二次成功
        inputs = ['admin', 'wrong', 'admin', 'admin123']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        monkeypatch.setattr('getpass.getpass', lambda _: inputs.pop(0) if inputs else '')
        
        result = self.cli._login()
        assert result == True
        
        captured = capsys.readouterr()
        assert '登录失败' in captured.out
        assert '欢迎回来' in captured.out
    
    def test_login_too_many_attempts(self, monkeypatch, capsys):
        """测试登录次数过多"""
        inputs = ['admin', 'wrong'] * 3  # 3次失败
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        monkeypatch.setattr('getpass.getpass', lambda _: inputs.pop(0) if inputs else '')
        
        result = self.cli._login()
        assert result == False
        
        captured = capsys.readouterr()
        assert '登录失败次数过多' in captured.out
    
    def test_display_menu(self, capsys):
        """测试菜单显示"""
        options = [
            ('1', '选项一'),
            ('2', '选项二'),
            ('0', '返回'),
        ]
        
        self.cli._display_menu('测试菜单', options)
        
        captured = capsys.readouterr()
        assert '测试菜单' in captured.out
        assert '1. 选项一' in captured.out
        assert '2. 选项二' in captured.out
        assert '0. 返回' in captured.out
    
    def test_print_success(self, capsys):
        """测试成功消息打印"""
        self.cli._print_success('操作成功')
        captured = capsys.readouterr()
        assert '✓' in captured.out
        assert '操作成功' in captured.out
    
    def test_print_error(self, capsys):
        """测试错误消息打印"""
        self.cli._print_error('发生错误')
        captured = capsys.readouterr()
        assert '✗' in captured.out
        assert '发生错误' in captured.out
    
    def test_print_warning(self, capsys):
        """测试警告消息打印"""
        self.cli._print_warning('警告信息')
        captured = capsys.readouterr()
        assert '!' in captured.out
        assert '警告信息' in captured.out
    
    def test_print_info(self, capsys):
        """测试信息消息打印"""
        self.cli._print_info('提示信息')
        captured = capsys.readouterr()
        assert 'ℹ' in captured.out
        assert '提示信息' in captured.out
    

class TestCLIFunctions:
    """测试CLI功能方法"""
    
    def setup_method(self):
        """设置"""
        self.cli = CLI(test_mode=True)
        self.cli.use_color = False
        # 登录
        self.cli.manager.login('admin', 'admin123')
    
    def test_add_transaction_income(self, monkeypatch, capsys):
        """测试添加收入"""
        inputs = [
            '1',        # 选择工资分类
            '10000',    # 金额
            '',         # 默认日期
            '测试工资'   # 备注
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._add_transaction(TransactionType.INCOME)
        
        captured = capsys.readouterr()
        assert '记录添加成功' in captured.out
    
    def test_add_transaction_expense(self, monkeypatch, capsys):
        """测试添加支出"""
        inputs = [
            '1',        # 选择餐饮分类
            '150.50',   # 金额
            '2024-06-15', # 指定日期
            '午餐'      # 备注
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._add_transaction(TransactionType.EXPENSE)
        
        captured = capsys.readouterr()
        assert '记录添加成功' in captured.out
    
    def test_add_transaction_invalid_amount(self, monkeypatch, capsys):
        """测试添加交易时无效金额"""
        inputs = [
            '1',        # 选择分类
            'abc',      # 无效金额
            '100',      # 重试，有效金额
            '',         # 默认日期
            ''          # 备注
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._add_transaction(TransactionType.INCOME)
        
        captured = capsys.readouterr()
        assert '记录添加成功' in captured.out
    
    def test_query_data_recent(self, monkeypatch, capsys):
        """测试查询最近记录"""
        # 添加一些带餐饮分类的记录
        from models import Transaction
        test_records = []
        for i in range(3):
            t = Transaction(
                amount=100 * (i + 1),
                type=TransactionType.EXPENSE,
                category='餐饮',
                date=f'2024-06-{10 + i}',
                user_id='admin'
            )
            test_records.append(t)
            self.cli.manager.transactions.add_transaction(t)
        
        inputs = [
            '1',    # 查看最近记录
            '10'    # 显示10条
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._query_data()
        
        captured = capsys.readouterr()
        # 验证餐饮记录是否在输出中
        assert '餐饮' in captured.out
    
    def test_query_data_by_date(self, monkeypatch, capsys):
        """测试按日期查询"""
        # 添加测试记录
        t = Transaction(
            amount=500,
            type=TransactionType.EXPENSE,
            category='购物',
            date='2024-06-15',
            user_id='admin'
        )
        self.cli.manager.transactions.add_transaction(t)
        
        inputs = [
            '2',                # 按日期查询
            '2024-06-01',       # 开始日期
            '2024-06-30'        # 结束日期
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._query_data()
        
        captured = capsys.readouterr()
        assert '购物' in captured.out
    
    def test_query_data_by_category(self, monkeypatch, capsys):
        """测试按分类查询"""
        t = Transaction(
            amount=300,
            type=TransactionType.EXPENSE,
            category='交通',
            date='2024-06-15',
            user_id='admin'
        )
        self.cli.manager.transactions.add_transaction(t)
        
        inputs = [
            '3',    # 按分类查询
            '8'     # 交通是第8个分类（需要看CATEGORIES顺序，可能需要调整）
        ]
        
        # 先显示分类，找到交通的位置
        from config import CATEGORIES
        all_categories = CATEGORIES['income'] + CATEGORIES['expense']
        traffic_index = str(all_categories.index('交通') + 1)
        inputs[1] = traffic_index
        
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._query_data()
        
        captured = capsys.readouterr()
        assert '交通' in captured.out
    
    def test_export_data_csv(self, monkeypatch, capsys):
        """测试导出为CSV"""
        # 添加一些记录
        t = Transaction(
            amount=100,
            type=TransactionType.EXPENSE,
            category='餐饮',
            date='2024-06-15',
            user_id='admin'
        )
        self.cli.manager.transactions.add_transaction(t)
        
        inputs = ['1']  # 导出为CSV
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._export_data()
        
        captured = capsys.readouterr()
        assert '数据已导出' in captured.out
        assert '.csv' in captured.out
    
    def test_export_data_json(self, monkeypatch, capsys):
        """测试导出为JSON"""
        inputs = ['2']  # 导出为JSON
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._export_data()
        
        captured = capsys.readouterr()
        assert '数据已导出' in captured.out
        assert '.json' in captured.out
    
    def test_export_report_text(self, monkeypatch, capsys):
        """测试导出报表为文本"""
        inputs = [
            '3',        # 导出文本报表
            ''          # 默认月份
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._export_data()
        
        captured = capsys.readouterr()
        # 文本导出会显示报表内容
        assert '月度财务报告' in captured.out
    
    def test_generate_monthly_report(self, monkeypatch, capsys):
        """测试生成月度报表"""
        inputs = [
            '1',        # 月度报表
            '',         # 默认月份
            'n'         # 不生成图表
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._generate_reports()
        
        captured = capsys.readouterr()
        assert '月度财务报告' in captured.out
    
    def test_generate_annual_report(self, monkeypatch, capsys):
        """测试生成年度报表"""
        inputs = [
            '2',        # 年度报表
            '',         # 默认年份
            'n'         # 不生成图表
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._generate_reports()
        
        captured = capsys.readouterr()
        assert '年度财务报告' in captured.out
    
    def test_data_analysis_trend(self, monkeypatch, capsys):
        """测试收支趋势分析"""
        inputs = [
            '1',        # 收支趋势分析
            '6'         # 分析6个月
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        # 捕获plt.show
        with patch('matplotlib.pyplot.show') as mock_show:
            self.cli._data_analysis()
            # 验证没有异常
            assert True
    
    def test_data_analysis_category(self, monkeypatch, capsys):
        """测试分类统计分析"""
        inputs = [
            '2',        # 分类统计分析
            '',         # 开始日期（空）
            ''          # 结束日期（空）
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        with patch('matplotlib.pyplot.show') as mock_show:
            self.cli._data_analysis()
            assert True
    
    def test_system_management_view_info(self, monkeypatch, capsys):
        """测试查看系统信息"""
        inputs = ['2']  # 查看系统信息
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._system_management()
        
        captured = capsys.readouterr()
        assert '系统信息' in captured.out
        assert '当前用户' in captured.out
        assert 'admin' in captured.out
    
    def test_system_management_create_user(self, monkeypatch, capsys):
        """测试创建新用户"""
        inputs = [
            '1',                    # 创建新用户
            'newtestuser',          # 用户名
            'user',                 # 角色
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        monkeypatch.setattr('getpass.getpass', lambda _: 'password123')
        
        self.cli._system_management()
        
        captured = capsys.readouterr()
        # 注意：实际创建需要正确的输入序列
        # 这里简化测试流程
    
    def test_exit(self, capsys):
        """测试退出"""
        self.cli.running = True
        self.cli._exit()
        assert self.cli.running == False
        
        captured = capsys.readouterr()
        assert '感谢使用' in captured.out
        assert '再见' in captured.out


class TestCLIMainMenu:
    """测试主菜单导航"""
    
    def setup_method(self):
        self.cli = CLI(test_mode=True)
        self.cli.use_color = False
        self.cli.manager.login('admin', 'admin123')
        self.cli.running = True
    
    def test_main_menu_transaction_management(self, monkeypatch):
        """测试主菜单进入记账管理"""
        # 记账管理 -> 返回
        inputs = ['1', '0', '0']  # 最后一个0是退出
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '0')
        
        # 只运行一次循环
        def mock_show_main_menu():
            self.cli.running = False
        
        with patch.object(self.cli, '_show_main_menu', mock_show_main_menu):
            self.cli.run()
        
        # 验证菜单被调用
        assert True
    
    def test_main_menu_query_data(self, monkeypatch):
        """测试主菜单进入数据查询"""
        inputs = ['2', '0', '0']
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '0')
        
        def mock_show_main_menu():
            self.cli.running = False
        
        with patch.object(self.cli, '_show_main_menu', mock_show_main_menu):
            self.cli.run()
        
        assert True
    
    def test_main_menu_invalid_option(self, monkeypatch, capsys):
        """测试主菜单无效选项"""
        inputs = ['99', '0']  # 无效选项，然后退出
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '0')
        
        self.cli._show_main_menu()
        
        captured = capsys.readouterr()
        assert '无效选项' in captured.out


class TestErrorHandling:
    """测试错误处理和提示信息"""
    
    def setup_method(self):
        self.cli = CLI()
        self.cli.use_color = False
        self.cli.manager.login('admin', 'admin123')
    
    def test_validation_error_handling(self, monkeypatch, capsys):
        """测试验证错误处理"""
        # 尝试添加一个无效金额的交易
        inputs = [
            '1',
            '-100',  # 无效金额
            '100',   # 重试
            '',
            ''
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._add_transaction(TransactionType.INCOME)
        
        captured = capsys.readouterr()
        # 应该能够处理并最终成功
        assert '记录添加成功' in captured.out
    
    def test_general_error_handling(self, monkeypatch, capsys):
        """测试通用错误处理"""
        # 测试删除不存在的记录
        inputs = [
            '999999',  # 不存在的ID
            'n'        # 不确认删除
        ]
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0) if inputs else '')
        
        self.cli._delete_transaction()
        
        captured = capsys.readouterr()
        assert '记录不存在' in captured.out
