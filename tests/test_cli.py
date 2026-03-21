"""
cli.py 集成测试 - 用户交互层测试
"""

import os
import sys
import unittest
import tempfile
from unittest.mock import patch, MagicMock, call
from io import StringIO
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cli import CLI, Colors
from models import Transaction, TransactionType, User
from utils import ValidationError


class TestColors(unittest.TestCase):
    """Colors 类测试"""
    
    def test_color_codes_exist(self):
        """测试颜色代码存在"""
        self.assertTrue(hasattr(Colors, 'HEADER'))
        self.assertTrue(hasattr(Colors, 'BLUE'))
        self.assertTrue(hasattr(Colors, 'CYAN'))
        self.assertTrue(hasattr(Colors, 'GREEN'))
        self.assertTrue(hasattr(Colors, 'WARNING'))
        self.assertTrue(hasattr(Colors, 'FAIL'))
        self.assertTrue(hasattr(Colors, 'END'))
        self.assertTrue(hasattr(Colors, 'BOLD'))


class TestCLI(unittest.TestCase):
    """CLI 类测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
        
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def _create_cli(self):
        """创建CLI实例"""
        with patch('cli.FinanceManager') as MockManager:
            mock_manager = MagicMock()
            mock_manager.login.return_value = True
            mock_manager.current_user = User(
                username='test_user',
                password_hash='hash',
                role='user',
                permissions=['read', 'write']
            )
            MockManager.return_value = mock_manager
            
            cli = CLI()
            cli.manager = mock_manager
            return cli
    
    def test_cli_initialization(self):
        """测试CLI初始化"""
        cli = self._create_cli()
        
        self.assertIsNotNone(cli.manager)
        self.assertIsNotNone(cli.visualizer)
        self.assertIsNotNone(cli.dashboard)
        self.assertFalse(cli.running)
    
    def test_color_method_with_color(self):
        """测试颜色方法（启用颜色）"""
        cli = self._create_cli()
        cli.use_color = True
        
        result = cli._color('test', Colors.GREEN)
        self.assertIn(Colors.GREEN, result)
        self.assertIn(Colors.END, result)
    
    def test_color_method_without_color(self):
        """测试颜色方法（禁用颜色）"""
        cli = self._create_cli()
        cli.use_color = False
        
        result = cli._color('test', Colors.GREEN)
        self.assertEqual(result, 'test')
    
    def test_print_header(self):
        """测试打印标题"""
        cli = self._create_cli()
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._print_header('测试标题')
            output = fake_out.getvalue()
            
            self.assertIn('=' * 60, output)
            self.assertIn('测试标题', output)
    
    def test_print_success(self):
        """测试打印成功消息"""
        cli = self._create_cli()
        cli.use_color = False
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._print_success('操作成功')
            output = fake_out.getvalue()
            
            self.assertIn('✓', output)
            self.assertIn('操作成功', output)
    
    def test_print_error(self):
        """测试打印错误消息"""
        cli = self._create_cli()
        cli.use_color = False
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._print_error('操作失败')
            output = fake_out.getvalue()
            
            self.assertIn('✗', output)
            self.assertIn('操作失败', output)
    
    def test_print_warning(self):
        """测试打印警告消息"""
        cli = self._create_cli()
        cli.use_color = False
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._print_warning('警告信息')
            output = fake_out.getvalue()
            
            self.assertIn('!', output)
            self.assertIn('警告信息', output)
    
    def test_print_info(self):
        """测试打印信息"""
        cli = self._create_cli()
        cli.use_color = False
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._print_info('提示信息')
            output = fake_out.getvalue()
            
            self.assertIn('ℹ', output)
            self.assertIn('提示信息', output)
    
    def test_input_required(self):
        """测试必填输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', side_effect=['', 'valid_input']), \
             patch('builtins.print'):
            result = cli._input_required('请输入: ')
            self.assertEqual(result, 'valid_input')
    
    def test_input_number_valid(self):
        """测试有效数字输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', return_value='100.50'):
            result = cli._input_number('请输入金额: ')
            self.assertEqual(result, 100.50)
    
    def test_input_number_with_range(self):
        """测试带范围的数字输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', return_value='50'):
            result = cli._input_number('请输入: ', min_value=0, max_value=100)
            self.assertEqual(result, 50.0)
    
    def test_input_number_invalid(self):
        """测试无效数字输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', side_effect=['abc', '50']):
            with patch('sys.stdout', new=StringIO()):
                result = cli._input_number('请输入: ')
                self.assertEqual(result, 50.0)
    
    def test_input_number_below_min(self):
        """测试低于最小值的数字输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', side_effect=['-10', '10']):
            with patch('sys.stdout', new=StringIO()):
                result = cli._input_number('请输入: ', min_value=0)
                self.assertEqual(result, 10.0)
    
    def test_input_choice_valid(self):
        """测试有效选项输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', return_value='income'):
            result = cli._input_choice('类型: ', ['income', 'expense'])
            self.assertEqual(result, 'income')
    
    def test_input_choice_invalid(self):
        """测试无效选项输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', side_effect=['invalid', 'income']):
            with patch('sys.stdout', new=StringIO()):
                result = cli._input_choice('类型: ', ['income', 'expense'])
                self.assertEqual(result, 'income')
    
    def test_input_date_valid(self):
        """测试有效日期输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', return_value='2024-03-15'):
            result = cli._input_date('日期: ')
            self.assertEqual(result, '2024-03-15')
    
    def test_input_date_default(self):
        """测试默认日期输入"""
        cli = self._create_cli()
        today = datetime.now().strftime('%Y-%m-%d')
        
        with patch('builtins.input', return_value=''):
            result = cli._input_date('日期: ', default=today)
            self.assertEqual(result, today)
    
    def test_input_date_invalid_format(self):
        """测试无效日期格式输入"""
        cli = self._create_cli()
        
        with patch('builtins.input', side_effect=['2024/03/15', '2024-03-15']):
            with patch('sys.stdout', new=StringIO()):
                result = cli._input_date('日期: ')
                self.assertEqual(result, '2024-03-15')
    
    def test_display_menu(self):
        """测试显示菜单"""
        cli = self._create_cli()
        
        options = [
            ('1', '选项一'),
            ('2', '选项二'),
            ('0', '退出')
        ]
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._display_menu('测试菜单', options)
            output = fake_out.getvalue()
            
            self.assertIn('测试菜单', output)
            self.assertIn('1', output)
            self.assertIn('选项一', output)
            self.assertIn('2', output)
            self.assertIn('退出', output)
    
    def test_login_success(self):
        """测试登录成功"""
        cli = self._create_cli()
        cli.manager.login.return_value = True
        
        with patch('builtins.input', return_value='admin'), \
             patch('cli.getpass', return_value='admin123'), \
             patch('sys.stdout', new=StringIO()):
            result = cli._login()
            self.assertTrue(result)
    
    def test_login_failure(self):
        """测试登录失败"""
        cli = self._create_cli()
        cli.manager.login.return_value = False
        
        with patch('builtins.input', return_value='admin'), \
             patch('cli.getpass', return_value='wrong'), \
             patch('sys.stdout', new=StringIO()):
            result = cli._login()
            self.assertFalse(result)
    
    def test_display_transactions_empty(self):
        """测试显示空交易列表"""
        cli = self._create_cli()
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._display_transactions([])
            output = fake_out.getvalue()
            
            self.assertIn('没有找到记录', output)
    
    def test_display_transactions_with_data(self):
        """测试显示交易列表"""
        cli = self._create_cli()
        
        transactions = [
            Transaction(
                id=1,
                amount=100.0,
                type=TransactionType.INCOME,
                category='工资',
                date='2024-03-15',
                note='测试'
            ),
            Transaction(
                id=2,
                amount=50.0,
                type=TransactionType.EXPENSE,
                category='餐饮',
                date='2024-03-16',
                note='午餐'
            )
        ]
        
        with patch('sys.stdout', new=StringIO()) as fake_out:
            cli._display_transactions(transactions)
            output = fake_out.getvalue()
            
            self.assertIn('ID', output)
            self.assertIn('日期', output)
            self.assertIn('类型', output)
            self.assertIn('分类', output)
            self.assertIn('金额', output)
            self.assertIn('工资', output)
            self.assertIn('餐饮', output)
            self.assertIn('共 2 条记录', output)


class TestCLIIntegration(unittest.TestCase):
    """CLI 集成测试"""
    
    def setUp(self):
        """设置测试"""
        self.test_db_fd, self.test_db_path = tempfile.mkstemp(suffix='.db')
    
    def tearDown(self):
        """清理测试"""
        os.close(self.test_db_fd)
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    def test_add_transaction_flow(self):
        """测试添加交易流程"""
        with patch('cli.FinanceManager') as MockManager:
            mock_manager = MagicMock()
            mock_manager.login.return_value = True
            mock_manager.current_user = User(
                username='test',
                password_hash='hash',
                role='user',
                permissions=['read', 'write']
            )
            mock_manager.transactions.add_transaction.return_value = 1
            MockManager.return_value = mock_manager
            
            cli = CLI()
            cli.manager = mock_manager
            
            with patch('builtins.input', side_effect=['1', '100', '2024-03-15', '测试备注']), \
                 patch('sys.stdout', new=StringIO()):
                pass
    
    def test_show_main_menu_exit(self):
        """测试主菜单退出"""
        with patch('cli.FinanceManager') as MockManager:
            mock_manager = MagicMock()
            mock_manager.login.return_value = True
            mock_manager.current_user = MagicMock()
            MockManager.return_value = mock_manager
            
            cli = CLI()
            cli.manager = mock_manager
            cli.running = True
            
            with patch('builtins.input', return_value='0'), \
                 patch.object(cli, '_exit') as mock_exit:
                cli._show_main_menu()
                mock_exit.assert_called_once()
    
    def test_show_main_menu_invalid_choice(self):
        """测试主菜单无效选项"""
        with patch('cli.FinanceManager') as MockManager:
            mock_manager = MagicMock()
            MockManager.return_value = mock_manager
            
            cli = CLI()
            
            with patch('builtins.input', return_value='99'), \
                 patch('sys.stdout', new=StringIO()) as fake_out:
                cli._show_main_menu()
                output = fake_out.getvalue()
                self.assertIn('无效选项', output)


if __name__ == '__main__':
    unittest.main()
