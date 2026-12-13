from enum import Enum

from app.schemas.auth import UserRole


class Permission(str, Enum):
    WORKSPACE_READ = "workspace:read"
    WORKSPACE_WRITE = "workspace:write"
    GRAPH_EXPLORE = "graph:explore"
    SETTINGS_SELF = "settings:self"
    ADMIN_USERS_MANAGE = "admin:users:manage"
    ADMIN_MONITORING_READ = "admin:monitoring:read"
    ADMIN_AUDIT_READ = "admin:audit:read"


ROLE_PERMISSIONS: dict[UserRole, frozenset[Permission]] = {
    UserRole.USER: frozenset(
        {
            Permission.WORKSPACE_READ,
            Permission.WORKSPACE_WRITE,
            Permission.GRAPH_EXPLORE,
            Permission.SETTINGS_SELF,
        }
    ),
    UserRole.ADMIN: frozenset(Permission),
}


def has_permission(role: UserRole, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, frozenset())
