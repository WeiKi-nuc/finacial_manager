"""
测试配置文件
"""

import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    BASE_DIR, DATABASE_CONFIG, CATEGORIES, ROLES, 
    DEFAULT_USERS, REPORT_CONFIG, VALIDATION, 
    VISUALIZATION, EXPORT_CONFIG
)


class TestConfig(unittest.TestCase):
    """配置测试"""
    
    def test_base_dir_exists(self):
        """测试BASE_DIR存在且是有效目录"""
        self.assertTrue(os.path.isdir(BASE_DIR))
    
    def test_database_config_structure(self):
        """测试数据库配置结构"""
        self.assertIn('name', DATABASE_CONFIG)
        self.assertIn('path', DATABASE_CONFIG)
        self.assertEqual(DATABASE_CONFIG['name'], 'finance.db')
        self.assertTrue(DATABASE_CONFIG['path'].endswith('finance.db'))
    
    def test_categories_structure(self):
        """测试分类配置结构"""
        self.assertIn('income', CATEGORIES)
        self.assertIn('expense', CATEGORIES)
        
        self.assertIsInstance(CATEGORIES['income'], list)
        self.assertIsInstance(CATEGORIES['expense'], list)
        
        self.assertTrue(len(CATEGORIES['income']) > 0)
        self.assertTrue(len(CATEGORIES['expense']) > 0)
        
        self.assertIn('工资', CATEGORIES['income'])
        self.assertIn('餐饮', CATEGORIES['expense'])
    
    def test_roles_structure(self):
        """测试角色配置结构"""
        self.assertIn('admin', ROLES)
        self.assertIn('user', ROLES)
        self.assertIn('viewer', ROLES)
        
        for role, config in ROLES.items():
            self.assertIn('permissions', config)
            self.assertIn('description', config)
            self.assertIsInstance(config['permissions'], list)
    
    def test_roles_permissions(self):
        """测试角色权限配置完整性"""
        admin_perms = ROLES['admin']['permissions']
        self.assertIn('read', admin_perms)
        self.assertIn('write', admin_perms)
        self.assertIn('delete', admin_perms)
        self.assertIn('export', admin_perms)
        self.assertIn('manage_users', admin_perms)
        
        user_perms = ROLES['user']['permissions']
        self.assertIn('read', user_perms)
        self.assertIn('write', user_perms)
        self.assertIn('export', user_perms)
        self.assertNotIn('manage_users', user_perms)
        
        viewer_perms = ROLES['viewer']['permissions']
        self.assertIn('read', viewer_perms)
        self.assertEqual(len(viewer_perms), 1)
    
    def test_default_users_structure(self):
        """测试默认用户配置结构"""
        self.assertIn('admin', DEFAULT_USERS)
        self.assertIn('user', DEFAULT_USERS)
        
        for username, user_data in DEFAULT_USERS.items():
            self.assertIn('password', user_data)
            self.assertIn('role', user_data)
            self.assertIn('created_at', user_data)
    
    def test_report_config_structure(self):
        """测试报表配置结构"""
        self.assertIn('date_format', REPORT_CONFIG)
        self.assertIn('month_format', REPORT_CONFIG)
        self.assertIn('currency_symbol', REPORT_CONFIG)
        self.assertIn('default_chart_type', REPORT_CONFIG)
        
        self.assertEqual(REPORT_CONFIG['date_format'], '%Y-%m-%d')
        self.assertEqual(REPORT_CONFIG['month_format'], '%Y-%m')
        self.assertEqual(REPORT_CONFIG['currency_symbol'], '¥')
    
    def test_validation_config_structure(self):
        """测试验证配置结构"""
        self.assertIn('max_amount', VALIDATION)
        self.assertIn('min_amount', VALIDATION)
        self.assertIn('max_note_length', VALIDATION)
        self.assertIn('allowed_date_range_years', VALIDATION)
    
    def test_validation_boundaries(self):
        """测试验证边界值设置合理"""
        self.assertEqual(VALIDATION['min_amount'], 0.01)
        self.assertEqual(VALIDATION['max_amount'], 999999999.99)
        self.assertEqual(VALIDATION['max_note_length'], 200)
        self.assertEqual(VALIDATION['allowed_date_range_years'], 10)
        
        self.assertGreater(VALIDATION['max_amount'], VALIDATION['min_amount'])
        self.assertGreater(VALIDATION['allowed_date_range_years'], 0)
    
    def test_visualization_config_structure(self):
        """测试可视化配置结构"""
        self.assertIn('figure_size', VISUALIZATION)
        self.assertIn('dpi', VISUALIZATION)
        self.assertIn('style', VISUALIZATION)
        self.assertIn('color_palette', VISUALIZATION)
        
        self.assertIsInstance(VISUALIZATION['figure_size'], tuple)
        self.assertEqual(len(VISUALIZATION['figure_size']), 2)
        self.assertIsInstance(VISUALIZATION['color_palette'], list)
    
    def test_export_config_structure(self):
        """测试导出配置结构"""
        self.assertIn('supported_formats', EXPORT_CONFIG)
        self.assertIn('default_format', EXPORT_CONFIG)
        self.assertIn('export_dir', EXPORT_CONFIG)
        
        self.assertIn('csv', EXPORT_CONFIG['supported_formats'])
        self.assertIn('json', EXPORT_CONFIG['supported_formats'])
        self.assertIn('excel', EXPORT_CONFIG['supported_formats'])
        self.assertEqual(EXPORT_CONFIG['default_format'], 'csv')
    
    def test_export_dir_exists(self):
        """测试导出目录存在"""
        self.assertTrue(os.path.isdir(EXPORT_CONFIG['export_dir']))


if __name__ == '__main__':
    unittest.main()
