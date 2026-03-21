"""
单元测试 - 配置文件 (config.py)

测试范围:
- 配置字典结构
- 路径配置
- 分类配置
- 权限配置
- 验证配置
- 可视化配置
- 导出配置
"""

import unittest
import os

import config


class TestBaseDir(unittest.TestCase):
    """测试基础目录配置"""

    def test_base_dir_exists(self):
        """测试BASE_DIR存在"""
        self.assertTrue(os.path.exists(config.BASE_DIR))

    def test_base_dir_is_directory(self):
        """测试BASE_DIR是目录"""
        self.assertTrue(os.path.isdir(config.BASE_DIR))

    def test_base_dir_contains_config(self):
        """测试BASE_DIR包含config.py"""
        config_path = os.path.join(config.BASE_DIR, 'config.py')
        self.assertTrue(os.path.exists(config_path))


class TestDatabaseConfig(unittest.TestCase):
    """测试数据库配置"""

    def test_database_config_exists(self):
        """测试DATABASE_CONFIG存在"""
        self.assertIsInstance(config.DATABASE_CONFIG, dict)

    def test_database_name(self):
        """测试数据库名称"""
        self.assertIn('name', config.DATABASE_CONFIG)
        self.assertEqual(config.DATABASE_CONFIG['name'], 'finance.db')

    def test_database_path(self):
        """测试数据库路径"""
        self.assertIn('path', config.DATABASE_CONFIG)
        self.assertTrue(config.DATABASE_CONFIG['path'].endswith('finance.db'))

    def test_database_path_is_absolute(self):
        """测试数据库路径是绝对路径"""
        self.assertTrue(os.path.isabs(config.DATABASE_CONFIG['path']))


class TestCategories(unittest.TestCase):
    """测试分类配置"""

    def test_categories_exists(self):
        """测试CATEGORIES存在"""
        self.assertIsInstance(config.CATEGORIES, dict)

    def test_income_categories_exist(self):
        """测试收入分类存在"""
        self.assertIn('income', config.CATEGORIES)
        self.assertIsInstance(config.CATEGORIES['income'], list)

    def test_expense_categories_exist(self):
        """测试支出分类存在"""
        self.assertIn('expense', config.CATEGORIES)
        self.assertIsInstance(config.CATEGORIES['expense'], list)

    def test_income_categories_not_empty(self):
        """测试收入分类不为空"""
        self.assertGreater(len(config.CATEGORIES['income']), 0)

    def test_expense_categories_not_empty(self):
        """测试支出分类不为空"""
        self.assertGreater(len(config.CATEGORIES['expense']), 0)

    def test_income_categories_content(self):
        """测试收入分类内容"""
        expected = ['工资', '奖金', '投资', '兼职', '红包', '其他收入']
        self.assertEqual(config.CATEGORIES['income'], expected)

    def test_expense_categories_content(self):
        """测试支出分类内容"""
        expected = [
            '餐饮', '交通', '购物', '娱乐', '医疗', '教育',
            '住房', '水电', '通讯', '旅游', '其他支出'
        ]
        self.assertEqual(config.CATEGORIES['expense'], expected)

    def test_categories_are_strings(self):
        """测试分类都是字符串"""
        for cat_type in ['income', 'expense']:
            for category in config.CATEGORIES[cat_type]:
                self.assertIsInstance(category, str)
                self.assertGreater(len(category), 0)

    def test_categories_no_duplicates(self):
        """测试分类无重复"""
        for cat_type in ['income', 'expense']:
            categories = config.CATEGORIES[cat_type]
            self.assertEqual(len(categories), len(set(categories)))


class TestRoles(unittest.TestCase):
    """测试权限角色配置"""

    def test_roles_exists(self):
        """测试ROLES存在"""
        self.assertIsInstance(config.ROLES, dict)

    def test_admin_role_exists(self):
        """测试admin角色存在"""
        self.assertIn('admin', config.ROLES)

    def test_user_role_exists(self):
        """测试user角色存在"""
        self.assertIn('user', config.ROLES)

    def test_viewer_role_exists(self):
        """测试viewer角色存在"""
        self.assertIn('viewer', config.ROLES)

    def test_role_structure(self):
        """测试角色结构"""
        for role_name, role_data in config.ROLES.items():
            self.assertIn('permissions', role_data)
            self.assertIn('description', role_data)
            self.assertIsInstance(role_data['permissions'], list)
            self.assertIsInstance(role_data['description'], str)

    def test_admin_permissions(self):
        """测试admin权限"""
        admin_perms = config.ROLES['admin']['permissions']
        expected = ['read', 'write', 'delete', 'export', 'manage_users']
        self.assertEqual(sorted(admin_perms), sorted(expected))

    def test_user_permissions(self):
        """测试user权限"""
        user_perms = config.ROLES['user']['permissions']
        expected = ['read', 'write', 'export']
        self.assertEqual(sorted(user_perms), sorted(expected))

    def test_viewer_permissions(self):
        """测试viewer权限"""
        viewer_perms = config.ROLES['viewer']['permissions']
        expected = ['read']
        self.assertEqual(viewer_perms, expected)

    def test_permission_hierarchy(self):
        """测试权限层级关系"""
        admin_perms = set(config.ROLES['admin']['permissions'])
        user_perms = set(config.ROLES['user']['permissions'])
        viewer_perms = set(config.ROLES['viewer']['permissions'])

        # admin包含所有user权限
        self.assertTrue(user_perms.issubset(admin_perms))
        # user包含所有viewer权限
        self.assertTrue(viewer_perms.issubset(user_perms))


