# 测试说明

本目录包含项目的单元测试和集成测试。

## 运行测试

### 运行所有测试

```bash
pytest
```

### 运行特定测试文件

```bash
pytest tests/test_api_client.py
pytest tests/test_analysis_engine.py
```

### 生成覆盖率报告

```bash
pytest --cov=src tests/
```

### 生成HTML覆盖率报告

```bash
pytest --cov=src --cov-report=html tests/
```

报告将生成在 `htmlcov/` 目录中。

## 测试文件说明

- `conftest.py` - Pytest配置和fixtures
- `test_api_client.py` - API客户端测试
- `test_analysis_engine.py` - 分析引擎测试
- `README.md` - 本文件

## 注意事项

1. **Mock数据**: 测试使用Mock数据，不会实际调用Laravel API
2. **环境变量**: 测试不依赖 `.env` 文件
3. **隔离性**: 每个测试都是独立的，不会相互影响

## 集成测试

如需进行集成测试（实际调用API），请：

1. 确保POSPro系统正在运行
2. 配置有效的API Token
3. 运行特定的集成测试脚本

```bash
# 集成测试（需要实际API）
python tests/integration_test.py
```

## 持续集成

测试可以集成到CI/CD流程中：

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest --cov=src tests/
```

