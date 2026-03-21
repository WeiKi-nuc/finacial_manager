"""
配置文件测试
"""
import os
import sys
sys.path.insert(0, '.')

import config


class TestConfig:
    """测试配置文件"""
    
    def test_base_dir(self):
        """测试BASE_DIR配置"""
        assert hasattr(config, 'BASE_DIR')
        assert os.path.isdir(config.BASE_DIR)
        assert os.path.basename(config.BASE_DIR) in ['finacial_manager - seed', 'finacial_manager']
    
    def test_database_config(self):
        """测试数据库配置"""
        assert hasattr(config, 'DATABASE_CONFIG')
        db_config = config.DATABASE_CONFIG
        
        # 验证结构
        assert 'name' in db_config
        assert 'path' in db_config
        assert db_config['name'] == 'finance.db'
        assert db_config['path'].endswith('finance.db')
    
    def test_categories_config(self):
        """测试分类配置"""
        assert hasattr(config, 'CATEGORIES')
        categories = config.CATEGORIES
        
        # 验证包含收入和支出分类
        assert 'income' in categories
        assert 'expense' in categories
        
        # 验证收入分类不为空
        assert len(categories['income']) > 0
        assert '工资' in categories['income']
        assert '奖金' in categories['income']
        
        # 验证支出分类不为空
        assert len(categories['expense']) > 0
        assert '餐饮' in categories['expense']
        assert '交通' in categories['expense']
        assert '购物' in categories['expense']
    
    def test_roles_config(self):
        """测试角色权限配置"""
        assert hasattr(config, 'ROLES')
        roles = config.ROLES
        
        # 验证角色类型
        assert 'admin' in roles
        assert 'user' in roles
        assert 'viewer' in roles
        
        # 验证管理员权限
        admin_role = roles['admin']
        assert 'permissions' in admin_role
        assert 'description' in admin_role
        assert set(admin_role['permissions']) == {'read', 'write', 'delete', 'export', 'manage_users'}
        assert admin_role['description'] == '管理员'
        
        # 验证普通用户权限
        user_role = roles['user']
        assert set(user_role['permissions']) == {'read', 'write', 'export'}
        assert user_role['description'] == '普通用户'
        
        # 验证只读用户权限
        viewer_role = roles['viewer']
        assert set(viewer_role['permissions']) == {'read'}
        assert viewer_role['description'] == '只读用户'
    
    def test_default_users_config(self):
        """测试默认用户配置"""
        assert hasattr(config, 'DEFAULT_USERS')
        default_users = config.DEFAULT_USERS
        
        assert 'admin' in default_users
        assert 'user' in default_users
        
        admin = default_users['admin']
        assert 'password' in admin
        assert 'role' in admin
        assert 'created_at' in admin
        assert admin['role'] == 'admin'
        assert admin['password'] == 'admin123'
        
        user = default_users['user']
        assert user['role'] == 'user'
        assert user['password'] == 'user123'
    
    def test_report_config(self):
        """测试报表配置"""
        assert hasattr(config, 'REPORT_CONFIG')
        report_config = config.REPORT_CONFIG
        
        required_fields = ['date_format', 'month_format', 'currency_symbol', 'default_chart_type']
        for field in required_fields:
            assert field in report_config
        
        assert report_config['date_format'] == '%Y-%m-%d'
        assert report_config['month_format'] == '%Y-%m'
        assert report_config['currency_symbol'] == '¥'
    
    def test_validation_config(self):
        """测试验证边界值配置"""
        assert hasattr(config, 'VALIDATION')
        validation = config.VALIDATION
        
        required_fields = ['max_amount', 'min_amount', 'max_note_length', 'allowed_date_range_years']
        for field in required_fields:
            assert field in validation
        
        # 验证边界值合理性
        assert validation['max_amount'] > 0
        assert validation['min_amount'] > 0
        assert validation['max_amount'] > validation['min_amount']
        assert validation['max_note_length'] > 0
        assert validation['allowed_date_range_years'] > 0
        
        # 具体值验证
        assert validation['max_amount'] == 999999999.99
        assert validation['min_amount'] == 0.01
        assert validation['max_note_length'] == 200
        assert validation['allowed_date_range_years'] == 10
    
    def test_visualization_config(self):
        """测试可视化配置"""
        assert hasattr(config, 'VISUALIZATION')
        viz_config = config.VISUALIZATION
        
        required_fields = ['figure_size', 'dpi', 'style', 'color_palette']
        for field in required_fields:
            assert field in viz_config
        
        # 验证格式
        assert isinstance(viz_config['figure_size'], tuple)
        assert len(viz_config['figure_size']) == 2
        assert isinstance(viz_config['dpi'], int)
        assert isinstance(viz_config['color_palette'], list)
        assert len(viz_config['color_palette']) >= 6
    
    def test_export_config(self):
        """测试导出配置"""
        assert hasattr(config, 'EXPORT_CONFIG')
        export_config = config.EXPORT_CONFIG
        
        required_fields = ['supported_formats', 'default_format', 'export_dir']
        for field in required_fields:
            assert field in export_config
        
        # 验证支持的格式
        assert 'csv' in export_config['supported_formats']
        assert 'json' in export_config['supported_formats']
        assert 'excel' in export_config['supported_formats']
        assert export_config['default_format'] == 'csv'
        
        # 验证导出目录存在
        assert os.path.exists(export_config['export_dir'])
        assert os.path.isdir(export_config['export_dir'])
    
    def test_config_types(self):
        """验证所有配置值的类型"""
        # DATABASE_CONFIG
        assert isinstance(config.DATABASE_CONFIG, dict)
        assert isinstance(config.DATABASE_CONFIG['name'], str)
        assert isinstance(config.DATABASE_CONFIG['path'], str)
        
        # CATEGORIES
        assert isinstance(config.CATEGORIES, dict)
        assert isinstance(config.CATEGORIES['income'], list)
        assert isinstance(config.CATEGORIES['expense'], list)
        
        # ROLES
        assert isinstance(config.ROLES, dict)
        for role in config.ROLES.values():
            assert isinstance(role, dict)
            assert isinstance(role['permissions'], list)
            assert isinstance(role['description'], str)
        
        # VALIDATION
        assert isinstance(config.VALIDATION, dict)
        assert isinstance(config.VALIDATION['max_amount'], (int, float))
        assert isinstance(config.VALIDATION['min_amount'], (int, float))
        assert isinstance(config.VALIDATION['max_note_length'], int)
        assert isinstance(config.VALIDATION['allowed_date_range_years'], int)
        
        # EXPORT_CONFIG
        assert isinstance(config.EXPORT_CONFIG['supported_formats'], list)
