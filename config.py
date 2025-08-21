import configparser
from enum import Enum
from typing import Dict, List

# 多语言支持 - 目前支持英文和中文
LANGUAGES: Dict[str, Dict[str, str]] = {
    'en': {
        'title': 'Code Shit Mountain Analyzer',
        'score': 'Shit Mountain Index',
        'cyclomatic': 'Cyclomatic Complexity',
        'function_length': 'Function Length',
        'comment_coverage': 'Comment Coverage',
        'error_handling': 'Error Handling',
        'naming': 'Naming Conventions',
        'duplication': 'Code Duplication',
        'structure': 'Code Structure',
        'excellent': 'Excellent! Your code is a masterpiece!',
        'good': 'Good. Your code is decent, but could be better.',
        'average': 'Average. Your code is like a fast food - edible but not healthy.',
        'bad': 'Bad. Your code is starting to smell.',
        'horrible': 'Horrible! Your code is a crime against humanity.',
        'summary': 'Summary Report',
        'detailed': 'Detailed Analysis',
        'file_analysis': 'File Analysis',
        'score_explanation': 'Score Explanation',
        'issues_found': 'Issues Found',
        'no_issues': 'No major issues found. Congratulations... for now.',
        'duplication_warning': 'Duplicated code detected. Are you copy-pasting like a student?',
        'long_function': 'Function is longer than a novel. Did you forget what functions are for?',
        'complexity_warning': 'Cyclomatic complexity is through the roof. Are you writing a puzzle?',
        'comment_warning': 'Comments? What are those? Your future self will hate you.',
        'error_handling_warning': 'Error handling is as weak as wet paper. Good luck debugging!',
        'naming_warning': 'Naming is more confusing than a maze. Are you coding in hieroglyphs?',
        'structure_warning': 'Structure is more chaotic than a teenager\'s room. Clean up!',
    },
    'zh': {
        'title': '代码屎山分析器',
        'score': '屎山指数',
        'cyclomatic': '循环复杂度',
        'function_length': '函数长度',
        'comment_coverage': '注释覆盖率',
        'error_handling': '错误处理',
        'naming': '命名规范',
        'duplication': '代码重复度',
        'structure': '代码结构',
        'excellent': '优秀！你的代码简直是艺术品！',
        'good': '良好。你的代码还不错，但还有提升空间。',
        'average': '一般。你的代码就像快餐 - 能吃但不健康。',
        'bad': '糟糕。你的代码开始有味道了。',
        'horrible': '可怕！你的代码简直是对人类的犯罪。',
        'summary': '摘要报告',
        'detailed': '详细分析',
        'file_analysis': '文件分析',
        'score_explanation': '分数解释',
        'issues_found': '发现的问题',
        'no_issues': '未发现重大问题。恭喜...暂时的。',
        'duplication_warning': '检测到重复代码。你是像学生一样复制粘贴吗？',
        'long_function': '函数比小说还长。你忘了函数是用来干什么的吗？',
        'complexity_warning': '循环复杂度爆表。你是在写谜题吗？',
        'comment_warning': '注释？那是什么？你未来的自己会恨你的。',
        'error_handling_warning': '错误处理弱得像湿纸。祝你调试顺利！',
        'naming_warning': '命名比迷宫还令人困惑。你在用象形文字编程吗？',
        'structure_warning': '结构比青少年的房间还乱。整理一下！',
    }
}

class ReportMode(Enum):
    SUMMARY = "summary"
    DETAILED = "detailed"

class AppConfig:
    """应用配置管理类"""

    def __init__(self):
        # 默认配置参数
        self.config: Dict[str, float] = {
            'max_function_lines': 50,
            'max_cyclomatic_complexity': 10,
            'min_comment_coverage': 0.1,
            'duplication_threshold': 0.3,
        }

    def load_from_file(self, config_file: str) -> None:
        """从配置文件加载分析参数"""
        if config_file:
            config = configparser.ConfigParser()
            config.read(config_file)

            if 'thresholds' in config:
                for key, value in config['thresholds'].items():
                    if key in self.config:
                        self.config[key] = float(value)

    def get(self, key: str) -> float:
        """获取配置值"""
        return self.config.get(key, 0.0)
