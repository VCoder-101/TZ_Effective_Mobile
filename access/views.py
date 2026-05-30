from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from access.models import AccessRoleRule
from access.serializers import AccessRoleRuleSerializer


def require_admin(request):
    if request.user is None:
        return False, 401, 'Не авторизован.'
    if request.user.role.name != 'admin':
        return False, 403, 'Доступ запрещён. Требуется роль admin.'
    return True, None, None


@api_view(['GET'])
def rules_list(request):
    ok, code, msg = require_admin(request)
    if not ok:
        return Response({'detail': msg}, status=code)

    rules = AccessRoleRule.objects.select_related('role', 'element').all()
    return Response(AccessRoleRuleSerializer(rules, many=True).data)


@api_view(['GET'])
def rule_detail(request, pk):
    ok, code, msg = require_admin(request)
    if not ok:
        return Response({'detail': msg}, status=code)

    rule = AccessRoleRule.objects.select_related('role', 'element').filter(pk=pk).first()
    if rule is None:
        return Response({'detail': 'Не найдено.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(AccessRoleRuleSerializer(rule).data)


@api_view(['POST'])
def create_rule(request):
    ok, code, msg = require_admin(request)
    if not ok:
        return Response({'detail': msg}, status=code)

    serializer = AccessRoleRuleSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'PUT'])
def update_rule(request, pk):
    ok, code, msg = require_admin(request)
    if not ok:
        return Response({'detail': msg}, status=code)

    rule = AccessRoleRule.objects.select_related('role', 'element').filter(pk=pk).first()
    if rule is None:
        return Response({'detail': 'Не найдено.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = AccessRoleRuleSerializer(rule, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(serializer.data)


@api_view(['DELETE'])
def delete_rule(request, pk):
    ok, code, msg = require_admin(request)
    if not ok:
        return Response({'detail': msg}, status=code)

    rule = AccessRoleRule.objects.filter(pk=pk).first()
    if rule is None:
        return Response({'detail': 'Не найдено.'}, status=status.HTTP_404_NOT_FOUND)
    rule.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
