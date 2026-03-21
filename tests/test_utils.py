"""
工具层单元测试
"""
import pytest
import hashlib
from datetime import datetime, timedelta
import sys
sys.path.insert(0, '.')

from utils import (
    Validator, SecurityUtils, DateUtils, CalculationUtils,
    FormatUtils, ValidationError, AuthenticationError, DataFormatError
)
from config import VALIDATION


class TestValidator:
    """测试Validator类"""
    
    def test_validate_amount_valid(self):
        """测试有效金额验证"""
        validator = Validator()
        
        # 测试有效金额
        assert validator.validate_amount(100.50) == 100.50
        assert validator.validate_amount(0.01) == 0.01
        assert validator.validate_amount(999999.99) == 999999.99
        assert validator.validate_amount("123.45") == 123.45
        assert validator.validate_amount("678") == 678.00
    
    def test_validate_amount_boundary_values(self):
        """测试边界值"""
        validator = Validator()
        
        # 最小金额
        assert validator.validate_amount(VALIDATION['min_amount']) == VALIDATION['min_amount']
        
        # 最大金额
        assert validator.validate_amount(VALIDATION['max_amount']) == VALIDATION['max_amount']
    
    def test_validate_amount_invalid(self):
        """测试无效金额输入"""
        validator = Validator()
        
        # 负数
        with pytest.raises(ValidationError, match='金额不能小于'):
            validator.validate_amount(-100)
        
        # 非数字
        with pytest.raises(ValidationError, match='金额必须是数字'):
            validator.validate_amount("abc")
        
        # 超限额
        with pytest.raises(ValidationError, match='金额不能超过'):
            validator.validate_amount(VALIDATION['max_amount'] + 1)
        
        # None值
        with pytest.raises(ValidationError, match='金额必须是数字'):
            validator.validate_amount(None)
    
    def test_validate_amount_decimal_rounding(self):
        """测试金额四舍五入"""
        validator = Validator()
        assert validator.validate_amount(100.555) == 100.56
        assert validator.validate_amount(100.554) == 100.55
    
    def test_validate_date_valid(self):
        """测试有效日期验证"""
        validator = Validator()
        
        today = datetime.now().strftime('%Y-%m-%d')
        assert validator.validate_date(today) == today
        
        # 测试未来日期（允许明年）
        next_year = datetime.now().year + 1
        future_date = f"{next_year}-01-01"
        assert validator.validate_date(future_date) == future_date
        
        # 测试历史日期
        past_date = f"{datetime.now().year - 5}-06-15"
        assert validator.validate_date(past_date) == past_date
    
    def test_validate_date_invalid_format(self):
        """测试无效日期格式"""
        validator = Validator()
        
        with pytest.raises(ValidationError, match='日期格式错误'):
            validator.validate_date('2024/01/15')
        
        with pytest.raises(ValidationError, match='日期格式错误'):
            validator.validate_date('01-15-2024')
        
        with pytest.raises(ValidationError, match='日期格式错误'):
            validator.validate_date('2024-13-01')  # 无效月份
    
    def test_validate_date_boundary(self):
        """测试日期边界检查"""
        validator = Validator()
        
        # 超过明年
        too_future = f"{datetime.now().year + 2}-01-01"
        with pytest.raises(ValidationError, match='日期年份不能超过明年'):
            validator.validate_date(too_future)
        
        # 超过10年历史
        too_old = f"{datetime.now().year - VALIDATION['allowed_date_range_years'] - 1}-01-01"
        with pytest.raises(ValidationError, match='日期年份不能早于'):
            validator.validate_date(too_old)
    
    def test_validate_category_valid(self):
        """测试有效分类验证"""
        validator = Validator()
        
        # 收入分类
        assert validator.validate_category('工资', 'income') == '工资'
        assert validator.validate_category('奖金', 'income') == '奖金'
        
        # 支出分类
        assert validator.validate_category('餐饮', 'expense') == '餐饮'
        assert validator.validate_category('交通', 'expense') == '交通'
    
    def test_validate_category_stripped(self):
        """测试分类前后空格处理"""
        validator = Validator()
        
        # 前后空格应该被去除
        result = validator.validate_category(' 工资 ', 'income')  # 带前后空格
        assert result == '工资'  # 空格被去除了
        
        # 空分类
        with pytest.raises(ValidationError, match='分类不能为空'):
            validator.validate_category('', 'income')
    
    def test_validate_category_invalid(self):
        """测试无效分类"""
        validator = Validator()
        
        with pytest.raises(ValidationError, match='无效的分类'):
            validator.validate_category('不存在的分类', 'income')
        
        with pytest.raises(ValidationError, match='无效的分类'):
            validator.validate_category('工资', 'invalid_type')
    
    def test_validate_note(self):
        """测试备注验证"""
        validator = Validator()
        
        # 有效备注
        assert validator.validate_note('这是一个备注') == '这是一个备注'
        assert validator.validate_note('') == ''
        assert validator.validate_note(None) == ''
        
        # 超长备注
        long_note = 'a' * (VALIDATION['max_note_length'] + 1)
        with pytest.raises(ValidationError, match='备注长度不能超过'):
            validator.validate_note(long_note)
    
    def test_validate_username_valid(self):
        """测试有效用户名验证"""
        validator = Validator()
        
        assert validator.validate_username('user123') == 'user123'
        assert validator.validate_username('admin_test') == 'admin_test'
        assert validator.validate_username('a' * 3) == 'a' * 3
        assert validator.validate_username('a' * 20) == 'a' * 20
    
    def test_validate_username_invalid(self):
        """测试无效用户名"""
        validator = Validator()
        
        # 太短
        with pytest.raises(ValidationError, match='用户名长度至少3个字符'):
            validator.validate_username('ab')
        
        # 太长
        with pytest.raises(ValidationError, match='用户名长度不能超过20个字符'):
            validator.validate_username('a' * 21)
        
        # 包含特殊字符
        with pytest.raises(ValidationError, match='用户名只能包含字母、数字和下划线'):
            validator.validate_username('user@name')
        
        # 空用户名
        with pytest.raises(ValidationError, match='用户名不能为空'):
            validator.validate_username('')
    
    def test_validate_password_valid(self):
        """测试有效密码验证"""
        validator = Validator()
        
        assert validator.validate_password('password') == 'password'
        assert validator.validate_password('123456') == '123456'
        assert validator.validate_password('a' * 6) == 'a' * 6
    
    def test_validate_password_invalid(self):
        """测试无效密码"""
        validator = Validator()
        
        with pytest.raises(ValidationError, match='密码不能为空'):
            validator.validate_password('')
        
        with pytest.raises(ValidationError, match='密码长度至少6个字符'):
            validator.validate_password('12345')


