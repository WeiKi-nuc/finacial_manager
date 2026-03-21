"""
utils.py 单元测试 - 工具层测试
"""

import os
import sys
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import (
    Validator, SecurityUtils, FormatUtils, DateUtils, CalculationUtils,
    ValidationError, AuthenticationError, DataFormatError,
    validate_transaction_data, format_report_number
)
from config import VALIDATION, CATEGORIES


class TestValidationError(unittest.TestCase):
    """ValidationError 异常测试"""
    
    def test_validation_error_creation(self):
        """测试验证异常创建"""
        error = ValidationError('测试错误')
        self.assertEqual(str(error), '测试错误')
    
    def test_validation_error_raise(self):
        """测试验证异常抛出"""
        with self.assertRaises(ValidationError) as context:
            raise ValidationError('金额无效')
        self.assertEqual(str(context.exception), '金额无效')


class TestAuthenticationError(unittest.TestCase):
    """AuthenticationError 异常测试"""
    
    def test_authentication_error_creation(self):
        """测试认证异常创建"""
        error = AuthenticationError('认证失败')
        self.assertEqual(str(error), '认证失败')
    
    def test_authentication_error_raise(self):
        """测试认证异常抛出"""
        with self.assertRaises(AuthenticationError):
            raise AuthenticationError('密码错误')


class TestDataFormatError(unittest.TestCase):
    """DataFormatError 异常测试"""
    
    def test_data_format_error_creation(self):
        """测试数据格式异常创建"""
        error = DataFormatError('格式错误')
        self.assertEqual(str(error), '格式错误')


