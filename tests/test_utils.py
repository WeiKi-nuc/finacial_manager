"""
单元测试 - 工具层 (utils.py)

测试范围:
- Validator 类
- SecurityUtils 类
- FormatUtils 类
- DateUtils 类
- CalculationUtils 类
- 异常类 (ValidationError, AuthenticationError, DataFormatError)
"""

import unittest
from datetime import datetime, timedelta
from decimal import Decimal

from utils import (
    Validator, SecurityUtils, FormatUtils, DateUtils, CalculationUtils,
    ValidationError, AuthenticationError, DataFormatError,
    validate_transaction_data, format_report_number
)
from config import VALIDATION, CATEGORIES, REPORT_CONFIG


class TestValidationError(unittest.TestCase):
    """测试验证异常"""

    def test_raise_validation_error(self):
        """测试抛出ValidationError"""
        with self.assertRaises(ValidationError) as context:
            raise ValidationError("测试错误")
        self.assertEqual(str(context.exception), "测试错误")

    def test_catch_validation_error(self):
        """测试捕获ValidationError"""
        try:
            raise ValidationError("测试错误")
        except ValidationError as e:
            self.assertEqual(str(e), "测试错误")


class TestAuthenticationError(unittest.TestCase):
    """测试认证异常"""

    def test_raise_authentication_error(self):
        """测试抛出AuthenticationError"""
        with self.assertRaises(AuthenticationError):
            raise AuthenticationError("认证失败")


class TestDataFormatError(unittest.TestCase):
    """测试数据格式异常"""

    def test_raise_data_format_error(self):
        """测试抛出DataFormatError"""
        with self.assertRaises(DataFormatError):
            raise DataFormatError("格式错误")


