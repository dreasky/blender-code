# Blender建模协助代码库

[![Blender Version](https://img.shields.io/badge/Blender-4.5+-orange.svg)](https://blender.org)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

这个项目收录了一系列用于协助Blender建模的Python脚本和工具，旨在提高建模效率，简化复杂操作，并提供可复用的建模算法。

## 🛠️ 使用方法

1. 打开Blender
2. 切换到 "Scripting" 工作区
3. 在脚本编辑器中加载脚本文件
4. 点击 "Run Script" 按钮

## 📁 项目结构

```
blender-code/
├── README.md                   # 项目文档
├── .gitignore                  # Git忽略文件
└── simple_algo/               # 简单算法模块
    ├── __init__.py            # 模块初始化
    └── tree_generator.py      # 树生成器
```

## 🌳 功能模块

### 树生成器 (tree_generator.py)

| 参数                  | 范围       | 默认值   | 说明         |
|---------------------|----------|-------|------------|
| `max_depth`         | 1-8      | 4     | 树的最大递归深度   |
| `base_length`       | 0.1-10.0 | 3.0   | 树干基础长度     |
| `length_factor`     | 0.1-1.0  | 0.75  | 分支长度衰减系数   |
| `branch_angle`      | 5-90°    | 25°   | 基础分支角度     |
| `angle_variation`   | 0-45°    | 10°   | 角度变化范围     |
| `branches_per_node` | 1-5      | (2,3) | 每个节点的分支数范围 |

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 这个项目
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

## 📝 更新日志

### v1.0.0 (2025-11-01)

- ✨ 初始版本发布
- 🌳 添加高性能树生成器
- 📚 完善的文档和示例

## 🙏 致谢

- Blender 社区提供的优秀开发工具和API
- 所有为开源生态做出贡献的开发者们

## 📞 联系方式

如果你有任何问题或建议，欢迎通过以下方式联系：

- 📧 Email: [qik527127@gmail.com]

---

⭐ 如果这个项目对你有帮助，请给它一个星标！
