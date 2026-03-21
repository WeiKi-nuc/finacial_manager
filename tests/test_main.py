"""
端到端测试 - 主程序 (main.py)

测试范围:
- 命令行参数解析
- 演示模式
- 测试模式
- 主程序入口
"""

import unittest
from unittest.mock import patch, MagicMock, call
import sys
import io
import os
import tempfile
import shutil

# 导入被测试模块
import main


class TestPrintBanner(unittest.TestCase):
    """测试打印横幅"""

    def test_print_banner_output(self):
        """测试横幅输出内容"""
        captured_output = io.StringIO()
        sys.stdout = captured_output

        main.print_banner()

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        self.assertIn('智能财务管理系统', output)
        self.assertIn('Finance Management System', output)
        self.assertIn('1.0.0', output)


class TestRunDemo(unittest.TestCase):
    """测试演示模式"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.temp_dir)

    def tearDown(self):
        """清理测试环境"""
        os.chdir(self.original_dir)
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    @patch('main.FinanceManager')
    @patch('visualizer.FinanceVisualizer')
    @patch('visualizer.Dashboard')
    def test_demo_login(self, mock_dashboard_class, mock_visualizer_class, mock_manager_class):
        """测试演示模式登录"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = True
        mock_manager.current_user.username = 'admin'
        mock_manager_class.return_value = mock_manager

        mock_visualizer = MagicMock()
        mock_visualizer.plot_monthly_trend.return_value = '/path/to/trend.png'
        mock_visualizer.plot_category_pie.return_value = '/path/to/pie.png'
        mock_visualizer.plot_category_comparison.return_value = '/path/to/comparison.png'
        mock_visualizer.generate_text_report.return_value = "报表内容"
        mock_visualizer_class.return_value = mock_visualizer

        mock_reports = MagicMock()
        mock_monthly_report = MagicMock()
        mock_monthly_report.year_month = '2024-01'
        mock_monthly_report.category_breakdown = {'expense': {'餐饮': 1000}}
        mock_reports.generate_monthly_report.return_value = mock_monthly_report

        mock_annual_report = MagicMock()
        mock_annual_report.year = 2024
        mock_annual_report.total_income = 50000
        mock_annual_report.total_expense = 30000
        mock_annual_report.balance = 20000
        mock_reports.generate_annual_report.return_value = mock_annual_report

        mock_trend_data = {
            'months': ['2024-01', '2024-02', '2024-03'],
            'income': [10000, 12000, 11000],
            'expense': [5000, 6000, 5500],
            'balance': [5000, 6000, 5500]
        }
        mock_reports.get_trend_analysis.return_value = mock_trend_data

        mock_manager.reports = mock_reports
        mock_manager.transactions.get_all_categories_summary.return_value = {
            'income': {'工资': 50000},
            'expense': {'餐饮': 15000, '交通': 5000}
        }

        with patch('builtins.print'):
            main.run_demo()

        mock_manager.login.assert_called_once_with('admin', 'admin123')

    @patch('main.FinanceManager')
    def test_demo_login_failure(self, mock_manager_class):
        """测试演示模式登录失败"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = False
        mock_manager_class.return_value = mock_manager

        with patch('builtins.print') as mock_print:
            main.run_demo()
            output = ' '.join([str(c) for c in mock_print.call_args_list])
            self.assertIn('登录失败', output)


class TestGenerateSampleData(unittest.TestCase):
    """测试生成示例数据"""

    @patch('main.CATEGORIES')
    def test_generate_sample_data(self, mock_categories):
        """测试生成示例数据"""
        mock_categories.__getitem__ = MagicMock(return_value=['分类1', '分类2'])

        mock_manager = MagicMock()
        mock_manager.current_user.username = 'test_user'
        mock_manager.transactions.add_transaction.return_value = 1

        with patch('main.datetime') as mock_datetime:
            mock_now = MagicMock()
            mock_now.strftime.return_value = '2024-01'
            mock_now.__sub__ = MagicMock(return_value=mock_now)
            mock_datetime.now.return_value = mock_now

            with patch('builtins.print'):
                main.generate_sample_data(mock_manager)

        # 验证添加了交易记录
        self.assertGreater(mock_manager.transactions.add_transaction.call_count, 0)


class TestRunTests(unittest.TestCase):
    """测试运行测试"""

    @patch('main.FinanceManager')
    def test_run_tests_success(self, mock_manager_class):
        """测试运行测试成功"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = True
        mock_manager.transactions.add_transaction.return_value = 1
        mock_manager.transactions.get_transaction_by_id.return_value = MagicMock(amount=1000.00)
        mock_manager.transactions.update_transaction.return_value = True
        mock_manager.transactions.delete_transaction.return_value = True
        mock_manager.reports.generate_monthly_report.return_value = MagicMock()
        mock_manager_class.return_value = mock_manager

        captured_output = io.StringIO()
        sys.stdout = captured_output

        main.run_tests()

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        self.assertIn('所有测试通过', output)

    @patch('main.FinanceManager')
    def test_run_tests_failure(self, mock_manager_class):
        """测试运行测试失败"""
        mock_manager = MagicMock()
        mock_manager.login.side_effect = Exception("测试错误")
        mock_manager_class.return_value = mock_manager

        captured_output = io.StringIO()
        sys.stdout = captured_output

        main.run_tests()

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        self.assertIn('测试失败', output)


