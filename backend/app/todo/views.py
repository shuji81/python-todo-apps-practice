"""
View 層 — HTTP リクエスト/レスポンスの処理。
入力検証は Serializer に委譲し、ビジネスロジックは Service に委譲する。
"""

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import TodoSerializer
from .services import TodoService


class TodoListView(APIView):
    """
    GET  /api/todos/   — TODO 一覧取得
    POST /api/todos/   — TODO 新規作成
    """

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.service = TodoService()

    def get(self, request: Request) -> Response:
        todos = self.service.get_todo_list()
        serializer = TodoSerializer(todos, many=True)
        return Response(serializer.data)

    def post(self, request: Request) -> Response:
        serializer = TodoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        todo = self.service.create_todo(**serializer.validated_data)
        return Response(TodoSerializer(todo).data, status=status.HTTP_201_CREATED)


class TodoDetailView(APIView):
    """
    GET    /api/todos/<id>/  — TODO 詳細取得
    PATCH  /api/todos/<id>/  — TODO 部分更新
    DELETE /api/todos/<id>/  — TODO 削除
    """

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.service = TodoService()

    def get(self, request: Request, todo_id: int) -> Response:
        todo = self.service.get_todo(todo_id)
        if todo is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(TodoSerializer(todo).data)

    def patch(self, request: Request, todo_id: int) -> Response:
        serializer = TodoSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        todo = self.service.update_todo(todo_id, **serializer.validated_data)
        if todo is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(TodoSerializer(todo).data)

    def delete(self, request: Request, todo_id: int) -> Response:
        deleted = self.service.delete_todo(todo_id)
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
