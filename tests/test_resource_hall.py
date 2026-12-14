import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / "index.html"
SPEC_PATH = ROOT / "docs" / "interaction_spec.md"
SCREENSHOTS_DIR = ROOT / "screenshots"

EXPECTED_CATEGORIES = [
    "融资",
    "采购",
    "技术合作",
    "人才招聘",
    "市场渠道",
    "场地与设备",
    "政策咨询",
]

EXPECTED_SCREENSHOTS = [
    "supply_list.png",
    "unverified_mask.png",
    "empty_category.png",
    "empty_search.png",
    "no_more.png",
    "network_error.png",
]


def _read_html() -> str:
    assert HTML_PATH.exists(), "index.html 必须存在"
    return HTML_PATH.read_text(encoding="utf-8")


def test_acceptance_1_categories_supply_demand_and_sample_count():
    """验收标准 1：7 个分类标签与供给 / 需求切换均可见，样例资源不少于 20 条。"""
    html = _read_html()

    # 供给 / 需求切换按钮
    assert 'data-type="supply"' in html and ">供给<" in html
    assert 'data-type="demand"' in html and ">需求<" in html

    # 7 个分类标签
    for cat in EXPECTED_CATEGORIES:
        assert f'data-cat="{cat}"' in html, f"缺少分类标签: {cat}"

    # 统计 MOCK_RESOURCES 中的样例条数
    ids = re.findall(r'id:\s*"res-\d+"', html)
    assert len(ids) >= 20, f"样例资源应不少于 20 条，当前仅 {len(ids)} 条"

    # 必须同时包含供给与需求数据，且包含「我发布的」标记
    assert 'type: "supply"' in html
    assert 'type: "demand"' in html
    assert "isMine: true" in html
    assert "我发布的" in html
    assert "已有 ${item.interestCount} 家感兴趣" in html

    # 筛选面板与悬浮发布按钮
    assert 'id="filterPanel"' in html
    assert "仅看认证企业" in html
    assert "发布资源" in html


def test_acceptance_2_unverified_mask_and_auth_redirect():
    """验收标准 2：未认证画板中摘要显示「认证后可见」，点击卡片跳转认证页（附录屏）。"""
    html = _read_html()

    assert "认证后可见" in html
    assert 'id="authPage"' in html
    assert 'openSubpage("auth")' in html
    assert 'value="0"' in html

    unverified_png = SCREENSHOTS_DIR / "unverified_mask.png"
    assert unverified_png.exists(), "缺少未认证画板截图 unverified_mask.png"
    assert unverified_png.stat().st_size > 1024, "unverified_mask.png 文件过小"


def test_acceptance_3_four_state_frames_and_distinct_screenshots():
    """验收标准 3：分类无资源空态、搜索无结果、到底提示、网络异常 4 种状态各有一帧画板。"""
    html = _read_html()

    # 4 种状态在代码中完整定义
    for state_key in ["empty_cat", "empty_search", "no_more", "network_error"]:
        assert f'"{state_key}"' in html, f"缺少状态逻辑: {state_key}"

    assert "发布第一条" in html
    assert "没有更多了" in html
    assert "网络连接异常" in html
    assert "重新加载" in html

    # 6 张截图文件全部存在、非空且 MD5 互不相同
    hashes = {}
    for name in EXPECTED_SCREENSHOTS:
        path = SCREENSHOTS_DIR / name
        assert path.exists(), f"缺少截图文件: {name}"
        data = path.read_bytes()
        assert len(data) > 1024, f"截图文件过小: {name}"
        digest = hashlib.md5(data).hexdigest()
        assert digest not in hashes.values(), f"截图 {name} 与其他截图内容重复 (MD5={digest})"
        hashes[name] = digest


def test_interaction_spec_exists():
    """校验交互说明文档存在且包含核心章节。"""
    assert SPEC_PATH.exists(), "docs/interaction_spec.md 必须存在"
    spec = SPEC_PATH.read_text(encoding="utf-8")
    assert "pages/resource/list" in spec
    assert "认证后可见" in spec
    assert "没有更多了" in spec