class TestValidator(unittest.TestCase):
    """测试验证器类"""

    def setUp(self):
        """设置测试环境"""
        self.validator = Validator()

    # ========== validate_amount 测试 ==========

    def test_validate_amount_valid(self):
        """测试有效金额"""
        result = self.validator.validate_amount(100.50)
        self.assertEqual(result, 100.50)

    def test_validate_amount_integer(self):
        """测试整数金额"""
        result = self.validator.validate_amount(100)
        self.assertEqual(result, 100.0)

    def test_validate_amount_string_number(self):
        """测试字符串数字"""
        result = self.validator.validate_amount("200.75")
        self.assertEqual(result, 200.75)

    def test_validate_amount_decimal_precision(self):
        """测试小数精度处理"""
        result = self.validator.validate_amount(100.999)
        self.assertEqual(result, 101.0)
        result = self.validator.validate_amount(100.001)
        self.assertEqual(result, 100.0)

    def test_validate_amount_negative(self):
        """测试负数金额"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_amount(-100)
        self.assertIn("不能小于", str(context.exception))

    def test_validate_amount_zero(self):
        """测试零金额"""
        with self.assertRaises(ValidationError):
            self.validator.validate_amount(0)

    def test_validate_amount_too_small(self):
        """测试小于最小金额"""
        with self.assertRaises(ValidationError):
            self.validator.validate_amount(0.001)

    def test_validate_amount_exceeds_max(self):
        """测试超过最大金额"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_amount(VALIDATION['max_amount'] + 1)
        self.assertIn("不能超过", str(context.exception))

    def test_validate_amount_invalid_string(self):
        """测试无效字符串"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_amount("abc")
        self.assertIn("必须是数字", str(context.exception))

    def test_validate_amount_none(self):
        """测试None值"""
        with self.assertRaises(ValidationError):
            self.validator.validate_amount(None)

    def test_validate_amount_boundary_min(self):
        """测试最小边界值"""
        result = self.validator.validate_amount(VALIDATION['min_amount'])
        self.assertEqual(result, VALIDATION['min_amount'])

    def test_validate_amount_boundary_max(self):
        """测试最大边界值"""
        result = self.validator.validate_amount(VALIDATION['max_amount'])
        self.assertEqual(result, VALIDATION['max_amount'])

    # ========== validate_date 测试 ==========

    def test_validate_date_valid(self):
        """测试有效日期"""
        result = self.validator.validate_date("2024-01-15")
        self.assertEqual(result, "2024-01-15")

    def test_validate_date_invalid_format(self):
        """测试无效格式"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_date("15-01-2024")
        self.assertIn("格式错误", str(context.exception))

    def test_validate_date_invalid_separator(self):
        """测试无效分隔符"""
        with self.assertRaises(ValidationError):
            self.validator.validate_date("2024/01/15")

    def test_validate_date_too_old_year(self):
        """测试过早的年份"""
        old_year = datetime.now().year - VALIDATION['allowed_date_range_years'] - 1
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_date(f"{old_year}-01-15")
        self.assertIn("不能早于", str(context.exception))

    def test_validate_date_future_year(self):
        """测试未来年份（允许明年）"""
        future_year = datetime.now().year + 1
        result = self.validator.validate_date(f"{future_year}-01-15")
        self.assertEqual(result, f"{future_year}-01-15")

    def test_validate_date_too_far_future(self):
        """测试过远的未来"""
        far_future = datetime.now().year + 2
        with self.assertRaises(ValidationError):
            self.validator.validate_date(f"{far_future}-01-15")

    # ========== validate_category 测试 ==========

    def test_validate_category_valid_income(self):
        """测试有效收入分类"""
        result = self.validator.validate_category("工资", "income")
        self.assertEqual(result, "工资")

    def test_validate_category_valid_expense(self):
        """测试有效支出分类"""
        result = self.validator.validate_category("餐饮", "expense")
        self.assertEqual(result, "餐饮")

    def test_validate_category_with_whitespace(self):
        """测试带空格的分类"""
        result = self.validator.validate_category("  餐饮  ", "expense")
        self.assertEqual(result, "餐饮")

    def test_validate_category_invalid(self):
        """测试无效分类"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_category("不存在的分类", "expense")
        self.assertIn("无效的分类", str(context.exception))

    def test_validate_category_empty(self):
        """测试空分类"""
        with self.assertRaises(ValidationError):
            self.validator.validate_category("", "income")

    def test_validate_category_none(self):
        """测试None分类"""
        with self.assertRaises(ValidationError):
            self.validator.validate_category(None, "income")

    def test_validate_category_case_sensitive(self):
        """测试分类大小写敏感"""
        # 分类应该是大小写敏感的
        with self.assertRaises(ValidationError):
            self.validator.validate_category("GONGZI", "income")

    # ========== validate_note 测试 ==========

    def test_validate_note_valid(self):
        """测试有效备注"""
        result = self.validator.validate_note("测试备注")
        self.assertEqual(result, "测试备注")

    def test_validate_note_empty(self):
        """测试空备注"""
        result = self.validator.validate_note("")
        self.assertEqual(result, "")

    def test_validate_note_none(self):
        """测试None备注"""
        result = self.validator.validate_note(None)
        self.assertEqual(result, "")

    def test_validate_note_whitespace(self):
        """测试空白备注"""
        result = self.validator.validate_note("   ")
        self.assertEqual(result, "")

    def test_validate_note_too_long(self):
        """测试过长备注"""
        long_note = "a" * (VALIDATION['max_note_length'] + 1)
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_note(long_note)
        self.assertIn("不能超过", str(context.exception))

    def test_validate_note_max_length(self):
        """测试最大长度备注"""
        max_note = "a" * VALIDATION['max_note_length']
        result = self.validator.validate_note(max_note)
        self.assertEqual(len(result), VALIDATION['max_note_length'])

    # ========== validate_username 测试 ==========

    def test_validate_username_valid(self):
        """测试有效用户名"""
        result = self.validator.validate_username("testuser")
        self.assertEqual(result, "testuser")

    def test_validate_username_with_underscore(self):
        """测试带下划线的用户名"""
        result = self.validator.validate_username("test_user_123")
        self.assertEqual(result, "test_user_123")

    def test_validate_username_with_whitespace(self):
        """测试带空格的用户名"""
        result = self.validator.validate_username("  testuser  ")
        self.assertEqual(result, "testuser")

    def test_validate_username_empty(self):
        """测试空用户名"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_username("")
        self.assertIn("不能为空", str(context.exception))

    def test_validate_username_too_short(self):
        """测试过短用户名"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_username("ab")
        self.assertIn("至少3个字符", str(context.exception))

    def test_validate_username_too_long(self):
        """测试过长用户名"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_username("a" * 21)
        self.assertIn("不能超过20个字符", str(context.exception))

    def test_validate_username_invalid_chars(self):
        """测试无效字符"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_username("test@user")
        self.assertIn("只能包含字母、数字和下划线", str(context.exception))

    def test_validate_username_boundary_min(self):
        """测试最小边界值"""
        result = self.validator.validate_username("abc")
        self.assertEqual(result, "abc")

    def test_validate_username_boundary_max(self):
        """测试最大边界值"""
        result = self.validator.validate_username("a" * 20)
        self.assertEqual(result, "a" * 20)

    # ========== validate_password 测试 ==========

    def test_validate_password_valid(self):
        """测试有效密码"""
        result = self.validator.validate_password("password123")
        self.assertEqual(result, "password123")

    def test_validate_password_empty(self):
        """测试空密码"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_password("")
        self.assertIn("不能为空", str(context.exception))

    def test_validate_password_too_short(self):
        """测试过短密码"""
        with self.assertRaises(ValidationError) as context:
            self.validator.validate_password("12345")
        self.assertIn("至少6个字符", str(context.exception))

    def test_validate_password_boundary(self):
        """测试边界值"""
        result = self.validator.validate_password("123456")
        self.assertEqual(result, "123456")