class TestValidator(unittest.TestCase):
    """Validator 类测试"""
    
    def setUp(self):
        self.validator = Validator()
    
    def test_validate_amount_valid(self):
        """测试有效金额验证"""
        self.assertEqual(self.validator.validate_amount(100.50), 100.50)
        self.assertEqual(self.validator.validate_amount(100), 100.0)
        self.assertEqual(self.validator.validate_amount('200.75'), 200.75)
        self.assertEqual(self.validator.validate_amount(0.01), 0.01)
    
    def test_validate_amount_boundary(self):
        """测试金额边界值"""
        self.assertEqual(self.validator.validate_amount(VALIDATION['min_amount']), VALIDATION['min_amount'])
        self.assertEqual(self.validator.validate_amount(VALIDATION['max_amount']), VALIDATION['max_amount'])
    
    def test_validate_amount_negative(self):
        """测试负数金额"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_amount(-100)
        self.assertIn('不能小于', str(context.exception))
    
    def test_validate_amount_exceed_max(self):
        """测试超限额金额"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_amount(VALIDATION['max_amount'] + 1)
        self.assertIn('不能超过', str(context.exception))
    
    def test_validate_amount_non_numeric(self):
        """测试非数字金额"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_amount('abc')
        self.assertIn('必须是数字', str(context.exception))
        
        with self.assertRaises(ValidationError):
            self.validator.validate_amount(None)
    
    def test_validate_amount_precision(self):
        """测试金额精度处理"""
        result = self.validator.validate_amount(100.456)
        self.assertEqual(result, 100.46)
        
        result = self.validator.validate_amount(100.454)
        self.assertEqual(result, 100.45)
    
    def test_validate_date_valid(self):
        """测试有效日期验证"""
        self.assertEqual(self.validator.validate_date('2024-01-15'), '2024-01-15')
        self.assertEqual(self.validator.validate_date('2024-12-31'), '2024-12-31')
    
    def test_validate_date_invalid_format(self):
        """测试无效日期格式"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_date('2024/01/15')
        self.assertIn('格式错误', str(context.exception))
        
        with self.assertRaises(ValidationError):
            self.validator.validate_date('invalid')
        
        with self.assertRaises(ValidationError):
            self.validator.validate_date('01-15-2024')
    
    def test_validate_date_boundary(self):
        """测试边界日期"""
        now = datetime.now()
        valid_date = now.strftime('%Y-%m-%d')
        self.assertEqual(self.validator.validate_date(valid_date), valid_date)
    
    def test_validate_date_too_old(self):
        """测试过早日期"""
        old_year = datetime.now().year - VALIDATION['allowed_date_range_years'] - 1
        old_date = f'{old_year}-01-01'
        
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_date(old_date)
        self.assertIn('不能早于', str(context.exception))
    
    def test_validate_date_future(self):
        """测试未来日期"""
        future_year = datetime.now().year + 2
        future_date = f'{future_year}-01-01'
        
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_date(future_date)
        self.assertIn('不能超过明年', str(context.exception))
    
    def test_validate_category_valid(self):
        """测试有效分类验证"""
        self.assertEqual(self.validator.validate_category('工资', 'income'), '工资')
        self.assertEqual(self.validator.validate_category('餐饮', 'expense'), '餐饮')
    
    def test_validate_category_invalid(self):
        """测试无效分类"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_category('不存在的分类', 'expense')
        self.assertIn('无效的分类', str(context.exception))
    
    def test_validate_category_empty(self):
        """测试空分类"""
        with self.assertRaises(ValidationError):
            self.validator.validate_category('', 'expense')
        
        with self.assertRaises(ValidationError):
            self.validator.validate_category(None, 'expense')
    
    def test_validate_note_valid(self):
        """测试有效备注"""
        self.assertEqual(self.validator.validate_note('测试备注'), '测试备注')
        self.assertEqual(self.validator.validate_note(''), '')
        self.assertEqual(self.validator.validate_note(None), '')
    
    def test_validate_note_too_long(self):
        """测试过长备注"""
        long_note = 'a' * (VALIDATION['max_note_length'] + 1)
        with self.assertRaises(ValidationError):
            self.validator.validate_note(long_note)
    
    def test_validate_username_valid(self):
        """测试有效用户名"""
        self.assertEqual(self.validator.validate_username('admin'), 'admin')
        self.assertEqual(self.validator.validate_username('test_user'), 'test_user')
        self.assertEqual(self.validator.validate_username('user123'), 'user123')
    
    def test_validate_username_empty(self):
        """测试空用户名"""
        with self.assertRaises(ValidationError):
            self.validator.validate_username('')
        
        with self.assertRaises(ValidationError):
            self.validator.validate_username(None)
    
    def test_validate_username_too_short(self):
        """测试过短用户名"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_username('ab')
        self.assertIn('至少3个字符', str(context.exception))
    
    def test_validate_username_too_long(self):
        """测试过长用户名"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_username('a' * 21)
        self.assertIn('不能超过20个字符', str(context.exception))
    
    def test_validate_username_invalid_chars(self):
        """测试无效字符用户名"""
        with self.assertRaises(ValidationError):
            self.validator.validate_username('test-user')
        
        with self.assertRaises(ValidationError):
            self.validator.validate_username('test@user')
        
        with self.assertRaises(ValidationError):
            self.validator.validate_username('测试用户')
    
    def test_validate_password_valid(self):
        """测试有效密码"""
        self.assertEqual(self.validator.validate_password('password123'), 'password123')
        self.assertEqual(self.validator.validate_password('123456'), '123456')
    
    def test_validate_password_empty(self):
        """测试空密码"""
        with self.assertRaises(ValidationError):
            self.validator.validate_password('')
        
        with self.assertRaises(ValidationError):
            self.validator.validate_password(None)
    
    def test_validate_password_too_short(self):
        """测试过短密码"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_password('12345')
        self.assertIn('至少6个字符', str(context.exception))


class TestSecurityUtils(unittest.TestCase):
    """SecurityUtils 类测试"""
    
    def test_hash_password(self):
        """测试密码哈希生成"""
        password = 'test_password'
        hashed, salt = SecurityUtils.hash_password(password)
        
        self.assertIsInstance(hashed, str)
        self.assertIsInstance(salt, str)
        self.assertEqual(len(hashed), 64)
        self.assertEqual(len(salt), 64)
    
    def test_hash_password_with_salt(self):
        """测试带盐值的密码哈希"""
        password = 'test_password'
        salt = 'test_salt_value'
        hashed1, returned_salt = SecurityUtils.hash_password(password, salt)
        
        self.assertEqual(salt, returned_salt)
        
        hashed2, _ = SecurityUtils.hash_password(password, salt)
        self.assertEqual(hashed1, hashed2)
    
    def test_hash_password_different_salts(self):
        """测试不同盐值产生不同哈希"""
        password = 'test_password'
        hashed1, salt1 = SecurityUtils.hash_password(password)
        hashed2, salt2 = SecurityUtils.hash_password(password)
        
        self.assertNotEqual(salt1, salt2)
        self.assertNotEqual(hashed1, hashed2)
    
    def test_verify_password_correct(self):
        """测试正确密码验证"""
        password = 'test_password'
        hashed, salt = SecurityUtils.hash_password(password)
        
        self.assertTrue(SecurityUtils.verify_password(password, hashed, salt))
    
    def test_verify_password_incorrect(self):
        """测试错误密码验证"""
        password = 'test_password'
        wrong_password = 'wrong_password'
        hashed, salt = SecurityUtils.hash_password(password)
        
        self.assertFalse(SecurityUtils.verify_password(wrong_password, hashed, salt))
    
    def test_generate_token(self):
        """测试令牌生成"""
        token = SecurityUtils.generate_token('test_user')
        
        self.assertIsInstance(token, str)
        self.assertEqual(len(token), 64)
    
    def test_generate_token_uniqueness(self):
        """测试令牌唯一性"""
        import time
        token1 = SecurityUtils.generate_token('test_user')
        time.sleep(0.01)
        token2 = SecurityUtils.generate_token('test_user')
        
        self.assertNotEqual(token1, token2)


