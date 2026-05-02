from typing import List, Dict
from database import DatabaseOperations, Note


SAMPLE_NOTES: List[Dict] = [
    {
        'title': '欢迎使用本地知识库',
        'content': '''# 欢迎使用本地知识库！

这是一款轻量级的本地知识管理软件，类似于 Obsidian 和 Notion。

## 主要功能

### 📝 Markdown 编辑
- 支持完整的 Markdown 语法
- 实时预览功能
- 分割视图模式

### 🔗 双向链接
使用 `[[笔记标题]]` 格式可以链接到其他笔记。

例如：
- [[如何使用双向链接]]
- [[Markdown 语法指南]]

### 🏷️ 标签管理
- 为笔记添加标签进行分类
- 通过标签快速筛选笔记

### ⭐ 收藏功能
- 将重要的笔记添加到收藏
- 快速访问常用内容

## 提示

1. 点击左侧的「新建笔记」按钮创建新笔记
2. 使用顶部的搜索框搜索笔记
3. 在编辑框中使用 `[[标题]]` 创建链接

祝你使用愉快！''',
        'tags': ['入门', '帮助'],
        'is_favorite': True
    },
    {
        'title': 'Markdown 语法指南',
        'content': '''# Markdown 语法指南

## 标题

```markdown
# 一级标题
## 二级标题
### 三级标题
#### 四级标题
```

## 文本样式

**粗体文本**
*斜体文本*
~~删除线~~
`行内代码`

## 列表

### 无序列表
- 项目一
- 项目二
- 项目三

### 有序列表
1. 第一项
2. 第二项
3. 第三项

### 任务列表
- [x] 已完成任务
- [ ] 未完成任务

## 链接和图片

[链接文字](https://example.com)
![图片描述](图片链接)

## 引用

> 这是一段引用文本
> 可以包含多行

## 代码块

```python
def hello_world():
    print("Hello, World!")
    return True
```

## 表格

| 功能 | 描述 | 状态 |
|------|------|------|
| 编辑 | Markdown编辑 | ✅ |
| 预览 | 实时预览 | ✅ |
| 链接 | 双向链接 | ✅ |

## 分割线

---

## 双向链接示例

这篇笔记被 [[欢迎使用本地知识库]] 引用。

同时也可以链接到 [[如何使用双向链接]]。''',
        'tags': ['教程', 'Markdown'],
        'is_favorite': False
    },
    {
        'title': '如何使用双向链接',
        'content': '''# 如何使用双向链接

## 什么是双向链接？

双向链接是指笔记之间可以相互引用的链接方式。

**传统链接：** 单向链接，只能从 A 到 B
**双向链接：** 建立连接后，双方都能看到关联

## 如何创建双向链接？

使用 `[[笔记标题]]` 格式即可创建链接。

例如：
```markdown
详见 [[Markdown 语法指南]] 了解更多
```

## 工作原理

1. **创建链接时**：系统会自动识别 `[[...]]` 格式
2. **解析关联**：右侧面板会显示当前笔记的出站链接
3. **反向查询**：也会显示哪些笔记引用了当前笔记

## 右侧面板说明

在右侧「链接关系」区域：

### → 出站链接
显示当前笔记中引用了哪些其他笔记。
- **绿色** ✓：目标笔记已存在
- **红色** ✗：目标笔记尚未创建（点击可创建）

### ← 入站链接
显示哪些笔记引用了当前笔记。

## 相关笔记

- [[欢迎使用本地知识库]]
- [[Markdown 语法指南]]
- [[Python 编程笔记]]''',
        'tags': ['教程', '链接'],
        'is_favorite': False
    },
    {
        'title': 'Python 编程笔记',
        'content': '''# Python 编程笔记

## 数据类型

### 基本类型

```python
# 整数
x = 42

# 浮点数
y = 3.14159

# 字符串
name = "Python"

# 布尔值
is_valid = True
```

### 列表和字典

```python
# 列表
fruits = ['apple', 'banana', 'cherry']
fruits.append('date')

# 字典
person = {
    'name': 'John',
    'age': 30,
    'city': 'Beijing'
}
```

## 函数

```python
def greet(name: str, greeting: str = 'Hello') -> str:
    """生成问候语"""
    return f'{greeting}, {name}!'

# 使用示例
print(greet('Alice'))
print(greet('Bob', 'Hi'))
```

## 列表推导式

```python
# 普通方式
squares = []
for i in range(10):
    squares.append(i ** 2)

# 列表推导式
squares = [i ** 2 for i in range(10)]

# 带条件的列表推导式
even_squares = [i ** 2 for i in range(10) if i % 2 == 0]
```

## 相关笔记

- [[如何使用双向链接]]
- [[项目实践记录]]''',
        'tags': ['编程', 'Python'],
        'is_favorite': True
    },
    {
        'title': '项目实践记录',
        'content': '''# 项目实践记录

## 项目概述

这是一个本地知识库项目的开发笔记。

## 技术栈

- **语言**: Python 3.8+
- **GUI框架**: PyQt5
- **数据存储**: SQLite
- **Markdown解析**: markdown 库

## 项目结构

```
knowledge_base/
├── database/          # 数据库模块
│   ├── __init__.py
│   ├── connection.py  # 数据库连接
│   ├── models.py      # 数据模型
│   └── operations.py  # CRUD操作
├── core/              # 核心逻辑
│   ├── __init__.py
│   ├── note_service.py
│   ├── link_service.py
│   └── markdown_parser.py
├── ui/                # 界面模块
│   ├── __init__.py
│   ├── main_window.py
│   ├── left_panel.py
│   ├── center_panel.py
│   ├── right_panel.py
│   └── styles.py
├── main.py            # 程序入口
├── config.py          # 配置文件
└── requirements.txt
```

## 功能模块

### 1. 数据库模块
- SQLite 数据库
- 笔记、标签、链接表
- 单例连接模式

### 2. 核心逻辑
- 笔记服务（CRUD）
- 链接服务（双向链接）
- Markdown 解析

### 3. GUI界面
- 左侧：笔记列表、标签、收藏
- 中间：Markdown 编辑预览
- 右侧：笔记信息、链接关系

## 相关链接

- [[Python 编程笔记]]
- [[如何使用双向链接]]''',
        'tags': ['项目', '开发'],
        'is_favorite': False
    }
]


def create_sample_data(db_ops: DatabaseOperations, overwrite: bool = False):
    existing_notes = db_ops.get_all_notes()
    if existing_notes and not overwrite:
        return False
    
    for sample in SAMPLE_NOTES:
        existing = db_ops.get_note_by_title(sample['title'])
        if existing:
            if overwrite:
                db_ops.delete_note(existing.id)
            else:
                continue
        
        note = db_ops.create_note(sample['title'], sample['content'])
        
        if sample.get('is_favorite'):
            note.is_favorite = True
            db_ops.update_note(note)
        
        for tag_name in sample.get('tags', []):
            db_ops.add_tag_to_note(note.id, tag_name)
    
    return True
