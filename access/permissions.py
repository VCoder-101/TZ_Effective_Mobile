from access.models import AccessRoleRule, BusinessElement


# action → (базовое поле, поле _all)
PERMISSION_FIELDS = {
    'read':   ('read_permission',   'read_all_permission'),
    'update': ('update_permission', 'update_all_permission'),
    'delete': ('delete_permission', 'delete_all_permission'),
}


def check_permission(user, element_name: str, action: str, owner_id=None) -> bool:
    """
    Проверяет, может ли пользователь выполнить действие над бизнес-элементом.

    Логика own vs all:
    - *_all_permission = True  → пользователь может действовать над ЛЮБЫМИ объектами.
    - *_permission = True      → пользователь может действовать только над СВОИМИ объектами,
                                 т.е. owner_id должен совпадать с user.id.
                                 Если owner_id не передан (None) — считаем, что проверка
                                 владельца не нужна (например, list без конкретного объекта),
                                 и разрешаем.
    - create не привязан к владельцу: разрешение определяется единственным полем create_permission.
    """
    element = BusinessElement.objects.filter(name=element_name).first()
    if not element:
        return False

    rule = AccessRoleRule.objects.filter(role=user.role, element=element).first()
    if not rule:
        return False

    if action == 'create':
        return rule.create_permission

    fields = PERMISSION_FIELDS.get(action)
    if not fields:
        return False

    base_field, all_field = fields

    if getattr(rule, all_field):
        return True

    if getattr(rule, base_field):
        return owner_id is None or owner_id == user.id

    return False


def authorize(request, element_name: str, action: str, owner_id=None):
    """Хелпер для view: возвращает (ok, http_code, message)."""
    if request.user is None:
        return False, 401, 'Не авторизован.'
    if not check_permission(request.user, element_name, action, owner_id):
        return False, 403, 'Доступ запрещён.'
    return True, None, None
