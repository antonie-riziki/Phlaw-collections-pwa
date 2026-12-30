"""Role-based access. Staff belong to one or more groups; superusers can do everything."""
from rest_framework.permissions import SAFE_METHODS, BasePermission

ROLES = ["manager", "catalog", "fulfilment", "support"]

# section -> (roles that can view, roles that can change). Managers are included below.
ACCESS = {
    "overview": (ROLES, []),
    "products": (["catalog", "fulfilment", "support"], ["catalog"]),
    "categories": (["catalog"], ["catalog"]),
    "collections": (["catalog"], ["catalog"]),
    "inventory": (["catalog", "fulfilment"], ["catalog", "fulfilment"]),
    "orders": (["fulfilment", "support"], ["fulfilment"]),
    "customers": (["support"], []),
    "coupons": ([], []), "flash-deals": ([], []), "banners": (["catalog"], ["catalog"]),
    "zones": (["fulfilment"], []),
    "payments": ([], []),
    "reviews": (["support", "catalog"], ["support"]),
    "messages": (["support"], ["support"]),
    "knowledge": (["support"], ["support"]),
    "staff": ([], []), "audit": ([], []), "reports": ([], []),
}


def roles_of(user):
    if user.is_superuser:
        return {"owner"}
    return set(user.groups.values_list("name", flat=True))


def can(user, section, write=False):
    if not (user.is_authenticated and user.is_active and user.is_staff):
        return False
    roles = roles_of(user)
    if "owner" in roles:
        return True
    if section == "staff":
        return False  # only the owner manages roles
    view, change = ACCESS[section]
    return "manager" in roles or bool(roles & set(change if write else view))


class RolePermission(BasePermission):
    message = "Your role does not allow this."

    def has_permission(self, request, view):
        return can(request.user, view.section, request.method not in SAFE_METHODS)
