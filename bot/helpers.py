from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import User, Item, ExchangeProposal
from keyboards import CONDITIONS, CATEGORY_EMOJI


async def get_or_create_user(session: AsyncSession, telegram_user) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_user.id))
    user = result.scalar_one_or_none()
    if not user:
        user = User(
            telegram_id=telegram_user.id,
            username=telegram_user.username,
            first_name=telegram_user.first_name,
            last_name=telegram_user.last_name,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return user


async def get_user_items(session: AsyncSession, user_id: int) -> list[Item]:
    result = await session.execute(
        select(Item).where(Item.owner_id == user_id).order_by(Item.created_at.desc())
    )
    return result.scalars().all()


async def get_marketplace_items(session: AsyncSession, user_id: int, filter_type: str = "all",
                                 filter_value: str = None) -> list[Item]:
    query = select(Item).where(Item.owner_id != user_id)

    if filter_type == "sale":
        query = query.where(Item.status == "for_sale")
    elif filter_type == "exchange":
        query = query.where(Item.status == "for_exchange")
    elif filter_type == "category" and filter_value:
        query = query.where(Item.category == filter_value).where(
            Item.status.in_(["for_sale", "for_exchange"])
        )
    elif filter_type == "size" and filter_value:
        query = query.where(Item.size == filter_value).where(
            Item.status.in_(["for_sale", "for_exchange"])
        )
    else:
        query = query.where(Item.status.in_(["for_sale", "for_exchange"]))

    query = query.order_by(Item.created_at.desc())
    result = await session.execute(query)
    return result.scalars().all()


def format_item_card(item: Item, owner: User = None) -> str:
    emoji = CATEGORY_EMOJI.get(item.category, "👕")
    status_label = {"closet": "🏠 In Closet", "for_sale": "💰 For Sale", "for_exchange": "🔄 For Exchange"}.get(item.status, item.status)
    condition_label = CONDITIONS[int(item.condition)] if item.condition and item.condition.isdigit() else item.condition or "—"

    lines = [
        f"{emoji} <b>{item.name}</b>",
        f"📂 Category: {item.category.capitalize()}",
    ]
    if item.brand:
        lines.append(f"🏷 Brand: {item.brand}")
    if item.color:
        lines.append(f"🎨 Color: {item.color}")
    if item.size:
        lines.append(f"📏 Size: {item.size}")
    lines.append(f"🔧 Condition: {condition_label}")
    if item.description:
        lines.append(f"📝 {item.description}")
    if item.price:
        lines.append(f"💵 Price: {item.price} ₴")
    lines.append(f"📊 Status: {status_label}")
    if owner:
        name = owner.first_name
        if owner.last_name:
            name += f" {owner.last_name}"
        lines.append(f"👤 Owner: {name}")
        if owner.username:
            lines.append(f"   @{owner.username}")
    return "\n".join(lines)
