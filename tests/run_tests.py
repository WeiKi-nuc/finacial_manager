"""
测试运行脚本

运行所有测试并生成覆盖率报告

Usage:
    python run_tests.py              # 运行所有测试
    python run_tests.py --coverage   # 运行测试并生成覆盖率报告
    python run_tests.py --verbose    # 详细输出模式
"""

import sys
import os
import unittest
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_tests(verbose=False, pattern='test_*.py'):
    """运行所有测试"""
    loader = unittest.TestLoader()
    start_dir = os.path.dirname(os.path.abspath(__file__))
    suite = loader.discover(start_dir, pattern=pattern)
    
    runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
    result = runner.run(suite)
    
    return result.wasSuccessful()


def run_with_coverage():
    """运行测试并生成覆盖率报告"""
    try:
        import coverage
    except ImportError:
        print("coverage 模块未安装，请运行: pip install coverage")
        return run_tests(verbose=True)
    
    cov = coverage.Coverage(
        source=[os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],
        omit=['*/tests/*', '*/__pycache__/*']
    )
    
    cov.start()
    
    success = run_tests(verbose=True)
    
    cov.stop()
    cov.save()
    
    print("\n" + "=" * 60)
    print("覆盖率报告")
    print("=" * 60)
    cov.report()
    
    html_dir = os.path.join(os.path.dirname(__file__), 'htmlcov')
    cov.html_report(directory=html_dir)
    print(f"\nHTML覆盖率报告已生成: {html_dir}")
    
    return success


def main():
    parser = argparse.ArgumentParser(description='运行测试')
    parser.add_argument('--coverage', action='store_true',
                       help='生成覆盖率报告')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='详细输出')
    parser.add_argument('--pattern', default='test_*.py',
                       help='测试文件匹配模式')
    
    args = parser.parse_args()
    
    if args.coverage:
        success = run_with_coverage()
    else:
        success = run_tests(verbose=args.verbose, pattern=args.pattern)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
