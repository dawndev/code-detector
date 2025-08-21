## 代码屎山分析器：揭露你的代码有多烂
- 幽默风格的评估：用毫不留情的幽默语言评价代码质量，让开发者在笑声中认识到代码问题
- 七大维度评估：从循环复杂度、函数长度、注释覆盖率等七个维度全面分析
- 屎山指数评分：0-100 分的评分系统，直观展示代码质量
- 多语言支持：目前支持英文和中文报告
- 灵活的报告模式：支持摘要模式和详细模式
- 多种输出格式：彩色终端报告和 Markdown 格式报告


### 使用方法

```bash
# 基本使用（摘要模式）
python main.py /path/to/your/project

# 详细模式
python main.py /path/to/your/project --mode detailed

# 生成中文报告
python main.py /path/to/your/project --lang zh

# 生成Markdown报告
python main.py /path/to/your/project --output report.md

# 使用配置文件
python main.py /path/to/your/project --config config.ini
```

### 配置参数说明

- [thresholds] 部分
  - max_function_lines：函数长度评分的基准值，函数平均行数超过此值将降低评分
  - max_cyclomatic_complexity：循环复杂度的基准值，超过此值将降低评分
  - min_comment_coverage：最低注释覆盖率要求（0.08 表示 8%）
  - duplication_threshold：代码重复度警告阈值，超过此值将触发重复代码警告

- [analysis] 部分
  - strict_mode：是否启用严格模式（true/false），严格模式下评分标准更严格
  - ignore_patterns：指定需要忽略的文件或目录，支持通配符，多个模式用逗号分隔

### 配置文件示例

```ini
[thresholds]
max_function_lines = 60
max_cyclomatic_complexity = 12
min_comment_coverage = 0.08
duplication_threshold = 0.25
```

### 代码结构说明

1. config.py - 配置管理模块
   - 多语言支持字典
   - 报告模式枚举
   - 配置管理类，负责加载和管理配置参数
2. models.py - 数据模型模块
    - CodeMetrics: 存储代码质量的各项指标
   - AnalysisResult: 存储单个文件的分析结果
3. analyzer.py - 核心分析模块
    - 实现项目和文件的分析逻辑
    - 包含七大维度的具体分析方法
    - 提供项目汇总统计功能
4. reporter.py - 报告生成模块
    - 终端彩色报告生成
   - Markdown 报告生成
   - 分数颜色和描述映射
5. main.py - 程序入口模块
    - 命令行参数解析
   - 程序流程控制
   - 各模块的初始化和协调