class TestMainFunction(unittest.TestCase):
    """测试主函数"""

    @patch('main.cli_main')
    @patch('main.print_banner')
    def test_main_default(self, mock_print_banner, mock_cli_main):
        """测试主函数默认行为"""
        test_args = ['main.py']
        with patch.object(sys, 'argv', test_args):
            main.main()
            mock_print_banner.assert_called_once()
            mock_cli_main.assert_called_once()

    @patch('main.run_demo')
    def test_main_demo_mode(self, mock_run_demo):
        """测试演示模式"""
        test_args = ['main.py', '--demo']
        with patch.object(sys, 'argv', test_args):
            main.main()
            mock_run_demo.assert_called_once()

    @patch('main.run_tests')
    def test_main_test_mode(self, mock_run_tests):
        """测试测试模式"""
        test_args = ['main.py', '--test']
        with patch.object(sys, 'argv', test_args):
            main.main()
            mock_run_tests.assert_called_once()

    @patch('main.print_banner')
    @patch('main.cli_main')
    def test_main_no_args(self, mock_cli_main, mock_print_banner):
        """测试无参数启动"""
        test_args = ['main.py']
        with patch.object(sys, 'argv', test_args):
            main.main()
            mock_print_banner.assert_called_once()
            mock_cli_main.assert_called_once()


class TestArgumentParser(unittest.TestCase):
    """测试参数解析"""

    def test_help_option(self):
        """测试帮助选项"""
        test_args = ['main.py', '--help']
        with patch.object(sys, 'argv', test_args):
            with self.assertRaises(SystemExit) as context:
                with patch('sys.stdout', new=io.StringIO()) as fake_stdout:
                    main.main()
            # --help 会触发 SystemExit(0)
            self.assertEqual(context.exception.code, 0)

    def test_version_option(self):
        """测试版本选项"""
        test_args = ['main.py', '--version']
        with patch.object(sys, 'argv', test_args):
            with self.assertRaises(SystemExit) as context:
                main.main()
            self.assertEqual(context.exception.code, 0)


