import os
import re
from typing import List, Tuple, Optional
from config import AppConfig, LANGUAGES
from models import CodeMetrics, AnalysisResult

class CodeAnalyzer:
    """代码分析器主类"""

    def __init__(self, lang: str = 'en', config: AppConfig = AppConfig()):
        self.lang = lang if lang in LANGUAGES else 'en'
        self.translations = LANGUAGES[self.lang]
        self.results: List[AnalysisResult] = []
        self.config = config

    def analyze_project(self, path: str) -> List[AnalysisResult]:
        """分析整个项目"""
        self.results = []

        if os.path.isfile(path):
            if path.endswith(('.java', '.kt')):
                result = self.analyze_file(path)
                self.results.append(result)
        elif os.path.isdir(path):
            for root, _, files in os.walk(path):
                for file in files:
                    if file.endswith(('.java', '.kt')):
                        file_path = os.path.join(root, file)
                        result = self.analyze_file(file_path)
                        self.results.append(result)

        return self.results

    def analyze_file(self, file_path: str) -> AnalysisResult:
        """分析单个文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            return AnalysisResult(
                filename=file_path,
                metrics=CodeMetrics(),
                issues=[f"无法读取文件: {str(e)}"]
            )

        # 分析各个维度
        cyclomatic = self.analyze_cyclomatic_complexity(code, file_path)
        func_length = self.analyze_function_length(code, file_path)
        comments = self.analyze_comment_coverage(code)
        error_handling = self.analyze_error_handling(code)
        naming = self.analyze_naming_conventions(code, file_path)
        duplication = self.analyze_code_duplication(code)
        structure = self.analyze_code_structure(code, file_path)

        # 收集问题
        issues = []
        if cyclomatic < 50:
            issues.append(self.translations['complexity_warning'])
        if func_length < 50:
            issues.append(self.translations['long_function'])
        if comments < 30:
            issues.append(self.translations['comment_warning'])
        if error_handling < 50:
            issues.append(self.translations['error_handling_warning'])
        if naming < 50:
            issues.append(self.translations['naming_warning'])
        if duplication > 30:
            issues.append(self.translations['duplication_warning'])
        if structure < 50:
            issues.append(self.translations['structure_warning'])

        metrics = CodeMetrics(
            cyclomatic_complexity=cyclomatic,
            function_length=func_length,
            comment_coverage=comments,
            error_handling=error_handling,
            naming_conventions=naming,
            code_duplication=duplication,
            code_structure=structure
        )

        return AnalysisResult(
            filename=file_path,
            metrics=metrics,
            issues=issues
        )

    def analyze_cyclomatic_complexity(self, code: str, file_path: str) -> float:
        """分析循环复杂度"""
        # 简单实现：统计控制流语句
        complexity = 1  # 基础复杂度

        control_flow_keywords = [
            'if', 'else', 'switch', 'case', 'for', 'while',
            'do', 'break', 'continue', 'return', 'catch', 'throw'
        ]

        # 粗略统计控制流关键字出现次数
        for keyword in control_flow_keywords:
            # 简单正则匹配整个单词
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = re.findall(pattern, code)
            complexity += len(matches)

        # 将复杂度映射到0-100的评分（值越高越好）
        max_complexity = self.config.get('max_cyclomatic_complexity') * 5  # 基于配置的合理最大值
        complexity = min(complexity, max_complexity)
        score = 100 * (1 - (complexity / max_complexity))

        return round(score, 1)

    def analyze_function_length(self, code: str, file_path: str) -> float:
        """分析函数长度"""
        lines = code.split('\n')
        total_lines = len(lines)

        # 检测函数定义
        function_keywords = ['function', 'def', 'fun']
        function_count = 0

        for line in lines:
            stripped_line = line.strip()
            for keyword in function_keywords:
                if stripped_line.startswith(keyword + ' ') or stripped_line.startswith(keyword + '('):
                    function_count += 1

        if function_count == 0:
            return 100.0  # 没有函数，给满分

        avg_lines_per_function = total_lines / function_count

        # 将函数长度映射到0-100的评分
        max_acceptable = self.config.get('max_function_lines')
        if avg_lines_per_function <= max_acceptable:
            return 100.0

        # 超过阈值后分数下降
        score = 100 * (max_acceptable / avg_lines_per_function)
        return round(max(0, score), 1)

    def analyze_comment_coverage(self, code: str) -> float:
        """分析注释覆盖率"""
        lines = code.split('\n')
        total_lines = max(1, len(lines))  # 避免除以0
        comment_lines = 0

        in_block_comment = False

        for line in lines:
            stripped_line = line.strip()

            # 空行不计入
            if not stripped_line:
                continue

            # 块注释处理
            if '/*' in stripped_line:
                in_block_comment = True
                comment_lines += 1
                if '*/' in stripped_line:
                    in_block_comment = False
                continue

            if '*/' in stripped_line:
                in_block_comment = False
                comment_lines += 1
                continue

            if in_block_comment:
                comment_lines += 1
                continue

            # 单行注释
            if stripped_line.startswith('//') or stripped_line.startswith('/*'):
                comment_lines += 1
                continue

        # 计算覆盖率百分比
        coverage = (comment_lines / total_lines) * 100
        return round(coverage, 1)

    def analyze_error_handling(self, code: str) -> float:
        """分析错误处理"""
        lines = code.split('\n')
        total_lines = max(1, len(lines))

        error_handling_keywords = ['try', 'catch', 'finally', 'throw', 'throws']
        keyword_count = 0

        for line in lines:
            for keyword in error_handling_keywords:
                if keyword in line and not line.strip().startswith('//'):
                    keyword_count += 1

        # 计算错误处理密度
        density = (keyword_count / total_lines) * 1000  # 每千行代码中的关键字数量

        # 映射到0-100的评分
        max_density = 10  # 每千行10个关键字为理想状态
        score = min(100, (density / max_density) * 100)
        return round(score, 1)

    def analyze_naming_conventions(self, code: str, file_path: str) -> float:
        """分析命名规范"""
        score = 70.0  # 基础分

        # 检查类名是否符合PascalCase
        class_pattern = r'\b(class|interface|enum)\s+([A-Za-z0-9_]+)'
        class_matches = re.findall(class_pattern, code)
        for _, class_name in class_matches:
            if not class_name[0].isupper():
                score -= 5

        # 检查方法和变量是否符合camelCase
        method_pattern = r'\b(fun|function|void|int|String|boolean|float|double)\s+([A-Za-z0-9_]+)\s*\('
        method_matches = re.findall(method_pattern, code)
        for _, method_name in method_matches:
            if len(method_name) > 0 and method_name[0].isupper():
                score -= 3

        # 检查常量是否符合UPPER_SNAKE_CASE
        const_pattern = r'\b(static\s+final|val)\s+[A-Za-z]+\s+([A-Za-z0-9_]+)'
        const_matches = re.findall(const_pattern, code)
        for _, const_name in const_matches:
            if not const_name.isupper() or ' ' in const_name:
                score -= 4

        return round(max(0, min(100, score)), 1)

    def analyze_code_duplication(self, code: str) -> float:
        """分析代码重复度"""
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        total_lines = len(lines)

        if total_lines < 2:
            return 0.0  # 代码太少，无法检测重复

        # 检查连续的重复行
        duplicate_lines = 0
        prev_line = lines[0]

        for line in lines[1:]:
            if line == prev_line:
                duplicate_lines += 1
            prev_line = line

        # 计算重复百分比
        duplication = (duplicate_lines / total_lines) * 100
        return round(duplication, 1)

    def analyze_code_structure(self, code: str, file_path: str) -> float:
        """分析代码结构"""
        score = 60.0

        # 检查包声明（Java/Kotlin）
        if re.search(r'package\s+[a-z0-9.]+', code):
            score += 10

        # 检查导入语句组织
        import_lines = [line for line in code.split('\n') if line.strip().startswith('import')]
        if import_lines:
            # 检查是否有分组
            if len(import_lines) > 5 and self._check_import_grouping(import_lines):
                score += 10

        # 检查类定义位置（是否在文件开头附近）
        class_def_line = None
        for i, line in enumerate(code.split('\n')):
            if re.search(r'\bclass\s+[A-Z]', line.strip()) and not line.strip().startswith('//'):
                class_def_line = i
                break

        if class_def_line is not None and class_def_line < 30:  # 类定义在30行以内
            score += 10

        # 检查代码缩进一致性
        if self._check_indentation_consistency(code):
            score += 10

        return round(max(0, min(100, score)), 1)

    def _check_import_grouping(self, import_lines: List[str]) -> bool:
        """检查导入语句是否分组"""
        # 简单检查：标准库导入和自定义导入是否分开
        has_standard_import = any(line.strip().startswith('import java.') or
                                  line.strip().startswith('import kotlin.')
                                  for line in import_lines)
        has_custom_import = any(not (line.strip().startswith('import java.') or
                                     line.strip().startswith('import kotlin.'))
                                for line in import_lines)

        if has_standard_import and has_custom_import:
            # 检查是否有空白行分隔不同组
            for i in range(1, len(import_lines)):
                prev_is_standard = (import_lines[i-1].startswith('import java.') or
                                    import_lines[i-1].startswith('import kotlin.'))
                curr_is_standard = (import_lines[i].startswith('import java.') or
                                    import_lines[i].startswith('import kotlin.'))

                if prev_is_standard != curr_is_standard:
                    return True
        return False

    def _check_indentation_consistency(self, code: str) -> bool:
        """检查缩进一致性"""
        lines = [line for line in code.split('\n') if line.strip()]
        if len(lines) < 5:
            return True  # 代码太少，视为一致

        # 统计使用空格和制表符的行数
        space_lines = 0
        tab_lines = 0

        for line in lines:
            leading_spaces = len(line) - len(line.lstrip(' '))
            leading_tabs = len(line) - len(line.lstrip('\t'))

            if leading_spaces > 0:
                space_lines += 1
            if leading_tabs > 0:
                tab_lines += 1

        # 如果主要使用一种缩进方式，则视为一致
        return max(space_lines, tab_lines) / (space_lines + tab_lines) > 0.8

    def get_project_summary(self) -> Tuple[float, CodeMetrics]:
        """获取项目总体摘要"""
        if not self.results:
            return (0.0, CodeMetrics())

        total_score = sum(result.overall_score for result in self.results)
        avg_score = total_score / len(self.results)

        # 计算平均指标
        metrics = CodeMetrics()
        count = len(self.results)

        for result in self.results:
            metrics.cyclomatic_complexity += result.metrics.cyclomatic_complexity
            metrics.function_length += result.metrics.function_length
            metrics.comment_coverage += result.metrics.comment_coverage
            metrics.error_handling += result.metrics.error_handling
            metrics.naming_conventions += result.metrics.naming_conventions
            metrics.code_duplication += result.metrics.code_duplication
            metrics.code_structure += result.metrics.code_structure

        # 计算平均值
        metrics.cyclomatic_complexity /= count
        metrics.function_length /= count
        metrics.comment_coverage /= count
        metrics.error_handling /= count
        metrics.naming_conventions /= count
        metrics.code_duplication /= count
        metrics.code_structure /= count

        return (round(avg_score, 1), metrics)
