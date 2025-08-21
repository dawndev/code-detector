from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class CodeMetrics:
    """存储代码质量指标"""
    cyclomatic_complexity: float = 0.0
    function_length: float = 0.0
    comment_coverage: float = 0.0
    error_handling: float = 0.0
    naming_conventions: float = 0.0
    code_duplication: float = 0.0
    code_structure: float = 0.0

    def calculate_overall_score(self) -> float:
        """计算总体屎山指数（0-100，越高越好）"""
        # 代码重复度是反向指标，需要反转
        reversed_duplication = 100 - self.code_duplication

        # 各指标权重，可根据实际情况调整
        weights = {
            'cyclomatic_complexity': 0.2,
            'function_length': 0.15,
            'comment_coverage': 0.1,
            'error_handling': 0.15,
            'naming_conventions': 0.1,
            'code_duplication': 0.15,  # 使用反转后的值
            'code_structure': 0.15
        }

        total = (
                self.cyclomatic_complexity * weights['cyclomatic_complexity'] +
                self.function_length * weights['function_length'] +
                self.comment_coverage * weights['comment_coverage'] +
                self.error_handling * weights['error_handling'] +
                self.naming_conventions * weights['naming_conventions'] +
                reversed_duplication * weights['code_duplication'] +
                self.code_structure * weights['code_structure']
        )

        return round(total, 1)

@dataclass
class AnalysisResult:
    """存储单个文件的分析结果"""
    filename: str
    metrics: CodeMetrics
    issues: List[str]
    overall_score: float = 0.0

    def __post_init__(self):
        self.overall_score = self.metrics.calculate_overall_score()
    