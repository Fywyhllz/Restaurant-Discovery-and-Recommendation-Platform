"""
数据库接口层（抽象契约）
========================
所有业务代码只依赖本文件中的 DatabaseInterface。
更换真实数据库时：
  1. 新建实现类（如 MySQLRepository）继承 DatabaseInterface
  2. 在 factory.py 中切换返回的实现
  3. 路由与服务层无需修改
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional


class DatabaseInterface(ABC):
    """统一数据库访问接口 —— 前后端业务通过此接口访问数据。"""

    # ---------- 生命周期 ----------
    @abstractmethod
    def init_schema(self) -> None:
        """初始化表结构。"""

    @abstractmethod
    def seed_if_empty(self) -> None:
        """空库时写入演示数据。"""

    @abstractmethod
    def close(self) -> None:
        """关闭连接。"""

    # ---------- User ----------
    @abstractmethod
    def create_user(self, username: str, email: str, pin_number: str) -> dict[str, Any]:
        ...

    @abstractmethod
    def get_user_by_email(self, email: str) -> Optional[dict[str, Any]]:
        ...

    @abstractmethod
    def get_user_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        ...

    @abstractmethod
    def user_has_history(self, user_id: str) -> bool:
        """是否已有收藏/评价/偏好（用于推荐分流）。"""

    # ---------- Cuisine ----------
    @abstractmethod
    def list_cuisines(self) -> list[dict[str, Any]]:
        ...

    # ---------- Restaurant ----------
    @abstractmethod
    def search_restaurants(
        self,
        keyword: str = "",
        cuisine_id: Optional[int] = None,
        district: str = "",
        price_level: str = "",
        restaurant_type: str = "",
        limit: int = 50,
        offset: int = 0,
        sort: str = "balanced",
        include_total: bool = False,
    ) -> list[dict[str, Any]] | dict[str, Any]:
        ...

    @abstractmethod
    def list_districts(self) -> list[str]:
        ...

    @abstractmethod
    def get_restaurant_detail(self, restaurant_id: str, user_id: Optional[int] = None) -> Optional[dict[str, Any]]:
        ...

    # ---------- Menu ----------
    @abstractmethod
    def get_menu_items(self, restaurant_id: str) -> list[dict[str, Any]]:
        ...

    # ---------- Review ----------
    @abstractmethod
    def list_reviews(self, restaurant_id: str) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def create_review(self, user_id: str, restaurant_id: str, rating: int, comment: str, spend_per_person=None, recommended_dishes: str = "") -> dict[str, Any]:
        ...

    # ---------- Favorite ----------
    @abstractmethod
    def list_favorites(self, user_id: str) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def add_favorite(self, user_id: str, restaurant_id: str) -> dict[str, Any]:
        ...

    @abstractmethod
    def remove_favorite(self, user_id: str, restaurant_id: str) -> bool:
        ...

    @abstractmethod
    def is_favorite(self, user_id: str, restaurant_id: str) -> bool:
        ...

    # ---------- Preference ----------
    @abstractmethod
    def get_preferences(self, user_id: str) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def set_preferences(self, user_id: str, cuisine_ids: list[int]) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def bump_preference_from_behavior(self, user_id: str, restaurant_id: str, delta: float = 0.2) -> None:
        """根据收藏/评价行为更新菜系偏好分。"""

    # ---------- Recommendation ----------
    @abstractmethod
    def get_recommendations(self, user_id: Optional[int] = None, limit: int = 12) -> list[dict[str, Any]]:
        """
        推荐策略（方案 1.1 步骤7）：
        偏好 + 收藏&评价 + 价格 + 热度（收藏数）综合打分。
        新用户 / 未登录：按热度推荐。
        """
        ...
