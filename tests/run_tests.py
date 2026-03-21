"""
测试运行器 - 智能财务管理系统

使用方法:
    python tests/run_tests.py              # 运行所有测试
    python tests/run_tests.py -v           # 详细输出
    python tests/run_tests.py unit         # 仅运行单元测试
    python tests/run_tests.py integration  # 仅运行集成测试
    python tests/run_tests.py e2e          # 仅运行端到端测试
    python tests/run_tests.py models       # 仅运行模型测试
    python tests/run_tests.py utils        # 仅运行工具测试
    python tests/run_tests.py config       # 仅运行配置测试
    python tests/run_tests.py data         # 仅运行数据管理测试
    python tests/run_tests.py visualizer   # 仅运行可视化测试
    python tests/run_tests.py cli          # 仅运行CLI测试
    python tests/run_tests.py main         # 仅运行主程序测试
"""

import unittest
import sys
import os
import argparse

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入所有测试模块
from tests.test_models import (
    TestTransactionType, TestPermission, TestTransaction,
    TestUser, TestCategory, TestMonthlyReport, TestAnnualReport, TestQueryFilter
)
from tests.test_utils import (
    TestValidationError, TestAuthenticationError, TestDataFormatError,
    TestValidator, TestSecurityUtils, TestFormatUtils, TestDateUtils,
    TestCalculationUtils, TestHelperFunctions
)
from tests.test_config import (
    TestBaseDir, TestDatabaseConfig, TestCategories, TestRoles,
    TestDefaultUsers, TestReportConfig, TestValidation, TestVisualization,
    TestExportConfig, TestConfigConsistency
)
from tests.test_data_manager import (
    TestDatabaseManager, TestTransactionManager, TestUserManager,
    TestReportManager, TestFinanceManager
)
from tests.test_visualizer import (
    TestFinanceVisualizer, TestDashboard, TestVisualizationIntegration
)
from tests.test_cli import (
    TestColors, TestCLIInitialization, TestCLIColorMethods, TestCLIInputMethods,
    TestCLILogin, TestCLIMenus, TestCLITransactionManagement, TestCLIDisplay,
    TestCLIQuery, TestCLIReports, TestCLIDataAnalysis, TestCLISystemManagement,
    TestCLIExport, TestCLIRun
)
from tests.test_main import (
    TestPrintBanner, TestRunDemo, TestGenerateSampleData, TestRunTests,
    TestMainFunction, TestArgumentParser, TestEndToEndWorkflow,
    TestDemoOutput, TestErrorHandling
)


def create_unit_test_suite():
    """创建单元测试套件"""
    suite = unittest.TestSuite()

    # 模型测试
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestTransactionType))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPermission))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestTransaction))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestUser))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCategory))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestMonthlyReport))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAnnualReport))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestQueryFilter))

    # 工具测试
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestValidationError))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAuthenticationError))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDataFormatError))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestValidator))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestSecurityUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFormatUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDateUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCalculationUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestHelperFunctions))

    # 配置测试
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestBaseDir))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDatabaseConfig))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCategories))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRoles))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDefaultUsers))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestReportConfig))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestValidation))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestVisualization))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestExportConfig))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestConfigConsistency))

    return suite


def create_integration_test_suite():
    """创建集成测试套件"""
    suite = unittest.TestSuite()

    # 数据管理测试
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDatabaseManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestTransactionManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestUserManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestReportManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFinanceManager))

    # 可视化测试
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFinanceVisualizer))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDashboard))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestVisualizationIntegration))

    # CLI测试
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestColors))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIInitialization))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIColorMethods))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIInputMethods))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLILogin))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIMenus))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLITransactionManagement))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIDisplay))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIQuery))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIReports))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIDataAnalysis))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLISystemManagement))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIExport))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIRun))

    return suite


def create_e2e_test_suite():
    """创建端到端测试套件"""
    suite = unittest.TestSuite()

    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPrintBanner))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRunDemo))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestGenerateSampleData))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRunTests))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestMainFunction))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestArgumentParser))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestEndToEndWorkflow))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDemoOutput))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestErrorHandling))

    return suite


def create_models_test_suite():
    """创建模型测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestTransactionType))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPermission))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestTransaction))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestUser))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCategory))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestMonthlyReport))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAnnualReport))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestQueryFilter))
    return suite


def create_utils_test_suite():
    """创建工具测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestValidationError))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAuthenticationError))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDataFormatError))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestValidator))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestSecurityUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFormatUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDateUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCalculationUtils))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestHelperFunctions))
    return suite


def create_config_test_suite():
    """创建配置测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestBaseDir))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDatabaseConfig))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCategories))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRoles))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDefaultUsers))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestReportConfig))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestValidation))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestVisualization))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestExportConfig))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestConfigConsistency))
    return suite


def create_data_manager_test_suite():
    """创建数据管理测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDatabaseManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestTransactionManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestUserManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestReportManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFinanceManager))
    return suite


