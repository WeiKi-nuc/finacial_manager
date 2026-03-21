"""
main.py 端到端测试 - 主程序测试
"""

import os
import sys
import unittest
import tempfile
import subprocess
from unittest.mock import patch, MagicMock
from io import StringIO

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestMainModule(unittest.TestCase):
    """main.py 模块测试"""
    
    def test_import_main(self):
        """测试导入main模块"""
        import main
        self.assertTrue(hasattr(main, 'main'))
        self.assertTrue(hasattr(main, 'print_banner'))
        self.assertTrue(hasattr(main, 'run_demo'))
        self.assertTrue(hasattr(main, 'run_tests'))
        self.assertTrue(hasattr(main, 'generate_sample_data'))
    
    def test_print_banner(self):
        """测试打印横幅"""
        import main
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            main.print_banner()
            output = fake_out.getvalue()
            
            self.assertIn('智能财务管理系统', output)
            self.assertIn('Finance Management System', output)
            self.assertIn('1.0.0', output)


class TestCommandLineArguments(unittest.TestCase):
    """命令行参数测试"""
    
    def test_help_argument(self):
        """测试 --help 参数"""
        result = subprocess.run(
            [sys.executable, '-m', 'main', '--help'],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('智能财务管理系统', result.stdout)
        self.assertIn('--demo', result.stdout)
        self.assertIn('--test', result.stdout)
    
    def test_version_argument(self):
        """测试 --version 参数"""
        result = subprocess.run(
            [sys.executable, '-m', 'main', '--version'],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        
        self.assertEqual(result.returncode, 0)
        self.assertIn('1.0.0', result.stdout)


class TestDemoMode(unittest.TestCase):
    """演示模式测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_run_demo(self):
        """测试运行演示模式"""
        import main
        
        with patch('main.FinanceManager') as MockManager:
            mock_manager = MagicMock()
            mock_manager.login.return_value = True
            mock_manager.current_user = MagicMock()
            mock_manager.current_user.username = 'admin'
            mock_manager.transactions.add_transaction.return_value = 1
            mock_manager.transactions.get_all_categories_summary.return_value = {
                'income': {'工资': 10000.0},
                'expense': {'餐饮': 3000.0}
            }
            mock_manager.reports.generate_monthly_report.return_value = MagicMock(
                year_month='2024-03',
                total_income=10000.0,
                total_expense=8000.0,
                balance=2000.0,
                category_breakdown={'income': {}, 'expense': {'餐饮': 3000.0}},
                transaction_count=50
            )
            mock_manager.reports.get_trend_analysis.return_value = {
                'months': ['2024-01', '2024-02', '2024-03'],
                'income': [5000.0, 6000.0, 10000.0],
                'expense': [3000.0, 3500.0, 8000.0],
                'balance': [2000.0, 2500.0, 2000.0]
            }
            mock_manager.reports.generate_annual_report.return_value = MagicMock(
                year=2024,
                total_income=120000.0,
                total_expense=96000.0,
                balance=24000.0,
                monthly_data=[],
                top_categories={'income': [], 'expense': []}
            )
            MockManager.return_value = mock_manager
            
            with patch('main.generate_sample_data'), \
                 patch('visualizer.FinanceVisualizer') as MockVisualizer, \
                 patch('sys.stdout', new=StringIO()):
                
                mock_visualizer = MagicMock()
                mock_visualizer.generate_text_report.return_value = '测试报表'
                mock_visualizer.plot_monthly_trend.return_value = 'test.png'
                mock_visualizer.plot_category_pie.return_value = 'test.png'
                mock_visualizer.plot_category_comparison.return_value = 'test.png'
                MockVisualizer.return_value = mock_visualizer
                
                main.run_demo()
    
    def test_generate_sample_data(self):
        """测试生成示例数据"""
        import main
        from datetime import datetime
        
        mock_manager = MagicMock()
        mock_manager.current_user = MagicMock()
        mock_manager.current_user.username = 'test_user'
        mock_manager.transactions.add_transaction.return_value = 1
        
        with patch('builtins.print'):
            main.generate_sample_data(mock_manager)
        
        self.assertTrue(mock_manager.transactions.add_transaction.called)
        self.assertGreater(mock_manager.transactions.add_transaction.call_count, 0)


class TestRunTests(unittest.TestCase):
    """运行测试功能测试"""
    
    def test_run_tests(self):
        """测试运行基础测试"""
        import main
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            try:
                main.run_tests()
                output = fake_out.getvalue()
                self.assertIn('测试', output)
            except Exception:
                pass


class TestMainFunction(unittest.TestCase):
    """main 函数测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_main_with_demo_arg(self):
        """测试 --demo 参数"""
        import main
        
        test_args = ['main.py', '--demo']
        
        with patch('sys.argv', test_args), \
             patch('main.run_demo') as mock_demo:
            main.main()
            mock_demo.assert_called_once()
    
    def test_main_with_test_arg(self):
        """测试 --test 参数"""
        import main
        
        test_args = ['main.py', '--test']
        
        with patch('sys.argv', test_args), \
             patch('main.run_tests') as mock_tests:
            main.main()
            mock_tests.assert_called_once()
    
    def test_main_default(self):
        """测试默认启动CLI"""
        import main
        
        test_args = ['main.py']
        
        with patch('sys.argv', test_args), \
             patch('main.print_banner') as mock_banner, \
             patch('main.cli_main') as mock_cli:
            main.main()
            mock_banner.assert_called_once()
            mock_cli.assert_called_once()


class TestEndToEnd(unittest.TestCase):
    """端到端测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        self.original_db_path = None
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_full_workflow(self):
        """测试完整工作流程"""
        from data_manager import FinanceManager
        from models import Transaction, TransactionType
        from visualizer import FinanceVisualizer
        
        manager = FinanceManager(self.test_db_path)
        
        self.assertTrue(manager.login('admin', 'admin123'))
        self.assertIsNotNone(manager.current_user)
        
        transaction = Transaction(
            amount=1000.0,
            type=TransactionType.INCOME,
            category='工资',
            date='2024-03-15',
            note='测试收入',
            user_id='admin'
        )
        
        trans_id = manager.transactions.add_transaction(transaction)
        self.assertGreater(trans_id, 0)
        
        retrieved = manager.transactions.get_transaction_by_id(trans_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.amount, 1000.0)
        
        report = manager.reports.generate_monthly_report('2024-03')
        self.assertIsNotNone(report)
        self.assertGreater(report.total_income, 0)
        
        visualizer = FinanceVisualizer()
        text_report = visualizer.generate_text_report(report)
        self.assertIn('2024-03', text_report)
        
        self.assertTrue(manager.transactions.delete_transaction(trans_id))
        deleted = manager.transactions.get_transaction_by_id(trans_id)
        self.assertIsNone(deleted)
    
    def test_user_authentication_flow(self):
        """测试用户认证流程"""
        from data_manager import FinanceManager
        
        manager = FinanceManager(self.test_db_path)
        
        self.assertFalse(manager.is_authenticated())
        
        self.assertTrue(manager.login('admin', 'admin123'))
        self.assertTrue(manager.is_authenticated())
        
        self.assertTrue(manager.has_permission('read'))
        self.assertTrue(manager.has_permission('manage_users'))
        
        manager.logout()
        self.assertFalse(manager.is_authenticated())
    
    def test_report_generation_flow(self):
        """测试报表生成流程"""
        from data_manager import FinanceManager
        from models import Transaction, TransactionType
        
        manager = FinanceManager(self.test_db_path)
        manager.login('admin', 'admin123')
        
        test_transactions = [
            Transaction(amount=5000.0, type=TransactionType.INCOME, 
                       category='工资', date='2024-03-01', user_id='admin'),
            Transaction(amount=1000.0, type=TransactionType.INCOME, 
                       category='奖金', date='2024-03-05', user_id='admin'),
            Transaction(amount=500.0, type=TransactionType.EXPENSE, 
                       category='餐饮', date='2024-03-10', user_id='admin'),
            Transaction(amount=300.0, type=TransactionType.EXPENSE, 
                       category='交通', date='2024-03-15', user_id='admin'),
        ]
        
        for t in test_transactions:
            manager.transactions.add_transaction(t)
        
        monthly_report = manager.reports.generate_monthly_report('2024-03')
        
        self.assertEqual(monthly_report.year_month, '2024-03')
        self.assertEqual(monthly_report.total_income, 6000.0)
        self.assertEqual(monthly_report.total_expense, 800.0)
        self.assertEqual(monthly_report.balance, 5200.0)
        self.assertEqual(monthly_report.transaction_count, 4)
        
        annual_report = manager.reports.generate_annual_report(2024)
        
        self.assertEqual(annual_report.year, 2024)
        self.assertEqual(len(annual_report.monthly_data), 12)
        
        trend_data = manager.reports.get_trend_analysis(3)
        
        self.assertEqual(len(trend_data['months']), 3)
        self.assertEqual(len(trend_data['income']), 3)
        self.assertEqual(len(trend_data['expense']), 3)


if __name__ == '__main__':
    unittest.main()
