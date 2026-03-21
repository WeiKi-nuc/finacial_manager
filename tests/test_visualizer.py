"""
集成测试 - 可视化层 (visualizer.py)

测试范围:
- FinanceVisualizer: 图表创建和配置
- Dashboard: 仪表板数据展示
- 文本报表生成
"""

import unittest
import os
import tempfile
from unittest.mock import patch, MagicMock

from visualizer import FinanceVisualizer, Dashboard
from models import MonthlyReport, AnnualReport, Transaction, TransactionType
from config import VISUALIZATION, EXPORT_CONFIG


class TestFinanceVisualizer(unittest.TestCase):
    """测试财务可视化器"""

    def setUp(self):
        """设置测试环境"""
        self.visualizer = FinanceVisualizer()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理测试环境"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.visualizer.style, VISUALIZATION['style'])
        self.assertEqual(self.visualizer.figure_size, VISUALIZATION['figure_size'])
        self.assertEqual(self.visualizer.dpi, VISUALIZATION['dpi'])
        self.assertEqual(self.visualizer.colors, VISUALIZATION['color_palette'])

    def test_create_figure(self):
        """测试创建图表"""
        fig, ax = self.visualizer._create_figure()
        self.assertIsNotNone(fig)
        self.assertIsNotNone(ax)

    def test_create_figure_custom_size(self):
        """测试创建自定义尺寸图表"""
        fig, ax = self.visualizer._create_figure((12, 8))
        self.assertIsNotNone(fig)
        self.assertIsNotNone(ax)

    @patch('matplotlib.pyplot.show')
    @patch('matplotlib.figure.Figure.savefig')
    def test_save_or_show_save_only(self, mock_savefig, mock_show):
        """测试仅保存图表"""
        fig, ax = self.visualizer._create_figure()
        result = self.visualizer._save_or_show(fig, filename='test.png', show=False)
        mock_savefig.assert_called_once()
        mock_show.assert_not_called()
        self.assertIsNotNone(result)

    @patch('matplotlib.pyplot.show')
    @patch('matplotlib.figure.Figure.savefig')
    def test_save_or_show_show_only(self, mock_savefig, mock_show):
        """测试仅显示图表"""
        fig, ax = self.visualizer._create_figure()
        result = self.visualizer._save_or_show(fig, filename=None, show=True)
        mock_savefig.assert_not_called()
        mock_show.assert_called_once()
        self.assertIsNone(result)

    @patch('matplotlib.pyplot.show')
    def test_plot_monthly_trend(self, mock_show):
        """测试绘制月度趋势图"""
        trend_data = {
            'months': ['2024-01', '2024-02', '2024-03'],
            'income': [10000, 12000, 11000],
            'expense': [5000, 6000, 5500],
            'balance': [5000, 6000, 5500]
        }
        result = self.visualizer.plot_monthly_trend(
            trend_data, title='测试趋势图', show=False
        )
        mock_show.assert_not_called()

    @patch('matplotlib.pyplot.show')
    def test_plot_monthly_trend_with_save(self, mock_show):
        """测试绘制并保存月度趋势图"""
        trend_data = {
            'months': ['2024-01', '2024-02'],
            'income': [10000, 12000],
            'expense': [5000, 6000],
            'balance': [5000, 6000]
        }
        with patch.object(self.visualizer, '_save_or_show') as mock_save:
            mock_save.return_value = '/path/to/file.png'
            result = self.visualizer.plot_monthly_trend(
                trend_data, filename='test.png', show=False
            )
            mock_save.assert_called_once()

    @patch('matplotlib.pyplot.show')
    def test_plot_category_pie(self, mock_show):
        """测试绘制分类饼图"""
        category_data = {
            '餐饮': 3000,
            '交通': 2000,
            '购物': 5000
        }
        result = self.visualizer.plot_category_pie(
            category_data, title='支出分类', show=False
        )
        mock_show.assert_not_called()

    def test_plot_category_pie_empty(self):
        """测试空数据饼图"""
        with patch('builtins.print') as mock_print:
            result = self.visualizer.plot_category_pie({})
            mock_print.assert_called_with("没有数据可显示")
            self.assertIsNone(result)

    @patch('matplotlib.pyplot.show')
    def test_plot_category_comparison(self, mock_show):
        """测试绘制分类对比图"""
        income_data = {'工资': 10000, '奖金': 2000}
        expense_data = {'餐饮': 3000, '交通': 2000}
        result = self.visualizer.plot_category_comparison(
            income_data, expense_data, title='收支对比', show=False
        )
        mock_show.assert_not_called()

    @patch('matplotlib.pyplot.show')
    def test_plot_category_comparison_empty_income(self, mock_show):
        """测试收入为空时的对比图"""
        result = self.visualizer.plot_category_comparison(
            {}, {'餐饮': 3000}, show=False
        )
        mock_show.assert_not_called()

    @patch('matplotlib.pyplot.show')
    def test_plot_annual_summary(self, mock_show):
        """测试绘制年度汇总图"""
        monthly_data = [
            MonthlyReport(year_month='2024-01', total_income=10000, total_expense=5000),
            MonthlyReport(year_month='2024-02', total_income=12000, total_expense=6000)
        ]
        annual_report = AnnualReport(
            year=2024,
            total_income=22000,
            total_expense=11000,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 20000), ('奖金', 2000)],
                'expense': [('餐饮', 5000), ('交通', 3000)]
            }
        )
        result = self.visualizer.plot_annual_summary(annual_report, show=False)
        mock_show.assert_not_called()

    @patch('matplotlib.pyplot.show')
    def test_plot_budget_vs_actual(self, mock_show):
        """测试绘制预算vs实际对比图"""
        budget_data = {'餐饮': 3000, '交通': 2000, '购物': 5000}
        actual_data = {'餐饮': 3500, '交通': 1800, '购物': 4500}
        result = self.visualizer.plot_budget_vs_actual(
            budget_data, actual_data, title='预算对比', show=False
        )
        mock_show.assert_not_called()

    def test_generate_text_report_monthly(self):
        """测试生成月度文本报表"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000,
            total_expense=5000,
            category_breakdown={
                'income': {'工资': 10000},
                'expense': {'餐饮': 3000, '交通': 2000}
            },
            transaction_count=10
        )
        text = self.visualizer.generate_text_report(report)
        self.assertIn('月度财务报告', text)
        self.assertIn('2024-01', text)
        self.assertIn('总收入', text)
        self.assertIn('总支出', text)
        self.assertIn('结余', text)
        self.assertIn('¥10,000.00', text)
        self.assertIn('¥5,000.00', text)

    def test_generate_text_report_annual(self):
        """测试生成年文本报表"""
        monthly_data = [
            MonthlyReport(year_month='2024-01', total_income=10000, total_expense=5000),
            MonthlyReport(year_month='2024-02', total_income=12000, total_expense=6000)
        ]
        annual_report = AnnualReport(
            year=2024,
            total_income=22000,
            total_expense=11000,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 20000)],
                'expense': [('餐饮', 5000)]
            }
        )
        text = self.visualizer.generate_text_report(annual_report)
        self.assertIn('年度财务报告', text)
        self.assertIn('2024', text)
        self.assertIn('年度总收入', text)
        self.assertIn('年度总支出', text)

    def test_generate_text_report_save_to_file(self):
        """测试保存文本报表到文件"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000,
            total_expense=5000
        )
        with patch('builtins.open', unittest.mock.mock_open()) as mock_file:
            with patch('os.path.join', return_value='/test/path/report.txt'):
                with patch('builtins.print'):
                    text = self.visualizer.generate_text_report(report, save_to_file=True)
                    mock_file.assert_called_once()

    def test_format_monthly_report(self):
        """测试格式化月度报表"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000,
            total_expense=5000,
            category_breakdown={
                'income': {'工资': 8000, '奖金': 2000},
                'expense': {'餐饮': 2000, '交通': 1000}
            },
            transaction_count=15
        )
        text = self.visualizer._format_monthly_report(report)
        self.assertIn('工资', text)
        self.assertIn('奖金', text)
        self.assertIn('餐饮', text)
        self.assertIn('交通', text)
        self.assertIn('交易笔数', text)
        self.assertIn('15', text)

    def test_format_annual_report(self):
        """测试格式化年度报表"""
        monthly_data = [
            MonthlyReport(year_month='2024-01', total_income=10000, total_expense=5000),
            MonthlyReport(year_month='2024-02', total_income=11000, total_expense=5500)
        ]
        report = AnnualReport(
            year=2024,
            total_income=21000,
            total_expense=10500,
            monthly_data=monthly_data,
            top_categories={
                'income': [('工资', 20000), ('奖金', 1000)],
                'expense': [('餐饮', 5000), ('交通', 3000)]
            }
        )
        text = self.visualizer._format_annual_report(report)
        self.assertIn('月度明细', text)
        self.assertIn('收入分类TOP5', text)
        self.assertIn('支出分类TOP5', text)
        self.assertIn('月均收入', text)
        self.assertIn('月均支出', text)


class TestDashboard(unittest.TestCase):
    """测试仪表盘"""

    def setUp(self):
        """设置测试环境"""
        self.visualizer = FinanceVisualizer()
        self.dashboard = Dashboard(self.visualizer)

    @patch('builtins.print')
    @patch.object(FinanceVisualizer, 'plot_category_pie')
    @patch.object(FinanceVisualizer, 'plot_monthly_trend')
    def test_show_monthly_dashboard(self, mock_trend, mock_pie, mock_print):
        """测试显示月度仪表盘"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000,
            total_expense=5000,
            category_breakdown={
                'income': {'工资': 10000},
                'expense': {'餐饮': 3000, '交通': 2000}
            }
        )
        trend_data = {
            'months': ['2024-01'],
            'income': [10000],
            'expense': [5000],
            'balance': [5000]
        }
        self.dashboard.show_monthly_dashboard(report, trend_data)

        # 验证文本报表被打印
        mock_print.assert_called()
        # 验证图表被生成
        mock_pie.assert_called_once()
        mock_trend.assert_called_once()

    @patch('builtins.print')
    @patch.object(FinanceVisualizer, 'plot_category_pie')
    def test_show_monthly_dashboard_no_trend(self, mock_pie, mock_print):
        """测试显示月度仪表盘（无趋势数据）"""
        report = MonthlyReport(
            year_month='2024-01',
            total_income=10000,
            total_expense=5000,
            category_breakdown={'expense': {'餐饮': 3000}}
        )
        self.dashboard.show_monthly_dashboard(report, trend_data=None)
        mock_pie.assert_called_once()

    @patch('builtins.print')
    @patch.object(FinanceVisualizer, 'plot_annual_summary')
    def test_show_annual_dashboard(self, mock_summary, mock_print):
        """测试显示年度仪表盘"""
        monthly_data = [
            MonthlyReport(year_month='2024-01', total_income=10000, total_expense=5000)
        ]
        annual_report = AnnualReport(
            year=2024,
            total_income=10000,
            total_expense=5000,
            monthly_data=monthly_data
        )
        self.dashboard.show_annual_dashboard(annual_report)
        mock_summary.assert_called_once()

    def test_dashboard_default_visualizer(self):
        """测试仪表盘默认可视化器"""
        dashboard = Dashboard()
        self.assertIsNotNone(dashboard.visualizer)
        self.assertIsInstance(dashboard.visualizer, FinanceVisualizer)


class TestVisualizationIntegration(unittest.TestCase):
    """测试可视化集成"""

    def setUp(self):
        """设置测试环境"""
        self.visualizer = FinanceVisualizer()

    def test_color_palette_length(self):
        """测试颜色调色板长度"""
        self.assertGreaterEqual(len(self.visualizer.colors), 6)

    def test_color_palette_format(self):
        """测试颜色格式"""
        for color in self.visualizer.colors:
            self.assertTrue(color.startswith('#'))
            self.assertEqual(len(color), 7)

    def test_figure_size_tuple(self):
        """测试图表尺寸为元组"""
        self.assertIsInstance(self.visualizer.figure_size, tuple)
        self.assertEqual(len(self.visualizer.figure_size), 2)
        self.assertIsInstance(self.visualizer.figure_size[0], int)
        self.assertIsInstance(self.visualizer.figure_size[1], int)

    def test_dpi_positive(self):
        """测试DPI为正数"""
        self.assertGreater(self.visualizer.dpi, 0)


if __name__ == '__main__':
    unittest.main()