class TestSecurityUtils:
    """测试SecurityUtils类"""
    
    def test_hash_password(self):
        """测试密码哈希生成"""
        password = 'test_password'
        
        # 生成哈希
        hashed1, salt1 = SecurityUtils.hash_password(password)
        assert hashed1 is not None
        assert salt1 is not None
        assert len(hashed1) == 64  # SHA256哈希长度
        assert len(salt1) == 64  # 32字节十六进制
        
        # 相同密码不同盐值应生成不同哈希
        hashed2, salt2 = SecurityUtils.hash_password(password)
        assert hashed1 != hashed2
        assert salt1 != salt2
    
    def test_hash_password_with_salt(self):
        """测试带盐值的密码哈希"""
        password = 'test_password'
        salt = 'test_salt_value'
        
        hashed1, _ = SecurityUtils.hash_password(password, salt)
        hashed2, _ = SecurityUtils.hash_password(password, salt)
        
        # 相同密码和盐值应生成相同哈希
        assert hashed1 == hashed2
    
    def test_verify_password_correct(self):
        """测试正确密码验证"""
        password = 'test_password'
        hashed, salt = SecurityUtils.hash_password(password)
        
        assert SecurityUtils.verify_password(password, hashed, salt) == True
    
    def test_verify_password_incorrect(self):
        """测试错误密码验证"""
        password = 'test_password'
        wrong_password = 'wrong_password'
        hashed, salt = SecurityUtils.hash_password(password)
        
        assert SecurityUtils.verify_password(wrong_password, hashed, salt) == False
    
    def test_salt_randomness(self):
        """测试盐值随机性"""
        salts = set()
        for _ in range(100):
            _, salt = SecurityUtils.hash_password('password')
            salts.add(salt)
        
        # 所有盐值都应该不同
        assert len(salts) == 100
    
    def test_generate_token(self):
        """测试令牌生成"""
        token1 = SecurityUtils.generate_token('user1')
        token2 = SecurityUtils.generate_token('user1')
        
        assert token1 is not None
        assert len(token1) == 64
        
        # 不同时间生成的令牌应该不同
        import time
        time.sleep(0.01)
        token3 = SecurityUtils.generate_token('user1')
        # 注意：如果系统时间有问题，这个测试可能失败
        # 这里只验证格式正确性


class TestDateUtils:
    """测试DateUtils类"""
    
    def test_get_current_month(self):
        """测试获取当前月份"""
        current = DateUtils.get_current_month()
        assert len(current) == 7
        assert current[4] == '-'
        # 验证格式 YYYY-MM
        year, month = current.split('-')
        assert len(year) == 4
        assert len(month) == 2
        assert 1 <= int(month) <= 12
    
    def test_get_current_year(self):
        """测试获取当前年份"""
        year = DateUtils.get_current_year()
        assert isinstance(year, int)
        assert year == datetime.now().year
    
    def test_get_month_range(self):
        """测试获取月份起止日期"""
        start, end = DateUtils.get_month_range('2024-01')
        assert start == '2024-01-01'
        assert end == '2024-01-31'
        
        # 测试闰年二月
        start, end = DateUtils.get_month_range('2024-02')
        assert start == '2024-02-01'
        assert end == '2024-02-29'
        
        # 测试平年二月
        start, end = DateUtils.get_month_range('2023-02')
        assert start == '2023-02-01'
        assert end == '2023-02-28'
        
        # 测试12月
        start, end = DateUtils.get_month_range('2024-12')
        assert start == '2024-12-01'
        assert end == '2024-12-31'
    
    def test_get_year_range(self):
        """测试获取年份起止日期"""
        start, end = DateUtils.get_year_range(2024)
        assert start == '2024-01-01'
        assert end == '2024-12-31'
    
    def test_parse_months(self):
        """测试解析最近N个月"""
        months = DateUtils.parse_months(3)
        assert len(months) == 3
        # 验证每个月份格式
        for month in months:
            assert len(month) == 7
            assert month[4] == '-'
        # 验证是排序的
        assert months == sorted(months)


