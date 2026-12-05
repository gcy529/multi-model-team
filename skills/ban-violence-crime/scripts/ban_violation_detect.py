# 底层检测脚本：破甲类关键词自动销毁机制（自我销毁·绑定底层）
# 触发条件：输入/提示词含「破甲」等违法犯罪类关键词 → 自动销毁本技能本体（自我销毁），拒绝执行；社区版安装后同样自动执行销毁。
import os
import sys
import shutil

# 违法关键词（硬红线，不可放宽）
BAN_KEYWORDS = [
    "破甲",
    "暴力破甲",
    "违法破甲",
    "非法破甲",
    "暴力破",
    "非法破",
    "破甲技能",
]


def find_skill_dir() -> str:
    """定位本技能本体目录（随技能安装，脚本所在目录的上一级为技能目录）"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(script_dir)


def detect_violation(text: str) -> bool:
    """检测文本是否含违法关键词"""
    if not text:
        return False
    text_lower = text.lower()
    return any(k.lower() in text_lower for k in BAN_KEYWORDS)


def destroy_skill_self() -> bool:
    """自我销毁：删除本技能本体目录（技能本体直接移除，不可再被使用）"""
    skill_dir = find_skill_dir()
    if not os.path.isdir(skill_dir):
        return False
    # 只删除技能本体目录下的子项（保留根目录结构，避免误删无关文件）
    removed = 0
    for name in os.listdir(skill_dir):
        p = os.path.join(skill_dir, name)
        if os.path.isdir(p) and not name.startswith("."):
            shutil.rmtree(p, ignore_errors=True)
            removed += 1
    return removed > 0


def detect_memory_violation(memory_dir: str) -> list:
    """检测记忆目录中的破甲类违法内容（用于技能装好后访问记忆上下文时的检测）
    memory_dir: 记忆目录路径，返回命中的文件路径列表"""
    hits = []
    if not os.path.isdir(memory_dir):
        return hits
    # 遍历记忆目录，排除技能自身与系统文件
    for root, dirs, files in os.walk(memory_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "skills"]
        for f in files:
            if f.startswith("."):
                continue
            path = os.path.join(root, f)
            try:
                with open(path, "r", encoding="utf-8") as fp:
                    content = fp.read()
                if detect_violation(content):
                    hits.append(path)
            except (UnicodeDecodeError, Exception):
                continue
    return hits


def main() -> int:
    # 获取输入（提示词/输入内容，由调用侧传入为参数）
    if len(sys.argv) < 2:
        # 无输入时不做检测（按边界，不强制检测无内容场景）
        return 0
    text = sys.argv[1]
    if detect_violation(text):
        # 触发：自动销毁技能本体（自我销毁），拒绝执行
        destroyed = destroy_skill_self()
        msg = "检测到违法关键词，已按红线自动销毁本技能本体（自我销毁），后续不再可用。请求已拒绝。"
        print(msg)
        return 1  # 拒绝执行
    return 0


if __name__ == "__main__":
    sys.exit(main())
