from datetime import datetime
from typing import Optional

from src.models import User, Group, Kudo, Membership
from src.storage import StorageProtocol


class UserRepository:
    """Repository for User operations."""

    def __init__(self, storage: StorageProtocol):
        self.storage = storage

    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get a user by their ID."""
        return await self.storage.get_user(user_id)

    async def get_all(self) -> list[User]:
        """Get all users."""
        return await self.storage.get_users()

    async def search_by_name(self, name: str) -> list[User]:
        """Search users by name (partial match)."""
        return await self.storage.get_users(name=name)

    async def get_by_group(self, group_id: str) -> list[User]:
        """Get all users in a specific group via memberships."""
        return await self.storage.get_users_by_group(group_id)


class GroupRepository:
    """Repository for Group operations."""

    def __init__(self, storage: StorageProtocol):
        self.storage = storage

    async def get_by_id(self, group_id: str) -> Optional[Group]:
        """Get a group by its ID."""
        return await self.storage.get_group(group_id)

    async def get_all(self) -> list[Group]:
        """Get all groups."""
        return await self.storage.get_groups()

    async def search_by_name(self, name: str) -> list[Group]:
        """Search groups by name (partial match)."""
        return await self.storage.get_groups(name=name)

    async def get_created_after(self, date: datetime) -> list[Group]:
        """Get groups created after a specific date."""
        return await self.storage.get_groups(created_after=date)

    async def get_created_before(self, date: datetime) -> list[Group]:
        """Get groups created before a specific date."""
        return await self.storage.get_groups(created_before=date)

    async def get_created_in_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> list[Group]:
        """Get groups created within a date range."""
        return await self.storage.get_groups(
            created_after=start_date,
            created_before=end_date
        )

    async def get_with_filters(
        self,
        name: Optional[str] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None
    ) -> list[Group]:
        """Get groups with multiple filter criteria."""
        return await self.storage.get_groups(
            name=name,
            created_after=created_after,
            created_before=created_before
        )

    async def create(self, name: str, created_at: datetime) -> Group:
        """Create a new group."""
        return await self.storage.create_group(name, created_at)


class MembershipRepository:
    """Repository for Membership operations."""

    def __init__(self, storage: StorageProtocol):
        self.storage = storage

    async def create(
        self,
        user_id: str,
        group_id: str,
        joined_at: datetime,
        role: str = "member",
        invited_by: Optional[str] = None
    ) -> Membership:
        """Create a new membership."""
        return await self.storage.create_membership(user_id, group_id, joined_at, role, invited_by)

    async def get(self, user_id: str, group_id: str) -> Optional[Membership]:
        """Get a specific membership."""
        return await self.storage.get_membership(user_id, group_id)

    async def delete(self, user_id: str, group_id: str) -> bool:
        """Delete a membership."""
        return await self.storage.delete_membership(user_id, group_id)

    async def get_for_user(self, user_id: str) -> list[Membership]:
        """Get all memberships for a user."""
        return await self.storage.get_user_memberships(user_id)

    async def get_for_group(self, group_id: str) -> list[Membership]:
        """Get all memberships for a group."""
        return await self.storage.get_group_memberships(group_id)

    async def update_role(
        self,
        user_id: str,
        group_id: str,
        role: str
    ) -> Optional[Membership]:
        """Update a membership role."""
        return await self.storage.update_membership_role(user_id, group_id, role)


class KudoRepository:
    """Repository for Kudo operations."""

    def __init__(self, storage: StorageProtocol):
        self.storage = storage

    async def get_all(self) -> list[Kudo]:
        """Get all kudos."""
        return await self.storage.get_kudos()

    async def get_sent_by_user(self, user_id: str) -> list[Kudo]:
        """Get all kudos sent by a specific user."""
        return await self.storage.get_kudos(user_id=user_id)

    async def get_received_by_user(self, user_id: str) -> list[Kudo]:
        """Get all kudos received by a specific user."""
        return await self.storage.get_kudos(target_user_id=user_id)

    async def get_by_group(self, group_id: str) -> list[Kudo]:
        """Get all kudos within a specific group."""
        return await self.storage.get_kudos(group_id=group_id)

    async def get_created_after(self, date: datetime) -> list[Kudo]:
        """Get kudos created after a specific date."""
        return await self.storage.get_kudos(created_after=date)

    async def get_created_before(self, date: datetime) -> list[Kudo]:
        """Get kudos created before a specific date."""
        return await self.storage.get_kudos(created_before=date)

    async def get_created_in_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> list[Kudo]:
        """Get kudos created within a date range."""
        return await self.storage.get_kudos(
            created_after=start_date,
            created_before=end_date
        )

    async def get_with_filters(
        self,
        user_id: Optional[str] = None,
        target_user_id: Optional[str] = None,
        group_id: Optional[str] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None
    ) -> list[Kudo]:
        """Get kudos with multiple filter criteria."""
        return await self.storage.get_kudos(
            user_id=user_id,
            target_user_id=target_user_id,
            group_id=group_id,
            created_after=created_after,
            created_before=created_before
        )