class TestSecurityUtils(unittest.TestCase):
    """测试安全工具类"""

    def test_hash_password_with_salt(self):
        """测试带盐值的密码哈希"""
        password = "testpassword"
        salt = "testsalt123"
        hash1, returned_salt = SecurityUtils.hash_password(password, salt)
        self.assertEqual(returned_salt, salt)
        self.assertEqual(len(hash1), 64)  # SHA256 hex length

    def test_hash_password_auto_salt(self):
        """测试自动生成盐值"""
        password = "testpassword"
        hash1, salt1 = SecurityUtils.hash_password(password)
        hash2, salt2 = SecurityUtils.hash_password(password)
        self.assertNotEqual(salt1, salt2)  # 盐值应该不同
        self.assertNotEqual(hash1, hash2)  # 哈希值应该不同
        self.assertEqual(len(salt1), 64)  # 32 bytes hex encoded

    def test_hash_password_consistency(self):
        """测试哈希一致性"""
        password = "testpassword"
        salt = "testsalt"
        hash1, _ = SecurityUtils.hash_password(password, salt)
        hash2, _ = SecurityUtils.hash_password(password, salt)
        self.assertEqual(hash1, hash2)

    def test_verify_password_correct(self):
        """测试正确密码验证"""
        password = "testpassword"
        hashed, salt = SecurityUtils.hash_password(password)
        self.assertTrue(SecurityUtils.verify_password(password, hashed, salt))

    def test_verify_password_incorrect(self):
        """测试错误密码验证"""
        password = "testpassword"
        wrong_password = "wrongpassword"
        hashed, salt = SecurityUtils.hash_password(password)
        self.assertFalse(SecurityUtils.verify_password(wrong_password, hashed, salt))

    def test_verify_password_different_salt(self):
        """测试不同盐值"""
        password = "testpassword"
        hashed, salt = SecurityUtils.hash_password(password)
        wrong_salt = "wrongsalt"
        self.assertFalse(SecurityUtils.verify_password(password, hashed, wrong_salt))

    def test_generate_token(self):
        """测试令牌生成"""
        token1 = SecurityUtils.generate_token("user1")
        token2 = SecurityUtils.generate_token("user2")
        self.assertEqual(len(token1), 64)  # SHA256 hex length
        self.assertNotEqual(token1, token2)

    def test_generate_token_unique(self):
        """测试令牌唯一性"""
        token1 = SecurityUtils.generate_token("user")
        # 稍微等一下确保时间戳不同
        import time
        time.sleep(0.01)
        token2 = SecurityUtils.generate_token("user")
        self.assertNotEqual(token1, token2)


