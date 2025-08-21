import argparse
from colorama import init
from config import AppConfig, ReportMode
from analyzer import CodeAnalyzer
from reporter import ReportGenerator

def main():
    """主函数"""
    # 初始化colorama以支持跨平台彩色输出
    init(autoreset=True)

    parser = argparse.ArgumentParser(description='Code Shit Mountain Analyzer - 揭露你的代码有多烂')
    parser.add_argument('path', help='要分析的文件或目录路径')
    parser.add_argument('--mode', choices=['summary', 'detailed'], default='summary',
                        help='报告模式：摘要(summary)或详细(detailed)')
    parser.add_argument('--lang', choices=['en', 'zh'], default='en',
                        help='报告语言：英文(en)或中文(zh)')
    parser.add_argument('--output', help='Markdown报告输出文件路径')
    parser.add_argument('--config', help='配置文件路径')

    args = parser.parse_args()

    # 初始化配置
    config = AppConfig()
    if args.config:
        config.load_from_file(args.config)

    # 初始化分析器
    analyzer = CodeAnalyzer(lang=args.lang, config=config)

    # 执行分析
    print(f"正在分析 {args.path} ...\n")
    analyzer.analyze_project(args.path)

    # 生成报告
    report_generator = ReportGenerator(analyzer)
    report_generator.generate_terminal_report(ReportMode(args.mode))

    # 生成Markdown报告（如果需要）
    if args.output:
        report_generator.generate_markdown_report(args.output)
        print(f"Markdown报告已生成: {args.output}")



# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
