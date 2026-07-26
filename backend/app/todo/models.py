from django.db import models


class Todo(models.Model):
    """TODOモデル"""

    class Status(models.TextChoices):
        OPEN = 'open', '未着手'
        PROGRESS = 'progress', '進行中'
        PENDING = 'pending', '保留中'
        REVIEW = 'review', 'レビュー中'
        DONE = 'done', '完了'

    title = models.CharField(max_length=255, verbose_name='タイトル')
    description = models.TextField(blank=True, verbose_name='説明')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        verbose_name='ステータス',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    class Meta:
        db_table = 'todos'
        ordering = ['-created_at']
        verbose_name = 'TODO'
        verbose_name_plural = 'TODOs'

    def __str__(self) -> str:
        return self.title