class TestFormatUtils(unittest.TestCase):
    """FormatUtils 类测试"""
    
    def test_format_currency_default(self):
        """测试默认货币格式化"""
        result = FormatUtils.format_currency(1234.56)
        self.assertEqual(result, '¥1,234.56')
    
    def test_format_currency_custom_symbol(self):
        """测试自定义货币符号"""
        result = FormatUtils.format_currency(1234.56, '$')
        self.assertEqual(result, '$1,234.56')
    
    def test_format_currency_zero(self):
        """测试零值格式化"""
        result = FormatUtils.format_currency(0)
        self.assertEqual(result, '¥0.00')
    
    def test_format_currency_large(self):
        """测试大数值格式化"""
        result = FormatUtils.format_currency(1234567.89)
        self.assertEqual(result, '¥1,234,567.89')
    
    def test_format_date_default(self):
        """测试默认日期格式化"""
        result = FormatUtils.format_date('2024-01-15')
        self.assertEqual(result, '2024-01-15')
    
    def test_format_date_custom_format(self):
        """测试自定义日期格式"""
        result = FormatUtils.format_date('2024-01-15', '%Y年%m月%d日')
        self.assertEqual(result, '2024年01月15日')
    
    def test_format_date_invalid(self):
        """测试无效日期格式化"""
        result = FormatUtils.format_date('invalid')
        self.assertEqual(result, 'invalid')
    
    def test_format_percentage(self):
        """测试百分比格式化"""
        result = FormatUtils.format_percentage(0.25)
        self.assertEqual(result, '25.00%')
        
        result = FormatUtils.format_percentage(0.12345, 4)
        self.assertEqual(result, '12.3450%')
    
    def test_truncate_string_short(self):
        """测试短字符串截断"""
        result = FormatUtils.truncate_string('short', 10)
        self.assertEqual(result, 'short')
    
    def test_truncate_string_long(self):
        """测试长字符串截断"""
        result = FormatUtils.truncate_string('this is a long string', 10)
        self.assertEqual(result, 'this is...')
    
    def test_truncate_string_custom_suffix(self):
        """测试自定义后缀截断"""
        result = FormatUtils.truncate_string('this is a long string', 10, '…')
        self.assertEqual(result, 'this is a…')


class TestDateUtils(unittest.TestCase):
    """DateUtils 类测试"""
    
    def test_get_current_month(self):
        """测试获取当前月份"""
        result = DateUtils.get_current_month()
        expected = datetime.now().strftime('%Y-%m')
        self.assertEqual(result, expected)
    
    def test_get_current_year(self):
        """测试获取当前年份"""
        result = DateUtils.get_current_year()
        self.assertEqual(result, datetime.now().year)
    
    def test_get_month_range(self):
        """测试获取月份范围"""
        start, end = DateUtils.get_month_range('2024-01')
        self.assertEqual(start, '2024-01-01')
        self.assertEqual(end, '2024-01-31')
        
        start, end = DateUtils.get_month_range('2024-02')
        self.assertEqual(start, '2024-02-01')
        self.assertEqual(end, '2024-02-29')
        
        start, end = DateUtils.get_month_range('2024-12')
        self.assertEqual(start, '2024-12-01')
        self.assertEqual(end, '2024-12-31')
    
    def test_get_month_range_leap_year(self):
        """测试闰年二月"""
        start, end = DateUtils.get_month_range('2024-02')
        self.assertEqual(end, '2024-02-29')
        
        start, end = DateUtils.get_month_range('2023-02')
        self.assertEqual(end, '2023-02-28')
    
    def test_get_year_range(self):
        """测试获取年份范围"""
        start, end = DateUtils.get_year_range(2024)
        self.assertEqual(start, '2024-01-01')
        self.assertEqual(end, '2024-12-31')
    
    def test_parse_months(self):
        """测试解析月份列表"""
        result = DateUtils.parse_months(3)
        self.assertEqual(len(result), 3)
        self.assertTrue(all('-' in m for m in result))
        
        result = DateUtils.parse_months(12)
        self.assertEqual(len(result), 12)