class TestEndToEndWorkflow(unittest.TestCase):
    """测试端到端工作流程"""

    @patch('main.FinanceManager')
    @patch('visualizer.FinanceVisualizer')
    def test_complete_workflow(self, mock_visualizer_class, mock_manager_class):
        """测试完整工作流程"""
        # 设置mock
        mock_manager = MagicMock()
        mock_manager.login.return_value = True
        mock_manager.current_user.username = 'admin'
        mock_manager_class.return_value = mock_manager

        mock_visualizer = MagicMock()
        mock_visualizer.generate_text_report.return_value = "报表内容"
        mock_visualizer_class.return_value = mock_visualizer

        mock_reports = MagicMock()
        mock_monthly_report = MagicMock()
        mock_monthly_report.year_month = '2024-01'
        mock_monthly_report.total_income = 10000.0
        mock_monthly_report.total_expense = 5000.0
        mock_monthly_report.balance = 5000.0
        mock_monthly_report.category_breakdown = {'expense': {'餐饮': 3000}}
        mock_reports.generate_monthly_report.return_value = mock_monthly_report

        mock_annual_report = MagicMock()
        mock_annual_report.year = 2024
        mock_annual_report.total_income = 50000.0
        mock_annual_report.total_expense = 30000.0
        mock_annual_report.balance = 20000.0
        mock_reports.generate_annual_report.return_value = mock_annual_report

        mock_trend_data = {
            'months': ['2024-01'],
            'income': [10000],
            'expense': [5000],
            'balance': [5000]
        }
        mock_reports.get_trend_analysis.return_value = mock_trend_data
        mock_manager.reports = mock_reports

        mock_manager.transactions.get_all_categories_summary.return_value = {
            'income': {'工资': 10000},
            'expense': {'餐饮': 3000, '交通': 2000}
        }

        # 运行演示模式
        with patch('builtins.print'):
            with patch('os.path.exists', return_value=True):
                main.run_demo()

        # 验证关键步骤被执行
        mock_manager.login.assert_called_once()
        mock_reports.generate_monthly_report.assert_called()
        mock_reports.get_trend_analysis.assert_called()


class TestDemoOutput(unittest.TestCase):
    """测试演示模式输出"""

    @patch('main.FinanceManager')
    @patch('visualizer.FinanceVisualizer')
    def test_demo_output_content(self, mock_visualizer_class, mock_manager_class):
        """测试演示模式输出内容"""
        mock_manager = MagicMock()
        mock_manager.login.return_value = True
        mock_manager.current_user.username = 'admin'
        mock_manager_class.return_value = mock_manager

        mock_visualizer = MagicMock()
        mock_visualizer.generate_text_report.return_value = "月度报表内容"
        mock_visualizer.plot_monthly_trend.return_value = '/exports/demo_trend.png'
        mock_visualizer.plot_category_pie.return_value = '/exports/demo_expense_pie.png'
        mock_visualizer.plot_category_comparison.return_value = '/exports/demo_comparison.png'
        mock_visualizer_class.return_value = mock_visualizer

        mock_reports = MagicMock()
        mock_monthly_report = MagicMock()
        mock_monthly_report.year_month = '2024-01'
        mock_monthly_report.category_breakdown = {'expense': {'餐饮': 1000}}
        mock_reports.generate_monthly_report.return_value = mock_monthly_report

        mock_annual_report = MagicMock()
        mock_annual_report.year = 2024
        mock_annual_report.total_income = 60000
        mock_annual_report.total_expense = 36000
        mock_annual_report.balance = 24000
        mock_reports.generate_annual_report.return_value = mock_annual_report

        mock_trend_data = {
            'months': ['2024-01', '2024-02', '2024-03'],
            'income': [10000, 12000, 11000],
            'expense': [5000, 6000, 5500],
            'balance': [5000, 6000, 5500]
        }
        mock_reports.get_trend_analysis.return_value = mock_trend_data
        mock_manager.reports = mock_reports

        mock_manager.transactions.get_all_categories_summary.return_value = {
            'income': {'工资': 60000},
            'expense': {'餐饮': 18000, '交通': 6000, '购物': 12000}
        }

        captured_output = io.StringIO()
        sys.stdout = captured_output

        with patch('main.generate_sample_data'):
            main.run_demo()

        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        # 验证输出包含关键信息
        self.assertIn('用户登录', output)
        self.assertIn('示例交易数据', output)
        self.assertIn('数据查询演示', output)
        self.assertIn('月度报表', output)
        self.assertIn('收支趋势分析', output)
        self.assertIn('分类统计分析', output)
        self.assertIn('可视化图表', output)
        self.assertIn('年度报表', output)
        self.assertIn('演示模式完成', output)


class TestErrorHandling(unittest.TestCase):
    """测试错误处理"""

    @patch('main.FinanceManager')
    def test_demo_with_exception(self, mock_manager_class):
        """测试演示模式异常处理"""
        mock_manager = MagicMock()
        mock_manager.login.side_effect = Exception("意外错误")
        mock_manager_class.return_value = mock_manager

        captured_output = io.StringIO()
        sys.stdout = captured_output

        try:
            main.run_demo()
        except Exception:
            pass

        sys.stdout = sys.__stdout__


if __name__ == '__main__':
    unittest.main()