class TestDefaultUsers(unittest.TestCase):
    """测试默认用户配置"""

    def test_default_users_exists(self):
        """测试DEFAULT_USERS存在"""
        self.assertIsInstance(config.DEFAULT_USERS, dict)

    def test_admin_user_exists(self):
        """测试admin用户存在"""
        self.assertIn('admin', config.DEFAULT_USERS)

    def test_user_user_exists(self):
        """测试user用户存在"""
        self.assertIn('user', config.DEFAULT_USERS)

    def test_default_user_structure(self):
        """测试默认用户结构"""
        for username, user_data in config.DEFAULT_USERS.items():
            self.assertIn('password', user_data)
            self.assertIn('role', user_data)
            self.assertIn('created_at', user_data)
            self.assertIsInstance(user_data['password'], str)
            self.assertIn(user_data['role'], config.ROLES)

    def test_admin_default_password(self):
        """测试admin默认密码"""
        self.assertEqual(config.DEFAULT_USERS['admin']['password'], 'admin123')

    def test_user_default_password(self):
        """测试user默认密码"""
        self.assertEqual(config.DEFAULT_USERS['user']['password'], 'user123')

    def test_admin_default_role(self):
        """测试admin默认角色"""
        self.assertEqual(config.DEFAULT_USERS['admin']['role'], 'admin')

    def test_user_default_role(self):
        """测试user默认角色"""
        self.assertEqual(config.DEFAULT_USERS['user']['role'], 'user')


class TestReportConfig(unittest.TestCase):
    """测试报表配置"""

    def test_report_config_exists(self):
        """测试REPORT_CONFIG存在"""
        self.assertIsInstance(config.REPORT_CONFIG, dict)

    def test_date_format(self):
        """测试日期格式"""
        self.assertIn('date_format', config.REPORT_CONFIG)
        self.assertEqual(config.REPORT_CONFIG['date_format'], '%Y-%m-%d')

    def test_month_format(self):
        """测试月份格式"""
        self.assertIn('month_format', config.REPORT_CONFIG)
        self.assertEqual(config.REPORT_CONFIG['month_format'], '%Y-%m')

    def test_currency_symbol(self):
        """测试货币符号"""
        self.assertIn('currency_symbol', config.REPORT_CONFIG)
        self.assertEqual(config.REPORT_CONFIG['currency_symbol'], '¥')

    def test_default_chart_type(self):
        """测试默认图表类型"""
        self.assertIn('default_chart_type', config.REPORT_CONFIG)
        self.assertEqual(config.REPORT_CONFIG['default_chart_type'], 'bar')


class TestValidation(unittest.TestCase):
    """测试验证配置"""

    def test_validation_exists(self):
        """测试VALIDATION存在"""
        self.assertIsInstance(config.VALIDATION, dict)

    def test_max_amount(self):
        """测试最大金额"""
        self.assertIn('max_amount', config.VALIDATION)
        self.assertEqual(config.VALIDATION['max_amount'], 999999999.99)

    def test_min_amount(self):
        """测试最小金额"""
        self.assertIn('min_amount', config.VALIDATION)
        self.assertEqual(config.VALIDATION['min_amount'], 0.01)

    def test_max_note_length(self):
        """测试最大备注长度"""
        self.assertIn('max_note_length', config.VALIDATION)
        self.assertEqual(config.VALIDATION['max_note_length'], 200)

    def test_allowed_date_range_years(self):
        """测试允许的日期范围年数"""
        self.assertIn('allowed_date_range_years', config.VALIDATION)
        self.assertEqual(config.VALIDATION['allowed_date_range_years'], 10)

    def test_amount_bounds_reasonable(self):
        """测试金额边界合理性"""
        self.assertGreater(config.VALIDATION['max_amount'], 0)
        self.assertGreater(config.VALIDATION['min_amount'], 0)
        self.assertGreater(config.VALIDATION['max_amount'],
                          config.VALIDATION['min_amount'])

    def test_max_amount_reasonable(self):
        """测试最大金额合理性（10亿）"""
        self.assertEqual(config.VALIDATION['max_amount'], 999999999.99)

    def test_note_length_reasonable(self):
        """测试备注长度合理性"""
        self.assertGreater(config.VALIDATION['max_note_length'], 0)
        self.assertLess(config.VALIDATION['max_note_length'], 10000)


