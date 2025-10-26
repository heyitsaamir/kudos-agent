from datetime import datetime
from typing import Protocol, Optional

from src.models import User, Group, Kudo, Membership


class StorageProtocol(Protocol):
    """Protocol defining the interface for async storage operations."""

    async def get_user(self, user_id: str) -> Optional[User]:
        """Retrieve a user by ID. Returns None if not found."""
        ...

    async def get_users(
        self,
        name: Optional[str] = None
    ) -> list[User]:
        """
        Get users with optional filtering criteria.

        Args:
            name: Filter users by name (exact or partial match)
        """
        ...

    async def get_users_by_group(self, group_id: str) -> list[User]:
        """Get all users in a specific group via memberships."""
        ...

    async def get_group(self, group_id: str) -> Optional[Group]:
        """Retrieve a group by ID. Returns None if not found."""
        ...

    async def get_groups(
        self,
        name: Optional[str] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None
    ) -> list[Group]:
        """
        Get groups with optional filtering criteria.

        Args:
            name: Filter groups by name (exact or partial match)
            created_after: Filter groups created after this date
            created_before: Filter groups created before this date
        """
        ...

    async def create_group(self, name: str, created_at: datetime) -> Group:
        """
        Create a new group in storage.

        Args:
            name: Name of the group
            created_at: Creation timestamp

        Returns:
            The created Group with a storage-generated ID
        """
        ...

    # Membership operations
    async def create_membership(
        self,
        user_id: str,
        group_id: str,
        joined_at: datetime,
        role: str = "member",
        invited_by: Optional[str] = None
    ) -> Membership:
        """Create a new membership."""
        ...

    async def get_membership(
        self,
        user_id: str,
        group_id: str
    ) -> Optional[Membership]:
        """Get a specific membership. Returns None if not found."""
        ...

    async def delete_membership(
        self,
        user_id: str,
        group_id: str
    ) -> bool:
        """Delete a membership. Returns True if deleted, False if not found."""
        ...

    async def get_user_memberships(self, user_id: str) -> list[Membership]:
        """Get all memberships for a user."""
        ...

    async def get_group_memberships(self, group_id: str) -> list[Membership]:
        """Get all memberships for a group."""
        ...

    async def update_membership_role(
        self,
        user_id: str,
        group_id: str,
        role: str
    ) -> Optional[Membership]:
        """Update a membership role. Returns None if membership not found."""
        ...

    async def get_kudos(
        self,
        user_id: Optional[str] = None,
        target_user_id: Optional[str] = None,
        group_id: Optional[str] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None
    ) -> list[Kudo]:
        """
        Get kudos with optional filtering criteria.

        Args:
            user_id: Filter kudos sent by this user
            target_user_id: Filter kudos received by this user
            group_id: Filter kudos within this group
            created_after: Filter kudos created after this date
            created_before: Filter kudos created before this date
        """
        ...