class TestFormatUtils(unittest.TestCase):
    """测试格式化工具类"""

    def test_format_currency_default(self):
        """测试默认货币格式"""
        result = FormatUtils.format_currency(1234.56)
        self.assertEqual(result, "¥1,234.56")

    def test_format_currency_custom_symbol(self):
        """测试自定义货币符号"""
        result = FormatUtils.format_currency(1234.56, "$")
        self.assertEqual(result, "$1,234.56")

    def test_format_currency_integer(self):
        """测试整数金额"""
        result = FormatUtils.format_currency(1000)
        self.assertEqual(result, "¥1,000.00")

    def test_format_currency_zero(self):
        """测试零金额"""
        result = FormatUtils.format_currency(0)
        self.assertEqual(result, "¥0.00")

    def test_format_currency_negative(self):
        """测试负数金额"""
        result = FormatUtils.format_currency(-500.50)
        self.assertEqual(result, "¥-500.50")

    def test_format_currency_large(self):
        """测试大金额"""
        result = FormatUtils.format_currency(1234567890.12)
        self.assertEqual(result, "¥1,234,567,890.12")

    def test_format_date_default(self):
        """测试默认日期格式"""
        result = FormatUtils.format_date("2024-01-15")
        self.assertEqual(result, "2024-01-15")

    def test_format_date_custom_format(self):
        """测试自定义日期格式"""
        result = FormatUtils.format_date("2024-01-15", "%Y年%m月%d日")
        self.assertEqual(result, "2024年01月15日")

    def test_format_date_invalid(self):
        """测试无效日期"""
        result = FormatUtils.format_date("invalid")
        self.assertEqual(result, "invalid")

    def test_format_percentage(self):
        """测试百分比格式"""
        result = FormatUtils.format_percentage(0.25)
        self.assertEqual(result, "25.00%")

    def test_format_percentage_custom_decimals(self):
        """测试自定义小数位"""
        result = FormatUtils.format_percentage(0.12345, 3)
        self.assertEqual(result, "12.345%")

    def test_format_percentage_zero(self):
        """测试零百分比"""
        result = FormatUtils.format_percentage(0)
        self.assertEqual(result, "0.00%")

    def test_format_percentage_one(self):
        """测试100%"""
        result = FormatUtils.format_percentage(1)
        self.assertEqual(result, "100.00%")

    def test_truncate_string_no_truncate(self):
        """测试不需要截断"""
        result = FormatUtils.truncate_string("hello", 10)
        self.assertEqual(result, "hello")

    def test_truncate_string_truncate(self):
        """测试需要截断"""
        result = FormatUtils.truncate_string("hello world", 8)
        self.assertEqual(result, "hello...")

    def test_truncate_string_exact_length(self):
        """测试精确长度"""
        result = FormatUtils.truncate_string("hello", 5)
        self.assertEqual(result, "hello")

    def test_truncate_string_custom_suffix(self):
        """测试自定义后缀"""
        result = FormatUtils.truncate_string("hello world", 8, "..")
        self.assertEqual(result, "hello ..")

    def test_truncate_string_empty(self):
        """测试空字符串"""
        result = FormatUtils.truncate_string("", 10)
        self.assertEqual(result, "")


class TestDateUtils(unittest.TestCase):
    """测试日期工具类"""

    def test_get_current_month(self):
        """测试获取当前月份"""
        result = DateUtils.get_current_month()
        self.assertEqual(len(result), 7)  # YYYY-MM
        self.assertRegex(result, r"^\d{4}-\d{2}$")

    def test_get_current_year(self):
        """测试获取当前年份"""
        result = DateUtils.get_current_year()
        current_year = datetime.now().year
        self.assertEqual(result, current_year)

    def test_get_month_range(self):
        """测试获取月份范围"""
        start, end = DateUtils.get_month_range("2024-01")
        self.assertEqual(start, "2024-01-01")
        self.assertEqual(end, "2024-01-31")

    def test_get_month_range_february_leap_year(self):
        """测试闰年二月"""
        start, end = DateUtils.get_month_range("2024-02")
        self.assertEqual(start, "2024-02-01")
        self.assertEqual(end, "2024-02-29")

    def test_get_month_range_february_normal_year(self):
        """测试非闰年二月"""
        start, end = DateUtils.get_month_range("2023-02")
        self.assertEqual(start, "2023-02-01")
        self.assertEqual(end, "2023-02-28")

    def test_get_month_range_december(self):
        """测试十二月"""
        start, end = DateUtils.get_month_range("2024-12")
        self.assertEqual(start, "2024-12-01")
        self.assertEqual(end, "2024-12-31")

    def test_get_year_range(self):
        """测试获取年份范围"""
        start, end = DateUtils.get_year_range(2024)
        self.assertEqual(start, "2024-01-01")
        self.assertEqual(end, "2024-12-31")

    def test_parse_months_default(self):
        """测试默认月份列表"""
        result = DateUtils.parse_months()
        self.assertEqual(len(result), 12)
        # 验证格式
        for month in result:
            self.assertRegex(month, r"^\d{4}-\d{2}$")

    def test_parse_months_custom(self):
        """测试自定义月份数"""
        result = DateUtils.parse_months(6)
        self.assertEqual(len(result), 6)

    def test_parse_months_sorted(self):
        """测试月份排序"""
        result = DateUtils.parse_months(12)
        self.assertEqual(result, sorted(result))