class TestVisualization(unittest.TestCase):
    """测试可视化配置"""

    def test_visualization_exists(self):
        """测试VISUALIZATION存在"""
        self.assertIsInstance(config.VISUALIZATION, dict)

    def test_figure_size(self):
        """测试图表尺寸"""
        self.assertIn('figure_size', config.VISUALIZATION)
        self.assertIsInstance(config.VISUALIZATION['figure_size'], tuple)
        self.assertEqual(len(config.VISUALIZATION['figure_size']), 2)

    def test_dpi(self):
        """测试DPI设置"""
        self.assertIn('dpi', config.VISUALIZATION)
        self.assertIsInstance(config.VISUALIZATION['dpi'], int)
        self.assertGreater(config.VISUALIZATION['dpi'], 0)

    def test_style(self):
        """测试样式"""
        self.assertIn('style', config.VISUALIZATION)
        self.assertIsInstance(config.VISUALIZATION['style'], str)

    def test_color_palette(self):
        """测试颜色调色板"""
        self.assertIn('color_palette', config.VISUALIZATION)
        self.assertIsInstance(config.VISUALIZATION['color_palette'], list)
        self.assertGreater(len(config.VISUALIZATION['color_palette']), 0)

    def test_color_palette_format(self):
        """测试颜色格式"""
        for color in config.VISUALIZATION['color_palette']:
            self.assertIsInstance(color, str)
            self.assertTrue(color.startswith('#'))
            self.assertEqual(len(color), 7)  # #RRGGBB


class TestExportConfig(unittest.TestCase):
    """测试导出配置"""

    def test_export_config_exists(self):
        """测试EXPORT_CONFIG存在"""
        self.assertIsInstance(config.EXPORT_CONFIG, dict)

    def test_supported_formats(self):
        """测试支持的格式"""
        self.assertIn('supported_formats', config.EXPORT_CONFIG)
        expected = ['csv', 'json', 'excel']
        self.assertEqual(config.EXPORT_CONFIG['supported_formats'], expected)

    def test_default_format(self):
        """测试默认格式"""
        self.assertIn('default_format', config.EXPORT_CONFIG)
        self.assertEqual(config.EXPORT_CONFIG['default_format'], 'csv')

    def test_default_format_in_supported(self):
        """测试默认格式在支持列表中"""
        self.assertIn(config.EXPORT_CONFIG['default_format'],
                     config.EXPORT_CONFIG['supported_formats'])

    def test_export_dir(self):
        """测试导出目录"""
        self.assertIn('export_dir', config.EXPORT_CONFIG)
        self.assertTrue(os.path.isabs(config.EXPORT_CONFIG['export_dir']))

    def test_export_dir_exists(self):
        """测试导出目录已创建"""
        self.assertTrue(os.path.exists(config.EXPORT_CONFIG['export_dir']))
        self.assertTrue(os.path.isdir(config.EXPORT_CONFIG['export_dir']))


class TestConfigConsistency(unittest.TestCase):
    """测试配置一致性"""

    def test_date_formats_consistent(self):
        """测试日期格式一致性"""
        date_format = config.REPORT_CONFIG['date_format']
        month_format = config.REPORT_CONFIG['month_format']
        # 月份格式应该是日期格式的前缀
        self.assertEqual(month_format, date_format[:5])

    def test_roles_match_default_users(self):
        """测试角色与默认用户匹配"""
        for username, user_data in config.DEFAULT_USERS.items():
            self.assertIn(user_data['role'], config.ROLES)

    def test_categories_match_validation(self):
        """测试分类配置完整性"""
        self.assertIn('income', config.CATEGORIES)
        self.assertIn('expense', config.CATEGORIES)
        for cat_type in ['income', 'expense']:
            for category in config.CATEGORIES[cat_type]:
                self.assertIsInstance(category, str)
                self.assertGreater(len(category), 0)

    def test_all_configs_are_defined(self):
        """测试所有必要配置已定义"""
        required_configs = [
            'BASE_DIR', 'DATABASE_CONFIG', 'CATEGORIES', 'ROLES',
            'DEFAULT_USERS', 'REPORT_CONFIG', 'VALIDATION',
            'VISUALIZATION', 'EXPORT_CONFIG'
        ]
        for config_name in required_configs:
            self.assertTrue(hasattr(config, config_name),
                          f"缺少配置: {config_name}")


if __name__ == '__main__':
    unittest.main()
