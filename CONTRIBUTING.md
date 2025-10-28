# 贡献指南 | Contributing Guide

感谢您对本项目的关注！我们欢迎各种形式的贡献。

Thank you for your interest in contributing! We welcome all forms of contributions.

## 📋 目录 | Table of Contents

- [行为准则](#行为准则--code-of-conduct)
- [如何贡献](#如何贡献--how-to-contribute)
- [开发环境设置](#开发环境设置--development-setup)
- [代码规范](#代码规范--code-standards)
- [提交流程](#提交流程--submission-process)
- [分支策略](#分支策略--branching-strategy)

## 行为准则 | Code of Conduct

### 我们的承诺
- 尊重所有贡献者
- 接受建设性批评
- 专注于对社区最有利的事情
- 展现同理心和善意

### 不可接受的行为
- 使用性暗示的语言或图像
- 人身攻击或侮辱性评论
- 公开或私下骚扰
- 未经许可发布他人私人信息

## 如何贡献 | How to Contribute

### 报告Bug | Report Bugs

发现Bug？请通过 GitHub Issues 报告，并包含：

1. **清晰的标题**：简明描述问题
2. **复现步骤**：详细的操作步骤
3. **预期行为**：您期望发生什么
4. **实际行为**：实际发生了什么
5. **环境信息**：
   - Python 版本
   - 操作系统
   - 相关依赖版本
6. **截图/日志**（如适用）

**Bug报告模板：**
```markdown
## Bug 描述
简要描述bug

## 复现步骤
1. 进入 '...'
2. 点击 '....'
3. 滚动到 '....'
4. 看到错误

## 预期行为
清晰简明地描述您期望发生的事情

## 截图
如适用，添加截图

## 环境
- OS: [例如 Ubuntu 22.04]
- Python: [例如 3.11.5]
- 浏览器: [例如 Chrome 120]

## 附加信息
添加任何其他相关信息
```

### 提出新功能 | Suggest Features

通过 GitHub Issues 提出功能请求：

1. **使用清晰的标题**
2. **详细描述**：说明功能如何工作
3. **使用场景**：为什么需要这个功能
4. **替代方案**：是否考虑过其他方法
5. **优先级**：低/中/高

### 提交代码 | Submit Code

1. **Fork 仓库**
2. **创建分支** (`git checkout -b feature/AmazingFeature`)
3. **编写代码**
4. **添加测试**
5. **提交更改** (`git commit -m 'Add some AmazingFeature'`)
6. **推送到分支** (`git push origin feature/AmazingFeature`)
7. **创建 Pull Request**

## 开发环境设置 | Development Setup

### 本地开发环境

```bash
# 1. 克隆仓库
git clone https://github.com/your-org/crypto-trading-system.git
cd crypto-trading-system

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装开发依赖
pip install -r requirements-dev.txt

# 5. 设置 pre-commit hooks
pre-commit install

# 6. 运行测试
pytest tests/

# 7. 启动应用
streamlit run app.py --server.port 5000
```

### 环境变量配置

创建 `.env` 文件（不要提交到Git）：

```bash
# 交易所API（可选，用于测试）
BINANCE_API_KEY=your_testnet_key
BINANCE_SECRET=your_testnet_secret

# 链上数据（可选）
GLASSNODE_API_KEY=your_key

# Telegram（可选）
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
```

## 代码规范 | Code Standards

### Python 代码风格

我们遵循 [PEP 8](https://pep8.org/) 规范，使用以下工具强制执行：

- **Black**: 代码格式化
- **isort**: 导入排序
- **flake8**: 代码检查
- **mypy**: 类型检查

```bash
# 自动格式化
black modules/ app.py

# 排序导入
isort modules/ app.py

# 检查代码
flake8 modules/ app.py

# 类型检查
mypy modules/
```

### 代码风格规则

```python
# ✅ 好的示例
def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0) -> float:
    """
    计算夏普比率
    
    Args:
        returns: 收益率序列
        risk_free_rate: 无风险利率
    
    Returns:
        夏普比率
    """
    excess_returns = returns - risk_free_rate
    return excess_returns.mean() / excess_returns.std()


# ❌ 不好的示例
def calc_sharpe(r, rf=0):  # 命名不清晰，缺少类型注解和文档
    return (r-rf).mean()/(r-rf).std()
```

### 文档字符串

使用 Google 风格的文档字符串：

```python
def backtest_strategy(df: pd.DataFrame, strategy: str, 
                     initial_capital: float = 10000) -> Dict[str, float]:
    """
    对策略进行回测
    
    Args:
        df: 包含OHLCV数据和技术指标的DataFrame
        strategy: 策略名称 ('volume_breakout', 'mean_reversion', 'trend_following')
        initial_capital: 初始资金
    
    Returns:
        包含回测指标的字典:
        - total_return: 总收益率
        - sharpe_ratio: 夏普比率
        - max_drawdown: 最大回撤
        - win_rate: 胜率
    
    Raises:
        ValueError: 如果strategy不在支持的策略列表中
    
    Example:
        >>> df = fetch_ohlcv('binance', 'BTC/USDT', '1h')
        >>> results = backtest_strategy(df, 'volume_breakout')
        >>> print(f"Sharpe: {results['sharpe_ratio']:.2f}")
    """
    pass
```

### 测试要求

所有新功能必须包含测试：

```python
# tests/test_strategies.py
import pytest
from modules.strategies import VolumeBreakoutStrategy

def test_volume_breakout_signals():
    """测试成交量突破策略信号生成"""
    strategy = VolumeBreakoutStrategy(volume_threshold=1.5)
    
    # 创建测试数据
    test_data = create_mock_ohlcv_data()
    
    # 生成信号
    signals = strategy.generate_signals(test_data)
    
    # 断言
    assert len(signals) == len(test_data)
    assert signals.isin([0, 1, -1]).all()
    assert (signals == 1).sum() > 0  # 至少有一个买入信号

@pytest.fixture
def sample_backtest_data():
    """提供回测样本数据"""
    # ... 返回测试数据
```

运行测试：

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_strategies.py

# 查看覆盖率
pytest --cov=modules tests/

# 生成覆盖率报告
pytest --cov=modules --cov-report=html tests/
```

## 提交流程 | Submission Process

### Commit 消息规范

使用语义化提交消息（Conventional Commits）：

```bash
<type>(<scope>): <subject>

<body>

<footer>
```

**类型（type）：**
- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构（既不是新功能也不是bug修复）
- `perf`: 性能优化
- `test`: 添加测试
- `chore`: 构建过程或辅助工具变动

**示例：**

```bash
feat(backtesting): add Monte Carlo simulation for risk analysis

- Implement Monte Carlo path generation
- Add confidence interval calculation
- Integrate with existing backtest engine

Closes #123
```

```bash
fix(data_fetcher): handle API rate limit errors properly

Previously the system would crash when hitting rate limits.
Now it implements exponential backoff retry logic.

Fixes #456
```

### Pull Request 流程

1. **确保代码通过所有检查**
   ```bash
   black modules/ app.py
   isort modules/ app.py
   flake8 modules/ app.py
   pytest tests/
   ```

2. **更新文档**（如适用）
   - README.md
   - replit.md
   - API文档

3. **填写PR模板**

```markdown
## 变更描述
简要描述本次PR的目的

## 变更类型
- [ ] Bug修复
- [ ] 新功能
- [ ] 重大变更（breaking change）
- [ ] 文档更新

## 测试
描述您如何测试这些变更

## 检查清单
- [ ] 代码通过 black/isort 格式化
- [ ] 通过 flake8 检查
- [ ] 添加了必要的测试
- [ ] 所有测试通过
- [ ] 更新了文档
- [ ] Commit消息遵循规范

## 截图/演示
如适用，添加截图或GIF

## 相关Issue
Closes #(issue)
```

4. **等待审查**
   - 至少需要1位维护者批准
   - 解决所有审查意见
   - 确保CI/CD通过

5. **合并**
   - 维护者会将PR合并到主分支
   - PR会被squash合并，保持提交历史整洁

## 分支策略 | Branching Strategy

```
main        ← 生产环境代码，受保护
  ↑
  └─ dev    ← 开发主分支
      ↑
      ├─ feature/user-auth      ← 功能分支
      ├─ feature/ml-strategy    ← 功能分支
      ├─ bugfix/api-timeout     ← Bug修复分支
      └─ hotfix/critical-bug    ← 紧急修复分支
```

### 分支命名规范

- `feature/<feature-name>`: 新功能
- `bugfix/<bug-description>`: Bug修复
- `hotfix/<critical-bug>`: 紧急修复
- `refactor/<module-name>`: 重构
- `docs/<doc-update>`: 文档更新

## 代码审查清单 | Code Review Checklist

### 审查者检查项

- [ ] 代码符合项目风格指南
- [ ] 有充分的测试覆盖
- [ ] 文档已更新
- [ ] 没有安全漏洞（如硬编码密钥）
- [ ] 性能影响可接受
- [ ] 边界情况已考虑
- [ ] 错误处理适当
- [ ] 日志记录充分
- [ ] 向后兼容（如适用）

### 常见问题

**Q: 我的PR被拒绝了，怎么办？**
A: 查看审查意见，修改代码后更新PR。不要气馁，这是正常流程！

**Q: 需要多长时间获得审查？**
A: 我们力争在48小时内给予初步反馈。

**Q: 我可以同时提交多个PR吗？**
A: 可以，但建议专注于一个PR直到被合并。

**Q: 发现安全漏洞怎么办？**
A: 请**不要**公开issue，直接发送邮件给维护者。

## 发布流程 | Release Process

1. 从 `dev` 创建 `release/vX.Y.Z` 分支
2. 更新版本号和CHANGELOG
3. 运行完整测试套件
4. 合并到 `main` 和 `dev`
5. 在 `main` 上创建 Git tag
6. 发布 GitHub Release

## 获取帮助 | Getting Help

- 💬 [GitHub Discussions](https://github.com/your-org/crypto-trading-system/discussions)
- 📧 Email: dev@yourproject.com
- 💡 [Stack Overflow](https://stackoverflow.com/questions/tagged/crypto-trading)

## 致谢 | Acknowledgments

感谢所有贡献者！您的努力让这个项目变得更好。

---

**再次感谢您的贡献！🎉**
