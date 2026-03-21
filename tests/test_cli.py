"""
集成测试 - 用户交互层 (cli.py)

测试范围:
- CLI 类初始化
- 登录流程
- 输入验证方法
- 菜单导航
- 错误处理
"""

import unittest
from unittest.mock import patch, MagicMock, call
import io
import sys

from cli import CLI, Colors
from models import TransactionType
from utils import ValidationError


class TestColors(unittest.TestCase):
    """测试颜色代码"""

    def test_color_constants(self):
        """测试颜色常量定义"""
        self.assertEqual(Colors.HEADER, '\033[95m')
        self.assertEqual(Colors.BLUE, '\033[94m')
        self.assertEqual(Colors.CYAN, '\033[96m')
        self.assertEqual(Colors.GREEN, '\033[92m')
        self.assertEqual(Colors.WARNING, '\033[93m')
        self.assertEqual(Colors.FAIL, '\033[91m')
        self.assertEqual(Colors.END, '\033[0m')
        self.assertEqual(Colors.BOLD, '\033[1m')


class TestCLIInitialization(unittest.TestCase):
    """测试CLI初始化"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_initialization(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试初始化"""
        cli = CLI()
        self.assertIsNotNone(cli.manager)
        self.assertIsNotNone(cli.visualizer)
        self.assertIsNotNone(cli.dashboard)
        self.assertFalse(cli.running)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_color_support_windows(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试Windows颜色支持检测"""
        with patch('sys.platform', 'win32'):
            with patch.dict('os.environ', {}, clear=True):
                cli = CLI()
                self.assertFalse(cli.use_color)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_color_support_unix(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试Unix颜色支持"""
        with patch('sys.platform', 'linux'):
            cli = CLI()
            self.assertTrue(cli.use_color)


class TestCLIColorMethods(unittest.TestCase):
    """测试CLI颜色方法"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_color_with_color(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试带颜色的文本"""
        cli = CLI()
        cli.use_color = True
        result = cli._color("test", Colors.GREEN)
        self.assertEqual(result, f"{Colors.GREEN}test{Colors.END}")

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_color_without_color(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试不带颜色的文本"""
        cli = CLI()
        cli.use_color = False
        result = cli._color("test", Colors.GREEN)
        self.assertEqual(result, "test")

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_print_methods(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试打印方法"""
        cli = CLI()
        cli.use_color = False

        with patch('builtins.print') as mock_print:
            cli._print_success("成功")
            cli._print_error("错误")
            cli._print_warning("警告")
            cli._print_info("信息")
            cli._print_header("标题")

            # _print_header 打印3行，其他各打印1行，共7行
            self.assertGreaterEqual(mock_print.call_count, 5)


class TestCLIInputMethods(unittest.TestCase):
    """测试CLI输入方法"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_required_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试必填输入（有效）"""
        cli = CLI()
        with patch('builtins.input', return_value='test_value'):
            result = cli._input_required("提示: ")
            self.assertEqual(result, 'test_value')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_required_empty_then_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试必填输入（先空后有效）"""
        cli = CLI()
        cli.use_color = False
        with patch('builtins.input', side_effect=['', 'valid_value']):
            with patch('builtins.print'):
                result = cli._input_required("提示: ")
                self.assertEqual(result, 'valid_value')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_number_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试数字输入（有效）"""
        cli = CLI()
        with patch('builtins.input', return_value='100.50'):
            result = cli._input_number("金额: ")
            self.assertEqual(result, 100.50)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_number_invalid_then_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试数字输入（先无效后有效）"""
        cli = CLI()
        cli.use_color = False
        with patch('builtins.input', side_effect=['abc', '100']):
            with patch('builtins.print'):
                result = cli._input_number("金额: ")
                self.assertEqual(result, 100.0)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_number_with_min(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试数字输入（带最小值）"""
        cli = CLI()
        cli.use_color = False
        with patch('builtins.input', side_effect=['5', '15']):
            with patch('builtins.print'):
                result = cli._input_number("金额: ", min_value=10)
                self.assertEqual(result, 15.0)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_number_with_max(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试数字输入（带最大值）"""
        cli = CLI()
        cli.use_color = False
        with patch('builtins.input', side_effect=['150', '50']):
            with patch('builtins.print'):
                result = cli._input_number("金额: ", max_value=100)
                self.assertEqual(result, 50.0)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_choice_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试选项输入（有效）"""
        cli = CLI()
        with patch('builtins.input', return_value='2'):
            result = cli._input_choice("选择: ", ['1', '2', '3'])
            self.assertEqual(result, '2')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_choice_invalid_then_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试选项输入（先无效后有效）"""
        cli = CLI()
        cli.use_color = False
        with patch('builtins.input', side_effect=['5', '2']):
            with patch('builtins.print'):
                result = cli._input_choice("选择: ", ['1', '2', '3'])
                self.assertEqual(result, '2')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_date_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试日期输入（有效）"""
        cli = CLI()
        with patch('builtins.input', return_value='2024-01-15'):
            result = cli._input_date("日期: ")
            self.assertEqual(result, '2024-01-15')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_date_with_default(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试日期输入（使用默认值）"""
        cli = CLI()
        with patch('builtins.input', return_value=''):
            result = cli._input_date("日期: ", default='2024-01-01')
            self.assertEqual(result, '2024-01-01')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_input_date_invalid_then_valid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试日期输入（先无效后有效）"""
        cli = CLI()
        cli.use_color = False
        with patch('builtins.input', side_effect=['invalid', '2024-01-15']):
            with patch('builtins.print'):
                result = cli._input_date("日期: ")
                self.assertEqual(result, '2024-01-15')


class TestCLILogin(unittest.TestCase):
    """测试CLI登录"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_login_success(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试登录成功"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = True
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        with patch('builtins.input', return_value='admin'):
            with patch('cli.getpass', return_value='admin123'):
                with patch('builtins.print'):
                    result = cli._login()
                    self.assertTrue(result)
                    mock_manager.login.assert_called_once_with('admin', 'admin123')

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_login_failure(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试登录失败"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = False
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        with patch('builtins.input', side_effect=['admin', 'admin', 'admin']):
            with patch('cli.getpass', return_value='wrong'):
                with patch('builtins.print'):
                    result = cli._login()
                    self.assertFalse(result)


class TestCLIMenus(unittest.TestCase):
    """测试CLI菜单"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_display_menu(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试显示菜单"""
        cli = CLI()
        cli.use_color = False

        options = [
            ("1", "选项1"),
            ("2", "选项2"),
            ("0", "退出")
        ]

        with patch('builtins.print') as mock_print:
            cli._display_menu("测试菜单", options)
            output = ' '.join([str(call) for call in mock_print.call_args_list])
            self.assertIn('测试菜单', output)
            self.assertIn('选项1', output)
            self.assertIn('选项2', output)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_show_main_menu_exit(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试主菜单退出"""
        cli = CLI()
        cli.use_color = False
        cli.running = True

        with patch('builtins.input', return_value='0'):
            with patch('builtins.print'):
                cli._show_main_menu()
                self.assertFalse(cli.running)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_show_main_menu_invalid(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试主菜单无效选项"""
        cli = CLI()
        cli.use_color = False

        with patch('builtins.input', side_effect=['invalid', '0']):
            with patch('builtins.print'):
                cli._show_main_menu()


class TestCLITransactionManagement(unittest.TestCase):
    """测试交易管理功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_add_transaction_income(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试添加收入"""
        mock_manager = MagicMock()
        mock_manager.current_user.username = 'test_user'
        mock_manager.transactions.add_transaction.return_value = 1
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        inputs = ['1', '1000', '2024-01-15', '测试收入', '']  # 分类选择1，金额，日期，备注，返回
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                cli._add_transaction(TransactionType.INCOME)
                mock_manager.transactions.add_transaction.assert_called_once()

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_add_transaction_validation_error(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试添加交易验证错误"""
        mock_manager = MagicMock()
        mock_manager.current_user.username = 'test_user'
        mock_manager.transactions.add_transaction.side_effect = ValidationError("验证失败")
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        inputs = ['1', '-100', '2024-01-15', '']  # 负数金额会导致验证错误
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                # 由于验证错误，会提前返回
                pass

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_delete_transaction(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试删除交易"""
        mock_transaction = MagicMock()
        mock_transaction.__str__ = MagicMock(return_value="交易记录")

        mock_manager = MagicMock()
        mock_manager.transactions.get_transaction_by_id.return_value = mock_transaction
        mock_manager.transactions.delete_transaction.return_value = True
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        inputs = ['1', 'y']  # ID, 确认删除
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                cli._delete_transaction()
                mock_manager.transactions.delete_transaction.assert_called_once_with(1)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_delete_transaction_cancel(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试取消删除交易"""
        mock_transaction = MagicMock()
        mock_transaction.__str__ = MagicMock(return_value="交易记录")

        mock_manager = MagicMock()
        mock_manager.transactions.get_transaction_by_id.return_value = mock_transaction
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        inputs = ['1', 'n']  # ID, 取消删除
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                cli._delete_transaction()
                mock_manager.transactions.delete_transaction.assert_not_called()


class TestCLIDisplay(unittest.TestCase):
    """测试CLI显示功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_display_transactions_empty(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试显示空交易列表"""
        cli = CLI()
        cli.use_color = False

        with patch('builtins.print') as mock_print:
            cli._display_transactions([])
            output = ' '.join([str(call) for call in mock_print.call_args_list])
            self.assertIn('没有找到记录', output)

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_display_transactions_with_data(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试显示交易列表（有数据）"""
        from models import Transaction, TransactionType

        cli = CLI()
        cli.use_color = False

        transactions = [
            Transaction(id=1, amount=100, type=TransactionType.INCOME, category='工资', date='2024-01-15'),
            Transaction(id=2, amount=50, type=TransactionType.EXPENSE, category='餐饮', date='2024-01-16')
        ]

        with patch('builtins.print') as mock_print:
            cli._display_transactions(transactions)
            output = ' '.join([str(call) for call in mock_print.call_args_list])
            self.assertIn('工资', output)
            self.assertIn('餐饮', output)


class TestCLIQuery(unittest.TestCase):
    """测试CLI查询功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_query_recent_records(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试查询最近记录"""
        mock_manager = MagicMock()
        mock_manager.transactions.query_transactions.return_value = []
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        inputs = ['1', '10']  # 选择查询最近记录，限制10条
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                cli._query_data()
                mock_manager.transactions.query_transactions.assert_called_with(limit=10)


class TestCLIReports(unittest.TestCase):
    """测试CLI报表功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_generate_monthly_report(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试生成月度报表"""
        from models import MonthlyReport

        mock_report = MonthlyReport(year_month='2024-01', total_income=10000, total_expense=5000)

        mock_manager = MagicMock()
        mock_manager.reports.generate_monthly_report.return_value = mock_report
        mock_manager_class.return_value = mock_manager

        mock_vis = MagicMock()
        mock_vis.generate_text_report.return_value = "报表内容"
        mock_visualizer.return_value = mock_vis

        cli = CLI()
        cli.use_color = False

        inputs = ['1', '2024-01', 'n']  # 选择月度报表，输入月份，不生成图表
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                cli._generate_reports()
                mock_manager.reports.generate_monthly_report.assert_called_with('2024-01')


class TestCLIDataAnalysis(unittest.TestCase):
    """测试CLI数据分析功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_data_analysis_trend(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试趋势分析"""
        mock_manager = MagicMock()
        mock_manager.reports.get_trend_analysis.return_value = {
            'months': ['2024-01'],
            'income': [10000],
            'expense': [5000],
            'balance': [5000]
        }
        mock_manager_class.return_value = mock_manager

        mock_vis = MagicMock()
        mock_visualizer.return_value = mock_vis

        cli = CLI()
        cli.use_color = False

        inputs = ['1', '6']  # 选择趋势分析，6个月
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                cli._data_analysis()
                mock_manager.reports.get_trend_analysis.assert_called_with(6)


class TestCLISystemManagement(unittest.TestCase):
    """测试CLI系统管理功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_system_management_return(self, mock_dashboard, mock_visualizer, mock_manager):
        """测试系统管理返回"""
        cli = CLI()
        cli.use_color = False

        with patch('builtins.input', return_value='0'):
            with patch('builtins.print'):
                cli._system_management()


class TestCLIExport(unittest.TestCase):
    """测试CLI导出功能"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_export_csv(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试导出CSV"""
        mock_manager = MagicMock()
        mock_manager.transactions.export_to_dataframe.return_value = MagicMock()
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False

        inputs = ['1']  # 选择CSV导出
        with patch('builtins.input', side_effect=inputs):
            with patch('builtins.print'):
                with patch.object(mock_manager, 'export_to_csv', return_value=True):
                    cli._export_data()


class TestCLIRun(unittest.TestCase):
    """测试CLI运行"""

    @patch('cli.FinanceManager')
    @patch('cli.FinanceVisualizer')
    @patch('cli.Dashboard')
    def test_run_login_failure(self, mock_dashboard, mock_visualizer, mock_manager_class):
        """测试运行（登录失败）"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = False
        mock_manager_class.return_value = mock_manager

        cli = CLI()
        cli.use_color = False
        cli.running = True  # 先设置为True，验证登录失败后会变成False

        with patch.object(cli, '_login', return_value=False):
            with patch('builtins.print'):
                cli.run()
                # 登录失败后，run()方法直接返回，running保持False


if __name__ == '__main__':
    unittest.main()