def create_visualizer_test_suite():
    """创建可视化测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFinanceVisualizer))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDashboard))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestVisualizationIntegration))
    return suite


def create_cli_test_suite():
    """创建CLI测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestColors))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIInitialization))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIColorMethods))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIInputMethods))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLILogin))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIMenus))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLITransactionManagement))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIDisplay))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIQuery))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIReports))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIDataAnalysis))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLISystemManagement))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIExport))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCLIRun))
    return suite


def create_main_test_suite():
    """创建主程序测试套件"""
    suite = unittest.TestSuite()
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPrintBanner))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRunDemo))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestGenerateSampleData))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRunTests))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestMainFunction))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestArgumentParser))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestEndToEndWorkflow))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDemoOutput))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestErrorHandling))
    return suite


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='智能财务管理系统测试运行器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
测试类型:
  unit          单元测试 (models, utils, config)
  integration   集成测试 (data_manager, visualizer, cli)
  e2e           端到端测试 (main)
  all           所有测试

特定模块:
  models        仅模型测试
  utils         仅工具测试
  config        仅配置测试
  data          仅数据管理测试
  visualizer    仅可视化测试
  cli           仅CLI测试
  main          仅主程序测试
        """
    )

    parser.add_argument(
        'test_type',
        nargs='?',
        default='all',
        choices=['unit', 'integration', 'e2e', 'all', 'models', 'utils',
                 'config', 'data', 'visualizer', 'cli', 'main'],
        help='要运行的测试类型 (默认: all)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='详细输出'
    )

    parser.add_argument(
        '--coverage',
        action='store_true',
        help='生成覆盖率报告 (需要 coverage 包)'
    )

    args = parser.parse_args()

    # 根据测试类型选择测试套件
    if args.test_type == 'unit':
        suite = create_unit_test_suite()
        print("=" * 60)
        print("运行单元测试")
        print("=" * 60)
    elif args.test_type == 'integration':
        suite = create_integration_test_suite()
        print("=" * 60)
        print("运行集成测试")
        print("=" * 60)
    elif args.test_type == 'e2e':
        suite = create_e2e_test_suite()
        print("=" * 60)
        print("运行端到端测试")
        print("=" * 60)
    elif args.test_type == 'models':
        suite = create_models_test_suite()
        print("=" * 60)
        print("运行模型测试")
        print("=" * 60)
    elif args.test_type == 'utils':
        suite = create_utils_test_suite()
        print("=" * 60)
        print("运行工具测试")
        print("=" * 60)
    elif args.test_type == 'config':
        suite = create_config_test_suite()
        print("=" * 60)
        print("运行配置测试")
        print("=" * 60)
    elif args.test_type == 'data':
        suite = create_data_manager_test_suite()
        print("=" * 60)
        print("运行数据管理测试")
        print("=" * 60)
    elif args.test_type == 'visualizer':
        suite = create_visualizer_test_suite()
        print("=" * 60)
        print("运行可视化测试")
        print("=" * 60)
    elif args.test_type == 'cli':
        suite = create_cli_test_suite()
        print("=" * 60)
        print("运行CLI测试")
        print("=" * 60)
    elif args.test_type == 'main':
        suite = create_main_test_suite()
        print("=" * 60)
        print("运行主程序测试")
        print("=" * 60)
    else:  # all
        suite = unittest.TestSuite()
        suite.addTests(create_unit_test_suite())
        suite.addTests(create_integration_test_suite())
        suite.addTests(create_e2e_test_suite())
        print("=" * 60)
        print("运行所有测试")
        print("=" * 60)

    # 设置详细级别
    verbosity = 2 if args.verbose else 1

    # 运行测试
    if args.coverage:
        try:
            import coverage
            cov = coverage.Coverage(source=['models', 'utils', 'config', 'data_manager', 'visualizer', 'cli', 'main'])
            cov.start()

            runner = unittest.TextTestRunner(verbosity=verbosity)
            result = runner.run(suite)

            cov.stop()
            cov.save()

            print("\n" + "=" * 60)
            print("覆盖率报告")
            print("=" * 60)
            cov.report()

            # 生成HTML报告
            cov.html_report(directory='htmlcov')
            print(f"\nHTML覆盖率报告已生成: htmlcov/index.html")

        except ImportError:
            print("警告: coverage 包未安装，跳过覆盖率报告")
            print("安装: pip install coverage")
            runner = unittest.TextTestRunner(verbosity=verbosity)
            result = runner.run(suite)
    else:
        runner = unittest.TextTestRunner(verbosity=verbosity)
        result = runner.run(suite)

    # 返回退出码
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
