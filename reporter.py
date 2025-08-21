from colorama import Fore, Back, Style
from typing import List
from config import ReportMode, LANGUAGES
from models import CodeMetrics, AnalysisResult
from analyzer import CodeAnalyzer

class ReportGenerator:
    """报告生成器"""

    def __init__(self, analyzer: CodeAnalyzer):
        self.analyzer = analyzer
        self.translations = analyzer.translations

    def get_score_color(self, score: float) -> str:
        """根据分数返回对应的颜色代码"""
        if score >= 80:
            return Fore.GREEN
        elif score >= 60:
            return Fore.CYAN
        elif score >= 40:
            return Fore.YELLOW
        elif score >= 20:
            return Fore.RED
        else:
            return Back.RED + Fore.WHITE

    def get_score_description(self, score: float) -> str:
        """根据分数返回描述"""
        if score >= 80:
            return self.translations['excellent']
        elif score >= 60:
            return self.translations['good']
        elif score >= 40:
            return self.translations['average']
        elif score >= 20:
            return self.translations['bad']
        else:
            return self.translations['horrible']

    def generate_terminal_report(self, mode: ReportMode = ReportMode.SUMMARY) -> None:
        """生成终端报告"""
        print(Fore.CYAN + Style.BRIGHT + "=" * 60)
        print(Fore.CYAN + Style.BRIGHT + f" {self.translations['title']} ".center(58, "="))
        print(Fore.CYAN + Style.BRIGHT + "=" * 60 + "\n")

        # 项目摘要
        avg_score, avg_metrics = self.analyzer.get_project_summary()

        print(Fore.YELLOW + Style.BRIGHT + self.translations['summary'] + ":")
        print("-" * 40)

        color = self.get_score_color(avg_score)
        print(f"{self.translations['score']}: {color}{avg_score}/100")
        print(f"   {self.get_score_description(avg_score)}\n")

        if mode == ReportMode.DETAILED:
            print(Fore.YELLOW + Style.BRIGHT + "\n" + self.translations['detailed'] + ":")
            print("-" * 40)

            metrics = [
                (self.translations['cyclomatic'], avg_metrics.cyclomatic_complexity),
                (self.translations['function_length'], avg_metrics.function_length),
                (self.translations['comment_coverage'], avg_metrics.comment_coverage),
                (self.translations['error_handling'], avg_metrics.error_handling),
                (self.translations['naming'], avg_metrics.naming_conventions),
                (self.translations['duplication'], avg_metrics.code_duplication),
                (self.translations['structure'], avg_metrics.code_structure),
            ]

            for name, value in metrics:
                # 代码重复度是反向指标，需要特殊处理颜色
                if name != self.translations['duplication']:
                    color = self.get_score_color(value)
                else:
                    color = self.get_score_color(100 - value)
                print(f"• {name}: {color}{value}/100")

        # 文件详情
        if mode == ReportMode.DETAILED and self.analyzer.results:
            print(Fore.YELLOW + Style.BRIGHT + "\n" + self.translations['file_analysis'] + ":")
            print("-" * 40)

            # 按分数排序，从低到高
            for result in sorted(self.analyzer.results, key=lambda x: x.overall_score):
                color = self.get_score_color(result.overall_score)
                print(f"\n{Fore.WHITE}{result.filename}: {color}{result.overall_score}/100")

                print(f"  {self.translations['issues_found']}:")
                if result.issues:
                    for issue in result.issues:
                        print(f"  - {Fore.RED}{issue}")
                else:
                    print(f"  - {Fore.GREEN}{self.translations['no_issues']}")

        print("\n" + Style.RESET_ALL)

    def generate_markdown_report(self, output_file: str) -> None:
        """生成Markdown报告"""
        avg_score, avg_metrics = self.analyzer.get_project_summary()

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# {self.translations['title']}\n\n")

            # 总体评分
            f.write("## " + self.translations['summary'] + "\n\n")
            f.write(f"| {self.translations['score']} | {avg_score}/100 | {self.get_score_description(avg_score)} |\n")
            f.write("|----------------|----------------|----------------------------------------|\n\n")

            # 详细指标
            f.write("## " + self.translations['detailed'] + "\n\n")
            f.write("| 指标 | 得分 |\n")
            f.write("|------|------|\n")

            metrics = [
                (self.translations['cyclomatic'], avg_metrics.cyclomatic_complexity),
                (self.translations['function_length'], avg_metrics.function_length),
                (self.translations['comment_coverage'], avg_metrics.comment_coverage),
                (self.translations['error_handling'], avg_metrics.error_handling),
                (self.translations['naming'], avg_metrics.naming_conventions),
                (self.translations['duplication'], avg_metrics.code_duplication),
                (self.translations['structure'], avg_metrics.code_structure),
            ]

            for name, value in metrics:
                f.write(f"| {name} | {value}/100 |\n")

            # 文件分析
            if self.analyzer.results:
                f.write("\n## " + self.translations['file_analysis'] + "\n\n")

                for result in sorted(self.analyzer.results, key=lambda x: x.overall_score):
                    f.write(f"### {result.filename}\n")
                    f.write(f"- {self.translations['score']}: {result.overall_score}/100\n")
                    f.write(f"- {self.translations['issues_found']}:\n")

                    if result.issues:
                        for issue in result.issues:
                            f.write(f"  - {issue}\n")
                    else:
                        f.write(f"  - {self.translations['no_issues']}\n")

                    f.write("\n")