class TestCalculationUtils(unittest.TestCase):
    """测试计算工具类"""

    def test_calculate_percentage_normal(self):
        """测试正常百分比计算"""
        result = CalculationUtils.calculate_percentage(25, 100)
        self.assertEqual(result, 0.25)

    def test_calculate_percentage_zero_total(self):
        """测试总数为零"""
        result = CalculationUtils.calculate_percentage(25, 0)
        self.assertEqual(result, 0.0)

    def test_calculate_percentage_full(self):
        """测试100%"""
        result = CalculationUtils.calculate_percentage(100, 100)
        self.assertEqual(result, 1.0)

    def test_calculate_percentage_over(self):
        """测试超过100%"""
        result = CalculationUtils.calculate_percentage(150, 100)
        self.assertEqual(result, 1.5)

    def test_calculate_growth_rate_normal(self):
        """测试正常增长率"""
        result = CalculationUtils.calculate_growth_rate(110, 100)
        self.assertEqual(result, 0.1)

    def test_calculate_growth_rate_negative(self):
        """测试负增长"""
        result = CalculationUtils.calculate_growth_rate(90, 100)
        self.assertEqual(result, -0.1)

    def test_calculate_growth_rate_zero_previous(self):
        """测试前期为零"""
        result = CalculationUtils.calculate_growth_rate(100, 0)
        self.assertEqual(result, float('inf'))

    def test_calculate_growth_rate_both_zero(self):
        """测试两者都为零"""
        result = CalculationUtils.calculate_growth_rate(0, 0)
        self.assertEqual(result, 0.0)

    def test_calculate_average_normal(self):
        """测试正常平均值"""
        result = CalculationUtils.calculate_average([10, 20, 30])
        self.assertEqual(result, 20.0)

    def test_calculate_average_empty(self):
        """测试空列表"""
        result = CalculationUtils.calculate_average([])
        self.assertEqual(result, 0.0)

    def test_calculate_average_single(self):
        """测试单元素"""
        result = CalculationUtils.calculate_average([50])
        self.assertEqual(result, 50.0)

    def test_calculate_average_precision(self):
        """测试精度"""
        result = CalculationUtils.calculate_average([10, 20, 30])
        self.assertEqual(result, 20.0)

    def test_calculate_median_odd(self):
        """测试奇数个中位数"""
        result = CalculationUtils.calculate_median([3, 1, 2])
        self.assertEqual(result, 2)

    def test_calculate_median_even(self):
        """测试偶数个中位数"""
        result = CalculationUtils.calculate_median([1, 2, 3, 4])
        self.assertEqual(result, 2.5)

    def test_calculate_median_empty(self):
        """测试空列表"""
        result = CalculationUtils.calculate_median([])
        self.assertEqual(result, 0.0)

    def test_calculate_median_single(self):
        """测试单元素"""
        result = CalculationUtils.calculate_median([42])
        self.assertEqual(result, 42)

    def test_calculate_median_unsorted(self):
        """测试未排序列表"""
        result = CalculationUtils.calculate_median([5, 2, 8, 1, 9])
        self.assertEqual(result, 5)


class TestHelperFunctions(unittest.TestCase):
    """测试辅助函数"""

    def test_validate_transaction_data_valid(self):
        """测试有效交易数据验证"""
        result = validate_transaction_data(
            amount=100.00,
            trans_type="income",
            category="工资",
            date="2024-01-15",
            note="测试"
        )
        self.assertEqual(result['amount'], 100.00)
        self.assertEqual(result['type'], "income")
        self.assertEqual(result['category'], "工资")

    def test_validate_transaction_data_invalid_amount(self):
        """测试无效金额"""
        with self.assertRaises(ValidationError):
            validate_transaction_data(
                amount=-100,
                trans_type="income",
                category="工资",
                date="2024-01-15"
            )

    def test_validate_transaction_data_invalid_category(self):
        """测试无效分类"""
        with self.assertRaises(ValidationError):
            validate_transaction_data(
                amount=100,
                trans_type="income",
                category="不存在的分类",
                date="2024-01-15"
            )

    def test_format_report_number_currency(self):
        """测试货币格式报表数字"""
        result = format_report_number(1234.56, is_currency=True)
        self.assertEqual(result, "¥1,234.56")

    def test_format_report_number_non_currency(self):
        """测试非货币格式报表数字"""
        result = format_report_number(1234.56, is_currency=False)
        self.assertEqual(result, "1,234.56")


if __name__ == '__main__':
    unittest.main()