class TestCalculationUtils(unittest.TestCase):
    """CalculationUtils 类测试"""
    
    def test_calculate_percentage(self):
        """测试百分比计算"""
        result = CalculationUtils.calculate_percentage(25, 100)
        self.assertEqual(result, 0.25)
        
        result = CalculationUtils.calculate_percentage(1, 3)
        self.assertEqual(result, round(1/3, 4))
    
    def test_calculate_percentage_zero_total(self):
        """测试总值为零的百分比"""
        result = CalculationUtils.calculate_percentage(50, 0)
        self.assertEqual(result, 0.0)
    
    def test_calculate_growth_rate(self):
        """测试增长率计算"""
        result = CalculationUtils.calculate_growth_rate(120, 100)
        self.assertEqual(result, 0.2)
        
        result = CalculationUtils.calculate_growth_rate(80, 100)
        self.assertEqual(result, -0.2)
    
    def test_calculate_growth_rate_zero_previous(self):
        """测试前值为零的增长率"""
        result = CalculationUtils.calculate_growth_rate(100, 0)
        self.assertEqual(result, float('inf'))
        
        result = CalculationUtils.calculate_growth_rate(0, 0)
        self.assertEqual(result, 0.0)
    
    def test_calculate_average(self):
        """测试平均值计算"""
        result = CalculationUtils.calculate_average([10, 20, 30])
        self.assertEqual(result, 20.0)
        
        result = CalculationUtils.calculate_average([100, 200])
        self.assertEqual(result, 150.0)
    
    def test_calculate_average_empty(self):
        """测试空列表平均值"""
        result = CalculationUtils.calculate_average([])
        self.assertEqual(result, 0.0)
    
    def test_calculate_median_odd(self):
        """测试奇数个数中位数"""
        result = CalculationUtils.calculate_median([1, 2, 3, 4, 5])
        self.assertEqual(result, 3)
        
        result = CalculationUtils.calculate_median([5, 1, 3, 2, 4])
        self.assertEqual(result, 3)
    
    def test_calculate_median_even(self):
        """测试偶数个数中位数"""
        result = CalculationUtils.calculate_median([1, 2, 3, 4])
        self.assertEqual(result, 2.5)
        
        result = CalculationUtils.calculate_median([10, 20, 30, 40])
        self.assertEqual(result, 25.0)
    
    def test_calculate_median_empty(self):
        """测试空列表中位数"""
        result = CalculationUtils.calculate_median([])
        self.assertEqual(result, 0.0)


class TestValidateTransactionData(unittest.TestCase):
    """validate_transaction_data 函数测试"""
    
    def test_validate_transaction_data_valid(self):
        """测试有效交易数据验证"""
        result = validate_transaction_data(
            amount=100.0,
            trans_type='income',
            category='工资',
            date='2024-01-15',
            note='测试'
        )
        
        self.assertEqual(result['amount'], 100.0)
        self.assertEqual(result['type'], 'income')
        self.assertEqual(result['category'], '工资')
        self.assertEqual(result['date'], '2024-01-15')
        self.assertEqual(result['note'], '测试')
    
    def test_validate_transaction_data_invalid_amount(self):
        """测试无效金额交易数据"""
        with self.assertRaises(ValidationError):
            validate_transaction_data(
                amount=-100,
                trans_type='income',
                category='工资',
                date='2024-01-15'
            )
    
    def test_validate_transaction_data_invalid_category(self):
        """测试无效分类交易数据"""
        with self.assertRaises(ValidationError):
            validate_transaction_data(
                amount=100,
                trans_type='income',
                category='无效分类',
                date='2024-01-15'
            )


class TestFormatReportNumber(unittest.TestCase):
    """format_report_number 函数测试"""
    
    def test_format_report_number_currency(self):
        """测试货币格式化"""
        result = format_report_number(1234.56, is_currency=True)
        self.assertEqual(result, '¥1,234.56')
    
    def test_format_report_number_non_currency(self):
        """测试非货币格式化"""
        result = format_report_number(1234.56, is_currency=False)
        self.assertEqual(result, '1,234.56')


if __name__ == '__main__':
    unittest.main()
