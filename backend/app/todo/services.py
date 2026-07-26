"""
Service 層 — ビジネスロジック。
HTTP (request/Response) には依存せず、Django ORM を直接使って DB を操作する。
MTV の V (View) から呼び出され、複雑なビジネスロジックを View から分離する役割を持つ。
"""

from typing import Optional

from .models import Todo


class TodoService:
    """Todo に関するビジネスロジックを提供するサービス"""

    def get_todo_list(self) -> list[Todo]:
        return list(Todo.objects.all())

    def get_todo(self, todo_id: int) -> Optional[Todo]:
        try:
            return Todo.objects.get(id=todo_id)
        except Todo.DoesNotExist:
            return None

    def create_todo(
        self,
        title: str,
        description: str = '',
        status: str = Todo.Status.OPEN,
    ) -> Todo:
        return Todo.objects.create(
            title=title,
            description=description,
            status=status,
        )

    def update_todo(self, todo_id: int, **fields: object) -> Optional[Todo]:
        try:
            todo = Todo.objects.get(id=todo_id)
        except Todo.DoesNotExist:
            return None
        for key, value in fields.items():
            setattr(todo, key, value)
        todo.save()
        return todo

    def delete_todo(self, todo_id: int) -> bool:
        """削除成功時は True、対象が存在しない場合は False を返す。"""
        deleted_count, _ = Todo.objects.filter(id=todo_id).delete()
        return deleted_count > 0
