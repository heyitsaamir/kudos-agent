from datetime import datetime
from typing import Optional

from src.models import User, Group, Kudo, Membership
from src.repositories import UserRepository, GroupRepository, KudoRepository, MembershipRepository


class UserService:
    """Service for User operations. Standalone with no dependencies."""

    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def get_user(self, user_id: str) -> Optional[User]:
        """Get a user by ID."""
        return await self.user_repo.get_by_id(user_id)

    async def get_all_users(self) -> list[User]:
        """Get all users."""
        return await self.user_repo.get_all()

    async def search_users(self, name: str) -> list[User]:
        """Search users by name."""
        return await self.user_repo.search_by_name(name)

    async def get_users_in_group(self, group_id: str) -> list[User]:
        """Get all users belonging to a specific group."""
        return await self.user_repo.get_by_group(group_id)


class GroupService:
    """Service for Group operations. Depends on users and memberships."""

    def __init__(
        self,
        group_repo: GroupRepository,
        user_repo: UserRepository,
        membership_repo: MembershipRepository
    ):
        self.group_repo = group_repo
        self.user_repo = user_repo
        self.membership_repo = membership_repo

    async def get_group(self, group_id: str) -> Optional[Group]:
        """Get a group by ID."""
        return await self.group_repo.get_by_id(group_id)

    async def get_all_groups(self) -> list[Group]:
        """Get all groups."""
        return await self.group_repo.get_all()

    async def search_groups(self, name: str) -> list[Group]:
        """Search groups by name."""
        return await self.group_repo.search_by_name(name)

    async def get_group_with_members(self, group_id: str) -> Optional[dict]:
        """
        Get a group with its member details.

        Returns:
            dict with 'group' and 'members' keys, or None if group not found
        """
        group = await self.group_repo.get_by_id(group_id)
        if not group:
            return None

        members = await self.user_repo.get_by_group(group_id)

        return {
            "group": group,
            "members": members,
            "member_count": len(members)
        }

    async def get_all_groups_with_member_counts(self) -> list[dict]:
        """
        Get all groups with their member counts.

        Returns:
            List of dicts with 'group' and 'member_count' keys
        """
        groups = await self.group_repo.get_all()

        result = []
        for group in groups:
            members = await self.user_repo.get_by_group(group.id)
            result.append({
                "group": group,
                "member_count": len(members)
            })

        return result

    async def get_user_groups(self, user_id: str) -> list[Group]:
        """
        Get all groups that a user belongs to.

        Args:
            user_id: The user's ID

        Returns:
            List of groups the user is a member of
        """
        memberships = await self.membership_repo.get_for_user(user_id)

        groups = []
        for membership in memberships:
            group = await self.group_repo.get_by_id(membership.group_id)
            if group:
                groups.append(group)

        return groups

    async def create_group(self, name: str) -> Group:
        """
        Create a new group with an auto-generated ID.

        Args:
            name: Name of the group

        Returns:
            The created Group object with storage-generated ID
        """
        return await self.group_repo.create(name, datetime.now())

    async def add_to_group(
        self,
        group_id: str,
        user_id: str,
        invited_by: Optional[str] = None
    ) -> Membership:
        """
        Add a user to a group as a member.

        Args:
            group_id: The group's ID
            user_id: The user's ID
            invited_by: Optional user_id of the person who invited this user

        Returns:
            The created Membership

        Raises:
            ValueError: If user or group doesn't exist, or membership already exists
        """
        # Verify group exists
        group = await self.group_repo.get_by_id(group_id)
        if not group:
            raise ValueError(f"Group with ID '{group_id}' not found")

        # Verify user exists
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(f"User with ID '{user_id}' not found")

        # Check if membership already exists
        existing = await self.membership_repo.get(user_id, group_id)
        if existing:
            raise ValueError(f"User '{user_id}' is already a member of group '{group_id}'")

        # Verify inviter exists if provided
        if invited_by:
            inviter = await self.user_repo.get_by_id(invited_by)
            if not inviter:
                raise ValueError(f"Inviter with ID '{invited_by}' not found")

        return await self.membership_repo.create(user_id, group_id, datetime.now(), "member", invited_by)

    async def add_user_to_group(
        self,
        user_id: str,
        group_id: str,
        role: str = "member",
        invited_by: Optional[str] = None
    ) -> Membership:
        """
        Add a user to a group with a specific role.

        Args:
            user_id: The user's ID
            group_id: The group's ID
            role: The user's role in the group (default: "member")
            invited_by: Optional user_id of the person who invited this user

        Returns:
            The created Membership

        Raises:
            ValueError: If user or group doesn't exist, or membership already exists
        """
        # Verify user exists
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(f"User with ID '{user_id}' not found")

        # Verify group exists
        group = await self.group_repo.get_by_id(group_id)
        if not group:
            raise ValueError(f"Group with ID '{group_id}' not found")

        # Check if membership already exists
        existing = await self.membership_repo.get(user_id, group_id)
        if existing:
            raise ValueError(f"User '{user_id}' is already a member of group '{group_id}'")

        # Verify inviter exists if provided
        if invited_by:
            inviter = await self.user_repo.get_by_id(invited_by)
            if not inviter:
                raise ValueError(f"Inviter with ID '{invited_by}' not found")

        return await self.membership_repo.create(user_id, group_id, datetime.now(), role, invited_by)

    async def remove_user_from_group(
        self,
        user_id: str,
        group_id: str
    ) -> bool:
        """
        Remove a user from a group.

        Args:
            user_id: The user's ID
            group_id: The group's ID

        Returns:
            True if removed, False if membership didn't exist
        """
        return await self.membership_repo.delete(user_id, group_id)

    async def update_user_role(
        self,
        user_id: str,
        group_id: str,
        role: str
    ) -> Optional[Membership]:
        """
        Update a user's role in a group.

        Args:
            user_id: The user's ID
            group_id: The group's ID
            role: The new role

        Returns:
            Updated Membership or None if membership doesn't exist
        """
        return await self.membership_repo.update_role(user_id, group_id, role)

    async def get_group_members_with_roles(self, group_id: str) -> Optional[dict]:
        """
        Get a group with its members and their roles.

        Returns:
            dict with 'group', 'members' (list of dicts with user, role, joined_at, and inviter)
        """
        group = await self.group_repo.get_by_id(group_id)
        if not group:
            return None

        memberships = await self.membership_repo.get_for_group(group_id)

        members = []
        for membership in memberships:
            user = await self.user_repo.get_by_id(membership.user_id)
            if user:
                inviter = None
                if membership.invited_by:
                    inviter = await self.user_repo.get_by_id(membership.invited_by)

                members.append({
                    "user": user,
                    "role": membership.role,
                    "joined_at": membership.joined_at,
                    "invited_by": inviter
                })

        return {
            "group": group,
            "members": members,
            "member_count": len(members)
        }