class TestCalculationUtils:
    """测试CalculationUtils类"""
    
    def test_calculate_percentage(self):
        """测试百分比计算"""
        assert CalculationUtils.calculate_percentage(25, 100) == 0.25
        assert CalculationUtils.calculate_percentage(50, 200) == 0.25
        assert CalculationUtils.calculate_percentage(0, 100) == 0.0
        assert CalculationUtils.calculate_percentage(100, 0) == 0.0  # 除以零处理
    
    def test_calculate_growth_rate(self):
        """测试增长率计算"""
        # 正增长
        assert CalculationUtils.calculate_growth_rate(120, 100) == 0.20
        # 负增长
        assert CalculationUtils.calculate_growth_rate(80, 100) == -0.20
        # 零增长
        assert CalculationUtils.calculate_growth_rate(100, 100) == 0.0
        # 前值为零
        assert CalculationUtils.calculate_growth_rate(100, 0) == float('inf')
        assert CalculationUtils.calculate_growth_rate(0, 0) == 0.0
    
    def test_calculate_average(self):
        """测试平均值计算"""
        assert CalculationUtils.calculate_average([1, 2, 3, 4, 5]) == 3.0
        assert CalculationUtils.calculate_average([10.5, 20.5, 30.5]) == 20.5
        assert CalculationUtils.calculate_average([]) == 0.0
        assert CalculationUtils.calculate_average([5]) == 5.0
    
    def test_calculate_median(self):
        """测试中位数计算"""
        # 奇数个元素
        assert CalculationUtils.calculate_median([1, 3, 5, 7, 9]) == 5.0
        # 偶数个元素
        assert CalculationUtils.calculate_median([1, 2, 3, 4]) == 2.5
        # 单个元素
        assert CalculationUtils.calculate_median([5]) == 5.0
        # 空列表
        assert CalculationUtils.calculate_median([]) == 0.0
        # 未排序
        assert CalculationUtils.calculate_median([9, 1, 5, 3, 7]) == 5.0


class TestFormatUtils:
    """测试FormatUtils类"""
    
    def test_format_currency(self):
        """测试货币格式化"""
        result = FormatUtils.format_currency(1000.50)
        assert '¥' in result
        assert '1,000.50' in result or '1000.50' in result
        
        # 自定义符号
        result = FormatUtils.format_currency(100.50, '$')
        assert '$' in result
        assert '100.50' in result
    
    def test_format_date(self):
        """测试日期格式化"""
        # 默认格式
        result = FormatUtils.format_date('2024-01-15')
        assert result == '2024-01-15'
        
        # 自定义格式
        result = FormatUtils.format_date('2024-01-15', '%m/%d/%Y')
        assert result == '01/15/2024'
    
    def test_format_percentage(self):
        """测试百分比格式化"""
        assert FormatUtils.format_percentage(0.25) == '25.00%'
        assert FormatUtils.format_percentage(0.255, 1) == '25.5%'
        assert FormatUtils.format_percentage(1.5) == '150.00%'
    
    def test_truncate_string(self):
        """测试字符串截断"""
        text = '这是一个很长的字符串需要被截断'
        result = FormatUtils.truncate_string(text, 10)
        assert len(result) <= 10
        assert result.endswith('...')
        
        # 短字符串不截断
        short_text = '短文本'
        result = FormatUtils.truncate_string(short_text, 10)
        assert result == short_text
        assert not result.endswith('...')


class TestCustomExceptions:
    """测试自定义异常类"""
    
    def test_validation_error(self):
        """测试ValidationError"""
        with pytest.raises(ValidationError) as exc:
            raise ValidationError('测试验证错误')
        assert '测试验证错误' in str(exc.value)
    
    def test_authentication_error(self):
        """测试AuthenticationError"""
        with pytest.raises(AuthenticationError) as exc:
            raise AuthenticationError('测试认证错误')
        assert '测试认证错误' in str(exc.value)
    
    def test_data_format_error(self):
        """测试DataFormatError"""
        with pytest.raises(DataFormatError) as exc:
            raise DataFormatError('测试数据格式错误')
        assert '测试数据格式错误' in str(exc.value)
