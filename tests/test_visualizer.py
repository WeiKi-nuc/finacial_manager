"""
visualizer.py 集成测试 - 可视化层测试
"""

import os
import sys
import unittest
import tempfile
from unittest.mock import patch, MagicMock, mock_open

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from visualizer import FinanceVisualizer, Dashboard
from models import MonthlyReport, AnnualReport


class TestFinanceVisualizer(unittest.TestCase):
    """FinanceVisualizer 测试"""
    
    def setUp(self):
        """设置测试"""
        self.visualizer = FinanceVisualizer()
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """清理测试"""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_visualizer_initialization(self):
        """测试可视化器初始化"""
        self.assertIsNotNone(self.visualizer.style)
        self.assertIsNotNone(self.visualizer.figure_size)
        self.assertIsNotNone(self.visualizer.dpi)
        self.assertIsNotNone(self.visualizer.colors)
    
    def test_create_figure(self):
        """测试创建图表对象"""
        fig, ax = self.visualizer._create_figure()
        
        self.assertIsNotNone(fig)
        self.assertIsNotNone(ax)
    
    def test_create_figure_custom_size(self):
        """测试自定义尺寸创建图表"""
        fig, ax = self.visualizer._create_figure((8, 4))
        
        self.assertEqual(fig.get_size_inches()[0], 8)
        self.assertEqual(fig.get_size_inches()[1], 4)
    
    def test_save_or_show_save_only(self):
        """测试保存图表（不显示）"""
        fig, _ = self.visualizer._create_figure()
        
        filepath = self.visualizer._save_or_show(
            fig, 
            filename='test_chart.png', 
            show=False
        )
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
    
    def test_save_or_show_no_filename(self):
        """测试不保存不显示"""
        fig, _ = self.visualizer._create_figure()
        
        filepath = self.visualizer._save_or_show(fig, filename=None, show=False)
        
        self.assertIsNone(filepath)
    
    def test_plot_monthly_trend(self):
        """测试月度趋势图绘制"""
        trend_data = {
            'months': ['2024-01', '2024-02', '2024-03'],
            'income': [5000.0, 6000.0, 5500.0],
            'expense': [3000.0, 3500.0, 3200.0],
            'balance': [2000.0, 2500.0, 2300.0]
        }
        
        filepath = self.visualizer.plot_monthly_trend(
            trend_data,
            title='测试趋势图',
            filename='test_trend.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
    
    def test_plot_category_pie(self):
        """测试分类饼图绘制"""
        category_data = {
            '餐饮': 1500.0,
            '交通': 800.0,
            '娱乐': 500.0,
            '购物': 1200.0
        }
        
        filepath = self.visualizer.plot_category_pie(
            category_data,
            title='测试分类饼图',
            filename='test_pie.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
    
    def test_plot_category_pie_empty(self):
        """测试空数据饼图"""
        filepath = self.visualizer.plot_category_pie(
            {},
            title='空数据测试',
            show=False
        )
        
        self.assertIsNone(filepath)
    
    def test_plot_category_comparison(self):
        """测试分类对比图绘制"""
        income_data = {'工资': 8000.0, '奖金': 2000.0}
        expense_data = {'餐饮': 1500.0, '交通': 800.0}
        
        filepath = self.visualizer.plot_category_comparison(
            income_data,
            expense_data,
            title='测试对比图',
            filename='test_comparison.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
    
    def test_plot_category_comparison_empty_income(self):
        """测试空收入数据对比图"""
        expense_data = {'餐饮': 1500.0}
        
        filepath = self.visualizer.plot_category_comparison(
            {},
            expense_data,
            filename='test_empty_income.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
    
    def test_plot_category_comparison_empty_expense(self):
        """测试空支出数据对比图"""
        income_data = {'工资': 8000.0}
        
        filepath = self.visualizer.plot_category_comparison(
            income_data,
            {},
            filename='test_empty_expense.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
    
    def test_plot_annual_summary(self):
        """测试年度汇总图绘制"""
        monthly_reports = [
            MonthlyReport(year_month='2024-01', total_income=5000.0, total_expense=3000.0),
            MonthlyReport(year_month='2024-02', total_income=6000.0, total_expense=3500.0),
            MonthlyReport(year_month='2024-03', total_income=5500.0, total_expense=3200.0),
        ]
        
        annual_report = AnnualReport(
            year=2024,
            total_income=16500.0,
            total_expense=9700.0,
            monthly_data=monthly_reports,
            top_categories={
                'income': [('工资', 12000.0), ('奖金', 4500.0)],
                'expense': [('餐饮', 4000.0), ('交通', 3000.0)]
            }
        )
        
        filepath = self.visualizer.plot_annual_summary(
            annual_report,
            filename='test_annual.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
    
    def test_plot_annual_summary_empty_categories(self):
        """测试空分类年度汇总图"""
        annual_report = AnnualReport(
            year=2024,
            total_income=0.0,
            total_expense=0.0,
            monthly_data=[],
            top_categories={}
        )
        
        filepath = self.visualizer.plot_annual_summary(
            annual_report,
            filename='test_empty_annual.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
    
    def test_plot_budget_vs_actual(self):
        """测试预算与实际对比图"""
        budget_data = {'餐饮': 2000.0, '交通': 1000.0, '娱乐': 500.0}
        actual_data = {'餐饮': 2500.0, '交通': 800.0, '娱乐': 600.0}
        
        filepath = self.visualizer.plot_budget_vs_actual(
            budget_data,
            actual_data,
            title='测试预算对比',
            filename='test_budget.png',
            show=False
        )
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
    
    def test_generate_text_report_monthly(self):
        """测试生成月度文本报表"""
        report = MonthlyReport(
            year_month='2024-03',
            total_income=10000.0,
            total_expense=8000.0,
            category_breakdown={
                'income': {'工资': 8000.0, '奖金': 2000.0},
                'expense': {'餐饮': 3000.0, '交通': 2000.0, '其他': 3000.0}
            },
            transaction_count=50
        )
        
        text = self.visualizer.generate_text_report(report)
        
        self.assertIsInstance(text, str)
        self.assertIn('2024-03', text)
        self.assertIn('总收入', text)
        self.assertIn('总支出', text)
        self.assertIn('结余', text)
    
    def test_generate_text_report_annual(self):
        """测试生成年度文本报表"""
        monthly_reports = [
            MonthlyReport(year_month='2024-01', total_income=5000.0, total_expense=3000.0),
            MonthlyReport(year_month='2024-02', total_income=6000.0, total_expense=3500.0),
        ]
        
        report = AnnualReport(
            year=2024,
            total_income=11000.0,
            total_expense=6500.0,
            monthly_data=monthly_reports,
            top_categories={
                'income': [('工资', 9000.0)],
                'expense': [('餐饮', 3000.0)]
            }
        )
        
        text = self.visualizer.generate_text_report(report)
        
        self.assertIsInstance(text, str)
        self.assertIn('2024', text)
        self.assertIn('年度总收入', text)
        self.assertIn('月度明细', text)
    
    def test_generate_text_report_unsupported(self):
        """测试不支持的报表类型"""
        text = self.visualizer.generate_text_report("unsupported")
        self.assertEqual(text, "不支持的报表类型")
    
    def test_generate_text_report_save_to_file(self):
        """测试保存文本报表到文件"""
        report = MonthlyReport(
            year_month='2024-03',
            total_income=10000.0,
            total_expense=8000.0,
            transaction_count=50
        )
        
        with patch('builtins.open', mock_open()) as mock_file:
            text = self.visualizer.generate_text_report(report, save_to_file=True)
            mock_file.assert_called_once()
    
    def test_format_monthly_report(self):
        """测试格式化月度报表"""
        report = MonthlyReport(
            year_month='2024-03',
            total_income=10000.0,
            total_expense=8000.0,
            category_breakdown={
                'income': {'工资': 10000.0},
                'expense': {'餐饮': 5000.0}
            },
            transaction_count=30
        )
        
        text = self.visualizer._format_monthly_report(report)
        
        self.assertIn('2024-03', text)
        self.assertIn('工资', text)
        self.assertIn('餐饮', text)
    
    def test_format_annual_report(self):
        """测试格式化年度报表"""
        report = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=96000.0,
            monthly_data=[
                MonthlyReport(year_month='2024-01', total_income=10000.0, total_expense=8000.0)
            ],
            top_categories={
                'income': [('工资', 100000.0)],
                'expense': [('餐饮', 30000.0)]
            }
        )
        
        text = self.visualizer._format_annual_report(report)
        
        self.assertIn('2024', text)
        self.assertIn('年度总收入', text)
        self.assertIn('月度明细', text)
        self.assertIn('工资', text)


class TestDashboard(unittest.TestCase):
    """Dashboard 测试"""
    
    def setUp(self):
        """设置测试"""
        self.visualizer = FinanceVisualizer()
        self.dashboard = Dashboard(self.visualizer)
    
    def test_dashboard_initialization(self):
        """测试仪表盘初始化"""
        self.assertIsNotNone(self.dashboard.visualizer)
    
    def test_dashboard_default_visualizer(self):
        """测试默认可视化器"""
        dashboard = Dashboard()
        self.assertIsNotNone(dashboard.visualizer)
    
    def test_show_monthly_dashboard(self):
        """测试显示月度仪表盘"""
        report = MonthlyReport(
            year_month='2024-03',
            total_income=10000.0,
            total_expense=8000.0,
            category_breakdown={
                'expense': {'餐饮': 3000.0, '交通': 2000.0}
            },
            transaction_count=50
        )
        
        with patch.object(self.visualizer, 'plot_category_pie') as mock_pie, \
             patch.object(self.visualizer, 'plot_monthly_trend') as mock_trend, \
             patch('builtins.print'):
            
            self.dashboard.show_monthly_dashboard(report)
            
            mock_pie.assert_called_once()
    
    def test_show_monthly_dashboard_with_trend(self):
        """测试带趋势数据的月度仪表盘"""
        report = MonthlyReport(
            year_month='2024-03',
            total_income=10000.0,
            total_expense=8000.0,
            category_breakdown={'expense': {'餐饮': 3000.0}},
            transaction_count=50
        )
        
        trend_data = {
            'months': ['2024-01', '2024-02', '2024-03'],
            'income': [5000.0, 6000.0, 10000.0],
            'expense': [3000.0, 3500.0, 8000.0],
            'balance': [2000.0, 2500.0, 2000.0]
        }
        
        with patch.object(self.visualizer, 'plot_category_pie') as mock_pie, \
             patch.object(self.visualizer, 'plot_monthly_trend') as mock_trend, \
             patch('builtins.print'):
            
            self.dashboard.show_monthly_dashboard(report, trend_data)
            
            mock_pie.assert_called_once()
            mock_trend.assert_called_once()
    
    def test_show_annual_dashboard(self):
        """测试显示年度仪表盘"""
        report = AnnualReport(
            year=2024,
            total_income=120000.0,
            total_expense=96000.0,
            monthly_data=[
                MonthlyReport(year_month='2024-01', total_income=10000.0, total_expense=8000.0)
            ],
            top_categories={
                'income': [('工资', 100000.0)],
                'expense': [('餐饮', 30000.0)]
            }
        )
        
        with patch.object(self.visualizer, 'plot_annual_summary') as mock_summary, \
             patch('builtins.print'):
            self.dashboard.show_annual_dashboard(report)
            mock_summary.assert_called_once()


if __name__ == '__main__':
    unittest.main()