class KudoService:
    """Service for Kudo operations. Depends on groups and users."""

    def __init__(
        self,
        kudo_repo: KudoRepository,
        user_repo: UserRepository,
        group_repo: GroupRepository
    ):
        self.kudo_repo = kudo_repo
        self.user_repo = user_repo
        self.group_repo = group_repo

    async def get_all_kudos(self) -> list[Kudo]:
        """Get all kudos."""
        return await self.kudo_repo.get_all()

    async def get_kudos_sent_by_user(self, user_id: str) -> list[Kudo]:
        """Get all kudos sent by a user."""
        return await self.kudo_repo.get_sent_by_user(user_id)

    async def get_kudos_received_by_user(self, user_id: str) -> list[Kudo]:
        """Get all kudos received by a user."""
        return await self.kudo_repo.get_received_by_user(user_id)

    async def get_kudos_in_group(self, group_id: str) -> list[Kudo]:
        """Get all kudos within a group."""
        return await self.kudo_repo.get_by_group(group_id)

    async def get_enriched_kudo(self, kudo: Kudo) -> dict:
        """
        Enrich a single kudo with sender, receiver, and group details.

        Returns:
            dict with kudo, sender, receiver, and group information
        """
        sender = await self.user_repo.get_by_id(kudo.user_id)
        receiver = await self.user_repo.get_by_id(kudo.target_user_id)
        group = await self.group_repo.get_by_id(kudo.group_id)

        return {
            "kudo": kudo,
            "sender": sender,
            "receiver": receiver,
            "group": group
        }

    async def get_enriched_kudos_for_user(self, user_id: str) -> list[dict]:
        """
        Get all kudos received by a user, enriched with sender and group details.

        Args:
            user_id: The user who received the kudos

        Returns:
            List of enriched kudos with sender and group information
        """
        kudos = await self.kudo_repo.get_received_by_user(user_id)

        enriched = []
        for kudo in kudos:
            enriched.append(await self.get_enriched_kudo(kudo))

        return enriched

    async def get_enriched_kudos_in_group(self, group_id: str) -> list[dict]:
        """
        Get all kudos in a group, enriched with sender and receiver details.

        Args:
            group_id: The group ID

        Returns:
            List of enriched kudos with sender and receiver information
        """
        kudos = await self.kudo_repo.get_by_group(group_id)

        enriched = []
        for kudo in kudos:
            enriched.append(await self.get_enriched_kudo(kudo))

        return enriched

    async def get_user_kudo_summary(self, user_id: str) -> Optional[dict]:
        """
        Get a summary of kudos for a user (sent, received, counts).

        Args:
            user_id: The user ID

        Returns:
            dict with kudos_sent, kudos_received, sent_count, received_count
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            return None

        kudos_sent = await self.kudo_repo.get_sent_by_user(user_id)
        kudos_received = await self.kudo_repo.get_received_by_user(user_id)

        return {
            "user": user,
            "kudos_sent": kudos_sent,
            "kudos_received": kudos_received,
            "sent_count": len(kudos_sent),
            "received_count": len(kudos_received)
        }

    async def get_group_kudo_leaderboard(self, group_id: str) -> Optional[dict]:
        """
        Get a leaderboard of users in a group by kudos received.

        Args:
            group_id: The group ID

        Returns:
            dict with group info and ranked list of users by kudos received
        """
        group = await self.group_repo.get_by_id(group_id)
        if not group:
            return None

        kudos = await self.kudo_repo.get_by_group(group_id)

        # Count kudos per user
        user_kudo_counts = {}
        for kudo in kudos:
            if kudo.target_user_id not in user_kudo_counts:
                user_kudo_counts[kudo.target_user_id] = 0
            user_kudo_counts[kudo.target_user_id] += 1

        # Enrich with user details and sort
        leaderboard = []
        for user_id, count in user_kudo_counts.items():
            user = await self.user_repo.get_by_id(user_id)
            if user:
                leaderboard.append({
                    "user": user,
                    "kudos_count": count
                })

        leaderboard.sort(key=lambda x: x["kudos_count"], reverse=True)

        return {
            "group": group,
            "leaderboard": leaderboard,
            "total_kudos": len(kudos)
        }

    async def get_recent_kudos_feed(
        self,
        limit: Optional[int] = None,
        group_id: Optional[str] = None
    ) -> list[dict]:
        """
        Get a feed of recent kudos, optionally filtered by group.

        Args:
            limit: Maximum number of kudos to return
            group_id: Optional group filter

        Returns:
            List of enriched kudos, newest first
        """
        if group_id:
            kudos = await self.kudo_repo.get_by_group(group_id)
        else:
            kudos = await self.kudo_repo.get_all()

        # Kudos are already sorted by created_at DESC from storage
        if limit:
            kudos = kudos[:limit]

        enriched = []
        for kudo in kudos:
            enriched.append(await self.get_enriched_kudo(kudo))

        return enriched
