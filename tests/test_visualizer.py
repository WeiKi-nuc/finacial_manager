"""
可视化层测试
"""
import pytest
import os
import tempfile
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import sys
sys.path.insert(0, '.')

from visualizer import FinanceVisualizer, Dashboard
from models import MonthlyReport, AnnualReport
from config import EXPORT_CONFIG


class TestFinanceVisualizer:
    """测试FinanceVisualizer"""
    
    def setup_method(self):
        """每个测试前的设置"""
        self.visualizer = FinanceVisualizer()
        # 确保导出目录存在
        os.makedirs(EXPORT_CONFIG['export_dir'], exist_ok=True)
    
    def teardown_method(self):
        """每个测试后的清理"""
        plt.close('all')
    
    def test_init(self):
        """测试初始化"""
        assert hasattr(self.visualizer, 'style')
        assert hasattr(self.visualizer, 'figure_size')
        assert hasattr(self.visualizer, 'dpi')
        assert hasattr(self.visualizer, 'colors')
    
    def test_create_figure(self):
        """测试图表创建"""
        fig, ax = self.visualizer._create_figure()
        
        assert isinstance(fig, Figure)
        assert ax is not None
        assert fig.dpi == self.visualizer.dpi
    
    def test_save_or_show_save_only(self, temp_db_path):
        """测试_save_or_show方法保存模式"""
        fig, ax = self.visualizer._create_figure()
        ax.plot([1, 2, 3], [1, 4, 9])
        
        filename = 'test_chart.png'
        filepath = self.visualizer._save_or_show(fig, filename, show=False)
        
        assert filepath is not None
        assert os.path.exists(filepath)
        assert filepath.endswith('.png')
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_save_or_show_without_filename(self):
        """测试不保存只显示（不实际显示）"""
        fig, ax = self.visualizer._create_figure()
        ax.plot([1, 2, 3], [1, 4, 9])
        
        filepath = self.visualizer._save_or_show(fig, show=False)
        assert filepath is None
    
    def test_plot_monthly_trend(self):
        """测试月度趋势图数据渲染"""
        trend_data = {
            'months': ['2024-01', '2024-02', '2024-03'],
            'income': [10000, 11000, 12000],
            'expense': [5000, 5500, 6000],
            'balance': [5000, 5500, 6000]
        }
        
        filepath = self.visualizer.plot_monthly_trend(
            trend_data,
            title='测试趋势图',
            filename='test_trend.png',
            show=False
        )
        
        assert filepath is not None
        assert os.path.exists(filepath)
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_plot_monthly_trend_empty(self):
        """测试空数据趋势图"""
        trend_data = {
            'months': [],
            'income': [],
            'expense': [],
            'balance': []
        }
        
        # 传入filename时会保存文件
        filepath = self.visualizer.plot_monthly_trend(
            trend_data,
            filename='empty_trend.png',
            show=False
        )
        # 空数据也会生成图表文件
        assert filepath is not None
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_plot_category_pie(self):
        """测试饼图生成"""
        category_data = {
            '工资': 10000,
            '奖金': 3000,
            '投资': 2000
        }
        
        filepath = self.visualizer.plot_category_pie(
            category_data,
            title='测试饼图',
            filename='test_pie.png',
            show=False
        )
        
        assert filepath is not None
        assert os.path.exists(filepath)
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_plot_category_pie_empty(self):
        """测试空数据饼图"""
        category_data = {}
        
        filepath = self.visualizer.plot_category_pie(
            category_data,
            show=False
        )
        
        # 空数据返回None
        assert filepath is None
    
    def test_plot_category_comparison(self):
        """测试收支分类对比图"""
        income_data = {
            '工资': 10000,
            '奖金': 3000
        }
        expense_data = {
            '餐饮': 2000,
            '交通': 500,
            '购物': 1500
        }
        
        filepath = self.visualizer.plot_category_comparison(
            income_data,
            expense_data,
            title='测试对比图',
            filename='test_comparison.png',
            show=False
        )
        
        assert filepath is not None
        assert os.path.exists(filepath)
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_plot_category_comparison_empty_income(self):
        """测试空收入数据的对比图"""
        income_data = {}
        expense_data = {
            '餐饮': 2000,
            '交通': 500
        }
        
        filepath = self.visualizer.plot_category_comparison(
            income_data,
            expense_data,
            filename='empty_income_comparison.png',
            show=False
        )
        
        assert filepath is not None
        assert os.path.exists(filepath)
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_plot_annual_summary(self):
        """测试年度汇总图"""
        monthly_data = [
            MonthlyReport('2024-01', 10000, 5000),
            MonthlyReport('2024-02', 11000, 5500),
            MonthlyReport('2024-03', 12000, 6000),
        ]
        for m in monthly_data:
            m.transaction_count = 10
        
        annual_report = AnnualReport(
            year=2024,
            total_income=33000,
            total_expense=16500,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 30000), ('奖金', 3000)],
                'expense': [('餐饮', 8000), ('交通', 3000), ('购物', 5500)]
            }
        )
        
        filepath = self.visualizer.plot_annual_summary(
            annual_report,
            filename='test_annual.png',
            show=False
        )
        
        assert filepath is not None
        assert os.path.exists(filepath)
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_plot_budget_vs_actual(self):
        """测试预算与实际支出对比图"""
        budget_data = {
            '餐饮': 2000,
            '交通': 800,
            '购物': 1500,
            '娱乐': 500
        }
        actual_data = {
            '餐饮': 2500,  # 超支
            '交通': 600,
            '购物': 1200,
            '娱乐': 800  # 超支
        }
        
        filepath = self.visualizer.plot_budget_vs_actual(
            budget_data,
            actual_data,
            title='预算对比测试',
            filename='test_budget.png',
            show=False
        )
        
        assert filepath is not None
        assert os.path.exists(filepath)
        
        # 清理
        if os.path.exists(filepath):
            os.unlink(filepath)
    
    def test_generate_text_report_monthly(self):
        """测试月度文本报表格式"""
        monthly_report = MonthlyReport(
            year_month='2024-01',
            total_income=15000.50,
            total_expense=8000.25,
            category_breakdown={
                'income': {'工资': 10000, '奖金': 5000.50},
                'expense': {'餐饮': 3000, '交通': 2000, '购物': 3000.25}
            },
            transaction_count=25
        )
        
        text = self.visualizer.generate_text_report(monthly_report)
        
        # 验证文本格式
        assert '月度财务报告' in text
        assert '2024-01' in text
        assert '总收入' in text
        assert '总支出' in text
        assert '结余' in text
        assert '交易笔数' in text
        assert '收入分类' in text
        assert '支出分类' in text
        assert '工资' in text
        assert '餐饮' in text
        # 验证金额格式
        assert '15,000.50' in text or '15000.50' in text
        assert '8,000.25' in text or '8000.25' in text
    
    def test_generate_text_report_annual(self):
        """测试年度文本报表格式"""
        monthly_data = [
            MonthlyReport('2024-01', 10000, 5000),
            MonthlyReport('2024-02', 11000, 5500),
        ]
        
        annual_report = AnnualReport(
            year=2024,
            total_income=21000,
            total_expense=10500,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 20000), ('奖金', 1000)],
                'expense': [('餐饮', 5000), ('交通', 3000), ('购物', 2500)]
            }
        )
        
        text = self.visualizer.generate_text_report(annual_report)
        
        # 验证文本格式
        assert '年度财务报告' in text
        assert '2024' in text
        assert '年度总收入' in text
        assert '年度总支出' in text
        assert '年度结余' in text
        assert '月均收入' in text
        assert '月度明细' in text
        assert '收入分类TOP5' in text
        assert '支出分类TOP5' in text
    
    def test_generate_text_report_save_to_file(self):
        """测试保存文本报表到文件"""
        monthly_report = MonthlyReport(
            year_month='2024-01',
            total_income=10000,
            total_expense=5000
        )
        
        text = self.visualizer.generate_text_report(monthly_report, save_to_file=True)
        
        # 验证文件已创建
        export_files = [f for f in os.listdir(EXPORT_CONFIG['export_dir']) 
                       if f.startswith('report_') and f.endswith('.txt')]
        assert len(export_files) > 0
        
        # 清理
        for f in export_files:
            os.unlink(os.path.join(EXPORT_CONFIG['export_dir'], f))
    
    def test_format_monthly_report(self):
        """测试格式化月度报表"""
        report = MonthlyReport(
            year_month='2024-06',
            total_income=20000,
            total_expense=12000,
            category_breakdown={
                'income': {'工资': 18000, '兼职': 2000},
                'expense': {'餐饮': 4000, '住房': 5000, '交通': 3000}
            },
            transaction_count=30
        )
        
        text = self.visualizer._format_monthly_report(report)
        
        assert '2024-06' in text
        assert '20,000.00' in text or '20000.00' in text
        assert '12,000.00' in text or '12000.00' in text
        assert '8,000.00' in text or '8000.00' in text  # 结余
        assert '30' in text  # 交易笔数
    
    def test_format_annual_report(self):
        """测试格式化年度报表"""
        monthly_data = [
            MonthlyReport('2024-01', 10000, 5000),
            MonthlyReport('2024-02', 10500, 5200),
        ]
        
        report = AnnualReport(
            year=2024,
            total_income=20500,
            total_expense=10200,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 18000), ('奖金', 2500)],
                'expense': [('餐饮', 4000), ('住房', 3500)]
            }
        )
        
        text = self.visualizer._format_annual_report(report)
        
        assert '2024' in text
        assert '月度明细' in text
        assert '2024-01' in text
        assert '2024-02' in text


