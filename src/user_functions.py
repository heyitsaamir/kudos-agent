from microsoft.teams.ai import Function
from pydantic import BaseModel

from services import GroupService, KudoService, UserService


class CreateGroupParams(BaseModel):
    name: str


def build_user_functions(
    group_service: GroupService,
    user_service: UserService,
    kudo_service: KudoService,
    *,
    user_id: str,
) -> list[Function]:
    async def create_group_handler(params: CreateGroupParams):
        user = await user_service.get_user(user_id)
        assert user is not None, "To create a group, a user must exist"
        group = await group_service.create_group(params.name)
        await group_service.add_user_to_group(user_id, group.id, invited_by=None)
        return f"Group {params.name} was successfully created"

    create_group = Function(
        name="create_group",
        description="Create a new group",
        parameter_schema=CreateGroupParams,
        handler=create_group_handler,
    )

    return [create_group]
