import aiosqlite
from datetime import datetime
from typing import Optional

from src.models import User, Group, Kudo, Membership


class SQLiteStorage:
    """Async SQLite implementation of the storage protocol."""

    def __init__(self, db_path: str = "kudos.db"):
        self.db_path = db_path

    async def init_db(self):
        """Initialize database schema. Call this after instantiation."""
        async with aiosqlite.connect(self.db_path) as conn:
            # Users table (simplified - no group_ids)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL
                )
            """)

            # Groups table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS groups (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            # Memberships table (many-to-many relationship)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS memberships (
                    user_id TEXT NOT NULL,
                    group_id TEXT NOT NULL,
                    joined_at TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'member',
                    invited_by TEXT,
                    PRIMARY KEY (user_id, group_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (group_id) REFERENCES groups(id) ON DELETE CASCADE,
                    FOREIGN KEY (invited_by) REFERENCES users(id) ON DELETE SET NULL
                )
            """)

            # Kudos table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS kudos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    target_user_id TEXT NOT NULL,
                    group_id TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (target_user_id) REFERENCES users(id),
                    FOREIGN KEY (group_id) REFERENCES groups(id)
                )
            """)

            # Create indexes for common queries
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_memberships_user_id
                ON memberships(user_id)
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_memberships_group_id
                ON memberships(group_id)
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_kudos_user_id
                ON kudos(user_id)
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_kudos_target_user_id
                ON kudos(target_user_id)
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_kudos_group_id
                ON kudos(group_id)
            """)
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_kudos_created_at
                ON kudos(created_at)
            """)

            await conn.commit()

    async def get_user(self, user_id: str) -> Optional[User]:
        """Retrieve a user by ID. Returns None if not found."""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute(
                "SELECT id, name FROM users WHERE id = ?",
                (user_id,)
            )
            row = await cursor.fetchone()

            if row is None:
                return None

            return User(
                id=row["id"],
                name=row["name"]
            )

    async def get_users(
        self,
        name: Optional[str] = None
    ) -> list[User]:
        """
        Get users with optional filtering criteria.

        Args:
            name: Filter users by name (exact or partial match)
        """
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row

            query = "SELECT id, name FROM users WHERE 1=1"
            params = []

            if name is not None:
                query += " AND name LIKE ?"
                params.append(f"%{name}%")

            cursor = await conn.execute(query, params)
            rows = await cursor.fetchall()

            return [
                User(
                    id=row["id"],
                    name=row["name"]
                )
                for row in rows
            ]

    async def get_users_by_group(self, group_id: str) -> list[User]:
        """Get all users in a specific group via memberships."""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row

            query = """
                SELECT u.id, u.name
                FROM users u
                INNER JOIN memberships m ON u.id = m.user_id
                WHERE m.group_id = ?
            """

            cursor = await conn.execute(query, (group_id,))
            rows = await cursor.fetchall()

            return [
                User(
                    id=row["id"],
                    name=row["name"]
                )
                for row in rows
            ]

    async def get_group(self, group_id: str) -> Optional[Group]:
        """Retrieve a group by ID. Returns None if not found."""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute(
                "SELECT id, name, created_at FROM groups WHERE id = ?",
                (group_id,)
            )
            row = await cursor.fetchone()

            if row is None:
                return None

            return Group(
                id=row["id"],
                name=row["name"],
                created_at=datetime.fromisoformat(row["created_at"])
            )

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
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row

            query = "SELECT id, name, created_at FROM groups WHERE 1=1"
            params = []

            if name is not None:
                query += " AND name LIKE ?"
                params.append(f"%{name}%")

            if created_after is not None:
                query += " AND created_at >= ?"
                params.append(created_after.isoformat())

            if created_before is not None:
                query += " AND created_at <= ?"
                params.append(created_before.isoformat())

            cursor = await conn.execute(query, params)
            rows = await cursor.fetchall()

            return [
                Group(
                    id=row["id"],
                    name=row["name"],
                    created_at=datetime.fromisoformat(row["created_at"])
                )
                for row in rows
            ]

    async def create_group(self, name: str, created_at: datetime) -> Group:
        """Create a new group in storage with a generated ID."""
        import uuid

        group_id = str(uuid.uuid4())

        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                "INSERT INTO groups (id, name, created_at) VALUES (?, ?, ?)",
                (group_id, name, created_at.isoformat())
            )
            await conn.commit()

        return Group(
            id=group_id,
            name=name,
            created_at=created_at
        )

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
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                "INSERT INTO memberships (user_id, group_id, joined_at, role, invited_by) VALUES (?, ?, ?, ?, ?)",
                (user_id, group_id, joined_at.isoformat(), role, invited_by)
            )
            await conn.commit()

        return Membership(
            user_id=user_id,
            group_id=group_id,
            joined_at=joined_at,
            role=role,
            invited_by=invited_by
        )

    async def get_membership(
        self,
        user_id: str,
        group_id: str
    ) -> Optional[Membership]:
        """Get a specific membership. Returns None if not found."""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute(
                "SELECT user_id, group_id, joined_at, role, invited_by FROM memberships WHERE user_id = ? AND group_id = ?",
                (user_id, group_id)
            )
            row = await cursor.fetchone()

            if row is None:
                return None

            return Membership(
                user_id=row["user_id"],
                group_id=row["group_id"],
                joined_at=datetime.fromisoformat(row["joined_at"]),
                role=row["role"],
                invited_by=row["invited_by"]
            )

    async def delete_membership(
        self,
        user_id: str,
        group_id: str
    ) -> bool:
        """Delete a membership. Returns True if deleted, False if not found."""
        async with aiosqlite.connect(self.db_path) as conn:
            cursor = await conn.execute(
                "DELETE FROM memberships WHERE user_id = ? AND group_id = ?",
                (user_id, group_id)
            )
            await conn.commit()
            return cursor.rowcount > 0

    async def get_user_memberships(self, user_id: str) -> list[Membership]:
        """Get all memberships for a user."""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute(
                "SELECT user_id, group_id, joined_at, role, invited_by FROM memberships WHERE user_id = ?",
                (user_id,)
            )
            rows = await cursor.fetchall()

            return [
                Membership(
                    user_id=row["user_id"],
                    group_id=row["group_id"],
                    joined_at=datetime.fromisoformat(row["joined_at"]),
                    role=row["role"],
                    invited_by=row["invited_by"]
                )
                for row in rows
            ]

    async def get_group_memberships(self, group_id: str) -> list[Membership]:
        """Get all memberships for a group."""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute(
                "SELECT user_id, group_id, joined_at, role, invited_by FROM memberships WHERE group_id = ?",
                (group_id,)
            )
            rows = await cursor.fetchall()

            return [
                Membership(
                    user_id=row["user_id"],
                    group_id=row["group_id"],
                    joined_at=datetime.fromisoformat(row["joined_at"]),
                    role=row["role"],
                    invited_by=row["invited_by"]
                )
                for row in rows
            ]

    async def update_membership_role(
        self,
        user_id: str,
        group_id: str,
        role: str
    ) -> Optional[Membership]:
        """Update a membership role. Returns None if membership not found."""
        async with aiosqlite.connect(self.db_path) as conn:
            cursor = await conn.execute(
                "UPDATE memberships SET role = ? WHERE user_id = ? AND group_id = ?",
                (role, user_id, group_id)
            )
            await conn.commit()

            if cursor.rowcount == 0:
                return None

            # Fetch the updated membership
            return await self.get_membership(user_id, group_id)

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
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row

            query = "SELECT user_id, target_user_id, group_id, message, created_at FROM kudos WHERE 1=1"
            params = []

            if user_id is not None:
                query += " AND user_id = ?"
                params.append(user_id)

            if target_user_id is not None:
                query += " AND target_user_id = ?"
                params.append(target_user_id)

            if group_id is not None:
                query += " AND group_id = ?"
                params.append(group_id)

            if created_after is not None:
                query += " AND created_at >= ?"
                params.append(created_after.isoformat())

            if created_before is not None:
                query += " AND created_at <= ?"
                params.append(created_before.isoformat())

            query += " ORDER BY created_at DESC"

            cursor = await conn.execute(query, params)
            rows = await cursor.fetchall()

            return [
                Kudo(
                    user_id=row["user_id"],
                    target_user_id=row["target_user_id"],
                    group_id=row["group_id"],
                    message=row["message"],
                    created_at=datetime.fromisoformat(row["created_at"])
                )
                for row in rows
            ]
