from rest_framework import serializers

from .models import Todo


class TodoSerializer(serializers.ModelSerializer):
    """
    TODO の入出力 DTO。
    Controller 層で入力バリデーションと出力整形に使用する。
    """

    class Meta:
        model = Todo
        fields = ['id', 'title', 'description', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