class TestDashboard:
    """测试Dashboard类"""
    
    def setup_method(self):
        """设置"""
        self.visualizer = FinanceVisualizer()
        self.dashboard = Dashboard(self.visualizer)
    
    def test_init(self):
        """测试初始化"""
        assert hasattr(self.dashboard, 'visualizer')
        assert isinstance(self.dashboard.visualizer, FinanceVisualizer)
    
    def test_show_monthly_dashboard(self, capsys):
        """测试月度仪表盘数据整合"""
        monthly_report = MonthlyReport(
            year_month='2024-01',
            total_income=15000,
            total_expense=8000,
            category_breakdown={
                'income': {'工资': 12000, '奖金': 3000},
                'expense': {'餐饮': 3000, '交通': 2000, '购物': 3000}
            },
            transaction_count=20
        )
        
        trend_data = {
            'months': ['2023-10', '2023-11', '2023-12', '2024-01'],
            'income': [10000, 11000, 12000, 15000],
            'expense': [6000, 7000, 7500, 8000],
            'balance': [4000, 4000, 4500, 7000]
        }
        
        # 捕获输出
        self.dashboard.show_monthly_dashboard(monthly_report, trend_data)
        
        # 验证输出
        captured = capsys.readouterr()
        assert '月度财务仪表盘' in captured.out
        assert '月度财务报告' in captured.out
    
    def test_show_monthly_dashboard_without_trend(self, capsys):
        """测试没有趋势数据的月度仪表盘"""
        monthly_report = MonthlyReport(
            year_month='2024-01',
            total_income=15000,
            total_expense=8000,
            category_breakdown={
                'income': {'工资': 12000, '奖金': 3000},
                'expense': {'餐饮': 3000, '交通': 2000, '购物': 3000}
            },
            transaction_count=20
        )
        
        self.dashboard.show_monthly_dashboard(monthly_report)
        
        captured = capsys.readouterr()
        assert '月度财务仪表盘' in captured.out
        assert '月度财务报告' in captured.out
    
    def test_show_annual_dashboard(self, capsys):
        """测试年度仪表盘"""
        monthly_data = [
            MonthlyReport('2024-01', 10000, 5000),
            MonthlyReport('2024-02', 11000, 5500),
            MonthlyReport('2024-03', 10500, 5200),
        ]
        
        annual_report = AnnualReport(
            year=2024,
            total_income=31500,
            total_expense=15700,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 28000), ('奖金', 3500)],
                'expense': [('餐饮', 6000), ('住房', 5000), ('交通', 4700)]
            }
        )
        
        self.dashboard.show_annual_dashboard(annual_report)
        
        captured = capsys.readouterr()
        assert '年度财务仪表盘' in captured.out
        assert '年度财务报告' in captured.out
        assert '2024' in captured.out
    
    def test_dashboard_summary_generation(self, capsys):
        """测试摘要信息生成"""
        monthly_report = MonthlyReport(
            year_month='2024-06',
            total_income=25000.75,
            total_expense=18500.50,
            transaction_count=35
        )
        
        self.dashboard.show_monthly_dashboard(monthly_report)
        
        captured = capsys.readouterr()
        # 验证摘要信息
        assert '总收入' in captured.out
        assert '总支出' in captured.out
        assert '结余' in captured.out
        assert '交易笔数' in captured.out
        assert '35' in captured.out  # 交易笔数
