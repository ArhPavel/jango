from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Создаёт группы пользователей и назначает им права доступа'

    def handle(self, *args, **options):
        # 1. Группа «Модератор продуктов»
        moderator_group, _ = Group.objects.get_or_create(name='Модератор продуктов')
        can_unpublish = Permission.objects.get(codename='can_unpublish_product', content_type__app_label='catalog')
        delete_product = Permission.objects.get(codename='delete_product', content_type__app_label='catalog')
        moderator_group.permissions.set([can_unpublish, delete_product])
        self.stdout.write(self.style.SUCCESS('Группа "Модератор продуктов" успешно настроена.'))

        # 2. Группа «Контент-менеджер» (Дополнительное задание)
        content_group, _ = Group.objects.get_or_create(name='Контент-менеджер')
        blog_permissions = Permission.objects.filter(
            content_type__app_label='blog',
            codename__in=['add_blogpost', 'change_blogpost', 'delete_blogpost', 'view_blogpost']
        )
        content_group.permissions.set(blog_permissions)
        self.stdout.write(self.style.SUCCESS('Группа "Контент-менеджер" успешно настроена.'))
