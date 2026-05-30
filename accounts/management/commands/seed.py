from django.core.management.base import BaseCommand

from access.models import AccessRoleRule, BusinessElement
from accounts.models import Role, User
from accounts.security import hash_password


ROLE_NAMES = ['admin', 'manager', 'user', 'guest']

ELEMENT_NAMES = ['products', 'orders', 'access_rules']

# Матрица прав: role → element → флаги (только True-значения, остальное False по умолчанию)
RULES_MATRIX = {
    'admin': {
        'products':     dict(read_permission=True, read_all_permission=True, create_permission=True,
                             update_permission=True, update_all_permission=True,
                             delete_permission=True, delete_all_permission=True),
        'orders':       dict(read_permission=True, read_all_permission=True, create_permission=True,
                             update_permission=True, update_all_permission=True,
                             delete_permission=True, delete_all_permission=True),
        'access_rules': dict(read_permission=True, read_all_permission=True, create_permission=True,
                             update_permission=True, update_all_permission=True,
                             delete_permission=True, delete_all_permission=True),
    },
    'manager': {
        'products':     dict(read_all_permission=True, create_permission=True, update_all_permission=True),
        'orders':       dict(read_all_permission=True, update_all_permission=True),
        'access_rules': {},
    },
    'user': {
        'products':     dict(read_permission=True, create_permission=True,
                             update_permission=True, delete_permission=True),
        'orders':       dict(read_permission=True, create_permission=True),
        'access_rules': {},
    },
    'guest': {
        'products':     dict(read_permission=True),
        'orders':       {},
        'access_rules': {},
    },
}

TEST_USERS = [
    {'email': 'admin@test.com',   'role': 'admin',   'first_name': 'Алексей',  'last_name': 'Админов'},
    {'email': 'manager@test.com', 'role': 'manager', 'first_name': 'Михаил',   'last_name': 'Менеджеров'},
    {'email': 'user@test.com',    'role': 'user',    'first_name': 'Иван',     'last_name': 'Пользователев'},
    {'email': 'guest@test.com',   'role': 'guest',   'first_name': 'Гость',    'last_name': 'Гостев'},
]

ALL_PERMISSION_FIELDS = [
    'read_permission', 'read_all_permission', 'create_permission',
    'update_permission', 'update_all_permission',
    'delete_permission', 'delete_all_permission',
]


class Command(BaseCommand):
    help = 'Заполняет БД тестовыми ролями, правилами доступа и пользователями'

    def handle(self, *args, **kwargs):
        roles_created = 0
        elements_created = 0
        rules_created = 0
        users_created = 0

        # Роли
        roles = {}
        for name in ROLE_NAMES:
            role, created = Role.objects.get_or_create(name=name)
            roles[name] = role
            if created:
                roles_created += 1

        # Бизнес-элементы
        elements = {}
        for name in ELEMENT_NAMES:
            element, created = BusinessElement.objects.get_or_create(name=name)
            elements[name] = element
            if created:
                elements_created += 1

        # Правила доступа
        for role_name, element_rules in RULES_MATRIX.items():
            role = roles[role_name]
            for element_name, flags in element_rules.items():
                element = elements[element_name]
                defaults = {field: flags.get(field, False) for field in ALL_PERMISSION_FIELDS}
                _, created = AccessRoleRule.objects.get_or_create(
                    role=role,
                    element=element,
                    defaults=defaults,
                )
                if created:
                    rules_created += 1

        # Тестовые пользователи
        for data in TEST_USERS:
            _, created = User.objects.get_or_create(
                email=data['email'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'middle_name': '',
                    'password_hash': hash_password('pass12345'),
                    'role': roles[data['role']],
                    'is_active': True,
                },
            )
            if created:
                users_created += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nСидирование завершено:'
            f'\n  Ролей создано:    {roles_created} / {len(ROLE_NAMES)}'
            f'\n  Элементов создано: {elements_created} / {len(ELEMENT_NAMES)}'
            f'\n  Правил создано:   {rules_created} / {len(RULES_MATRIX) * len(ELEMENT_NAMES)}'
            f'\n  Юзеров создано:   {users_created} / {len(TEST_USERS)}'
        ))
